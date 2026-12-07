"""Sequential local role cycles with atomic graph/checkpoint synchronization."""

import asyncio
from dataclasses import asdict, dataclass, replace
from enum import StrEnum
import hashlib
import inspect
import json
import re
import time
from typing import Callable
from uuid import uuid4

from src.agents import AgentResult, BaseAgent, default_agents
from src.agents.base_agent import AgentError, encode, rejected_reply, reply_failure_evidence, text
from src.extraction import Extractor
from src.governance import GovernedWriter, Pruner
from src.governance.decay import validate_number
from src.models import AgentMessage, ExtractedGraph, SemanticTriple
from src.network.ollama_client import generation_evidence
from src.retrieval import ContextAssembler, ContextResult
from src.storage.graph_store import GraphStore
from src.telemetry.profiler import TelemetryProfiler


class Stage(StrEnum):
    """Observable phase of a controller turn, including failure and cancellation."""
    IDLE = "IDLE"
    RECALL = "RECALL"
    GENERATE = "GENERATE"
    EXTRACT = "EXTRACT"
    COMMIT = "COMMIT"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class WorkflowError(RuntimeError):
    """A checkpoint is absent, incompatible, busy, or cannot advance safely."""


@dataclass(frozen=True)
class RunCheckpoint:
    """Durable workflow inputs, progress, ownership and recovery metadata."""
    id: str
    task: str
    subgoal: str
    agent_ids: tuple[str, ...]
    config_hash: str
    max_turns: int
    next_step: int
    status: str
    stop_on_verified: bool
    stop_reason: str | None
    last_response: str
    error: str | None
    owner_token: str | None
    created_at: str
    updated_at: str


@dataclass(frozen=True)
class TurnCheckpoint:
    """One committed role outcome with its exact input and result evidence."""
    run_id: str
    step: int
    governance_turn: int
    agent_id: str
    node: str
    message: AgentMessage
    result: dict
    created_at: str


@dataclass(frozen=True)
class TurnResult:
    """Return the committed checkpoint with its generation and memory context."""
    checkpoint: TurnCheckpoint
    agent: AgentResult
    context: ContextResult
    extraction: object


@dataclass(frozen=True)
class _SkippedExtraction:
    """No request was made and no model fact was accepted."""
    graph: ExtractedGraph
    attempts: tuple = ()
    skipped_reason: str = "invalid_agent_reply"


def _run_id(value):
    """Require a bounded identifier suitable for durable workflow lookup."""
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", value):
        raise ValueError("run_id must have 1-64 ASCII letters, digits, underscores or hyphens")
    return value


def _run(row):
    """Decode a workflow_runs row into an immutable run checkpoint."""
    values = dict(row)
    values["agent_ids"] = tuple(json.loads(values["agent_ids"]))
    values["stop_on_verified"] = bool(values["stop_on_verified"])
    return RunCheckpoint(**values)


def _turn(row):
    """Decode the stored message and result of one committed workflow turn."""
    values = dict(row)
    values["message"] = AgentMessage.model_validate_json(values["message"])
    values["result"] = json.loads(values["result"])
    return TurnCheckpoint(**values)


def _generation(generation):
    """Serialize generation metrics while preserving recorded failure metadata."""
    result = {"node": generation.node, "model": generation.model, "latency_ms": generation.latency_ms,
            "generated_tokens": generation.generated_tokens, "used_fallback": generation.used_fallback,
            "done_reason": generation.done_reason, "prompt_tokens": generation.prompt_tokens,
            "node_latency_ms": generation.node_latency_ms,
            "server_duration_ms": generation.server_duration_ms,
            "failed_attempts": [{"node": e.node, "kind": e.kind, "latency_ms": e.latency_ms}
                                for e in generation.failed_attempts]}
    if generation.error is not None:
        result.update(error=generation.error, http_status=generation.http_status)
    return result


async def _settled(operation):
    """Drain accepted checkpoint writes before propagating cancellation."""
    task = asyncio.create_task(operation)
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        while not task.done():
            try:
                await asyncio.shield(task)
            except asyncio.CancelledError:
                continue
        # Retrieve any exception so cancellation never leaves an unobserved task.
        if not task.cancelled():
            task.exception()
        raise


class StateMachine:
    """Caller owns the client/database. Inference is sequential, never in SQL.

    Failed/cancelled runs resume at their next uncommitted step. A RUNNING row
    requires explicit interrupted-process recovery; never recover a live owner.
    Accepted memory updates and the durable turn checkpoint commit together.
    Tool-free callers may opt into recording bounded reply rejections as turns;
    those turns accept no model answer or response facts. Other errors still fail.
    """

    def __init__(self, client, graph: GraphStore, *, agents=None, extractor=None,
                 accept_fact: Callable[[SemanticTriple, AgentMessage], bool] | None = None,
                 clock: Callable[[], float] = time.time, profiler: TelemetryProfiler | None = None,
                 observation_clock: Callable[[], float] | None = None,
                 record_reply_errors: bool = False, qualified_ingestor=None, qualified_memory=None):
        """Borrow the caller's client and graph; validate roles and freeze compatibility metadata."""
        self.client, self.graph, self.settings = client, graph, client.settings
        self.agents = tuple(default_agents(client) if agents is None else agents)
        if not 1 <= len(self.agents) <= 16 or any(not isinstance(a, BaseAgent) for a in self.agents):
            raise ValueError("register 1-16 BaseAgent instances")
        if len({a.agent_id for a in self.agents}) != len(self.agents):
            raise ValueError("agent IDs must be unique")
        if any(a.client is not client for a in self.agents):
            raise ValueError("all roles must share the caller-owned client")
        if (accept_fact is not None and (not callable(accept_fact) or inspect.iscoroutinefunction(accept_fact))) or not callable(clock):
            raise ValueError("accept_fact and clock must be callable")
        if qualified_memory is not None and qualified_ingestor is None:
            raise ValueError("qualified_memory requires qualified_ingestor")
        self.qualified = None
        if qualified_ingestor is not None:
            from src.orchestration.claim_workflow import QualifiedTurns
            if qualified_ingestor.store.database is not graph.database:
                raise ValueError("qualified ingestion and checkpoints must share the same Database")
            if extractor is not None or accept_fact is not None:
                raise ValueError("qualified ingestion cannot use the legacy extractor/accept_fact callback")
            if any(a.tools for a in self.agents):
                raise ValueError("qualified draft recovery currently requires tool-free roles")
            if qualified_memory is not None and qualified_memory.database is not graph.database:
                raise ValueError("qualified memory must share the same Database")
            self.qualified = QualifiedTurns(qualified_ingestor, qualified_memory)
        self.extractor = Extractor(client) if extractor is None else extractor
        if self.extractor.client is not client:
            raise ValueError("extractor must share the caller-owned client")
        if observation_clock is not None and not callable(observation_clock):
            raise ValueError("observation_clock must be callable")
        if type(record_reply_errors) is not bool:
            raise ValueError("record_reply_errors must be boolean")
        if record_reply_errors and any(a.tools or a.max_tool_rounds for a in self.agents):
            raise ValueError("record_reply_errors requires tool-free roles with zero tool rounds")
        self.record_reply_errors = record_reply_errors
        self.observation_clock = clock if observation_clock is None else observation_clock
        self.accept_fact, self.clock = accept_fact, clock
        self.profiler = TelemetryProfiler() if profiler is None else profiler
        self.writer = GovernedWriter.from_settings(graph, self.settings)
        self.pruner = Pruner.from_settings(graph, self.settings)
        self.stage = Stage.IDLE
        self._lock = asyncio.Lock()
        configuration = {
            "protocol": 1, "agents": [{"id": a.agent_id, "node": a.node, "system": a.system_prompt(),
                "max_tokens": a.max_tokens, "retries": a.max_retries, "tool_rounds": a.max_tool_rounds,
                "tool_timeout": a.tool_timeout_seconds, "can_complete": a.can_complete} for a in self.agents],
            "nodes": [(self.settings.node_url(n), self.settings.node_model(n)) for n in ("node1", "node2")],
            "policy": self.settings.model_dump(mode="json", include={
                "single_valued_predicates", "context_token_budget", "retrieval_seed_limit", "retrieval_hops",
                "retrieval_max_nodes", "retrieval_max_triples", "retrieval_fanout", "pruning_threshold",
                "pruning_batch_size", "decay_recency_half_life_seconds", "decay_turn_half_life",
                "orchestration_allow_fallback", "orchestration_prune_between_turns"}),
            "accept_fact": None if accept_fact is None else f"{getattr(accept_fact, '__module__', type(accept_fact).__module__)}.{getattr(accept_fact, '__qualname__', type(accept_fact).__qualname__)}",
        }
        if observation_clock is not None:
            configuration["separate_observation_clock"] = True
        if record_reply_errors:
            configuration["reply_error_policy"] = "record_rejected_reply_v1"
        if getattr(self.extractor, "record_errors", False):
            configuration["extraction_error_policy"] = "record_failed_extraction_v1"
        if getattr(client, "record_prediction_aborts", False):
            configuration["prediction_abort_policy"] = "record_repeat_abort_v1"
        if self.qualified is not None:
            configuration["qualified_ingestion"] = qualified_ingestor.configuration_hash
            configuration["qualified_recall"] = "unavailable_until_stage4"
            if qualified_memory is not None:
                configuration["qualified_memory"] = qualified_memory.configuration_hash
                configuration["qualified_recall"] = "complete_claims_v1"
        self.config_hash = hashlib.sha256(encode(configuration).encode()).hexdigest()

    async def get_checkpoint(self, run_id: str) -> RunCheckpoint:
        """Read one durable run checkpoint without changing its state."""
        _run_id(run_id)
        def read():
            """Read workflow state using a borrowed read-only snapshot connection."""
            with self.graph.database.connection() as connection:
                row = connection.execute("SELECT * FROM workflow_runs WHERE id=?", (run_id,)).fetchone()
                if row is None:
                    raise WorkflowError("unknown run_id")
                return _run(row)
        return await asyncio.to_thread(read)

    async def history(self, run_id: str, *, after_step: int = 0, limit: int = 100) -> tuple[TurnCheckpoint, ...]:
        """Read an ordered, bounded page of committed turns after after_step."""
        _run_id(run_id)
        if type(after_step) is not int or after_step < 0 or type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("after_step must be nonnegative and limit must be 1-1000")
        await self.get_checkpoint(run_id)
        def read():
            """Read workflow state using a borrowed read-only snapshot connection."""
            with self.graph.database.connection() as connection:
                return tuple(_turn(row) for row in connection.execute(
                    "SELECT * FROM workflow_turns WHERE run_id=? AND step>? ORDER BY step LIMIT ?",
                    (run_id, after_step, limit)))
        return await asyncio.to_thread(read)

    async def start(self, task: str, *, initial_subgoal: str | None = None,
                    max_turns: int | None = None, stop_on_verified: bool = False,
                    run_id: str | None = None) -> RunCheckpoint:
        """Validate framing and create a READY run without dispatching a model request."""
        task = text(task, "task", 500)
        subgoal = text(task if initial_subgoal is None else initial_subgoal, "initial_subgoal", 256)
        max_turns = self.settings.orchestration_max_turns if max_turns is None else max_turns
        if type(max_turns) is not int or not 1 <= max_turns <= 1000 or type(stop_on_verified) is not bool:
            raise ValueError("max_turns must be 1-1000 and stop_on_verified must be boolean")
        run_id = uuid4().hex if run_id is None else _run_id(run_id)
        # Validate role framing before creating a run that cannot dispatch.
        for agent in self.agents:
            agent.context_capacity(task, subgoal)
        def create(_graph):
            """Persist the initial run inside the queued write transaction."""
            with self.graph.database.transaction() as connection:
                connection.execute("INSERT INTO workflow_runs(id,task,subgoal,agent_ids,config_hash,max_turns,stop_on_verified) VALUES(?,?,?,?,?,?,?)",
                    (run_id, task, subgoal, encode([a.agent_id for a in self.agents]), self.config_hash, max_turns, int(stop_on_verified)))
                return _run(connection.execute("SELECT * FROM workflow_runs WHERE id=?", (run_id,)).fetchone())
        return await _settled(self.graph.write_async(create))

    def _compatible(self, checkpoint):
        """Require the original role, routing and memory-policy configuration."""
        if checkpoint.config_hash != self.config_hash:
            raise WorkflowError("run configuration differs; resume with its original roles, routes and policy")

    async def step(self, run_id: str, *, task: str | None = None,
                   subgoal: str | None = None, governance_turn: int | None = None) -> TurnResult:
        """Advance one role through recall, generation, extraction and commit.

        Validate inputs before claiming. A claimed input survives interruption;
        each committed turn retains the exact input used for its generation.
        An explicit governance_turn may equal incoming access turns, but must
        exceed all committed workflow turns. Default behavior remains automatic.
        """
        if governance_turn is not None and (type(governance_turn) is not int or governance_turn < 1):
            raise ValueError("governance_turn must be a positive integer")
        async with self._lock:
            checkpoint = await self.get_checkpoint(run_id)
            self._compatible(checkpoint)
            if checkpoint.status != "READY":
                raise WorkflowError(f"run is {checkpoint.status}; resume or recover it explicitly")
            checkpoint = replace(
                checkpoint,
                task=checkpoint.task if task is None else text(task, "task", 500),
                subgoal=checkpoint.subgoal if subgoal is None else text(subgoal, "subgoal", 256),
            )
            agent = self.agents[checkpoint.next_step % len(self.agents)]
            agent.context_capacity(checkpoint.task, checkpoint.subgoal)
            step = checkpoint.next_step + 1
            claimed = False
            owner = uuid4().hex
            started = self.profiler.timer()
            try:
                # Set before awaiting: a cancelled claim still settles durably.
                claimed = True
                await _settled(self.graph.write_async(
                    lambda _graph: self._claim_turn(checkpoint, owner)
                ))

                self.stage = Stage.RECALL
                assembler, context = await self._recall_context(agent, checkpoint)
                self.stage = Stage.GENERATE
                result = None if self.qualified is None else await self.qualified.load(checkpoint)
                if result is None:
                    result = await self._execute_agent(agent, checkpoint, context, step)
                    if self.qualified is not None:
                        await self.qualified.save(checkpoint, result,
                            context=context if self.qualified.memory is not None else None)
                self.stage = Stage.EXTRACT
                if self.qualified is not None and result.reply_error is None:
                    extracted = await self.qualified.extract(checkpoint, result)
                else:
                    extracted = await self._extract_response(result)
                accepted = [] if self.qualified is not None else self._select_facts(extracted, result)
                next_subgoal = (checkpoint.subgoal if result.next_subgoal is None
                                else text(result.next_subgoal, "next_subgoal", 256))

                self.stage = Stage.COMMIT
                saved = await _settled(self.graph.write_async(
                    lambda _graph: self._commit_turn(
                        checkpoint, agent, owner,
                        governance_turn=governance_turn, assembler=assembler,
                        context=context, result=result, extracted=extracted,
                        accepted=accepted, next_subgoal=next_subgoal, started=started,
                    )
                ))
                self.stage = Stage.IDLE
                return TurnResult(saved, result, context, extracted)
            except BaseException as exc:
                cancelled = isinstance(exc, asyncio.CancelledError)
                if claimed:
                    await _settled(self.graph.write_async(
                        lambda _graph: self._record_turn_failure(checkpoint, owner, exc, cancelled)
                    ))
                self.stage = Stage.CANCELLED if cancelled else Stage.FAILED
                raise

    def _claim_turn(self, checkpoint, owner):
        """Claim a READY turn and persist its inputs in a queued transaction.

        The compare-and-update prevents a second controller from claiming a
        checkpoint that has already advanced. The caller settles this write
        before allowing cancellation to propagate.
        """
        run_id = checkpoint.id
        with self.graph.database.transaction() as connection:
            changed = connection.execute("UPDATE workflow_runs SET status='RUNNING',error=NULL,owner_token=?,task=?,subgoal=? "
                "WHERE id=? AND status='READY' AND next_step=?",
                (owner, checkpoint.task, checkpoint.subgoal, run_id, checkpoint.next_step)).rowcount
            if changed != 1:
                raise WorkflowError("run is already owned or its checkpoint changed")

    async def _recall_context(self, agent, checkpoint):
        """Assemble bounded memory without marking it used before a commit.

        Return both the assembler and its context: the commit later records
        usage of exactly the memory that was supplied to the agent.
        """
        capacity = min(
            self.settings.context_token_budget,
            agent.context_capacity(checkpoint.task, checkpoint.subgoal),
        )
        if self.qualified is not None and self.qualified.memory is not None:
            from src.retrieval.claim_context import ClaimContextAssembler
            assembler = ClaimContextAssembler(self.qualified.memory, token_budget=capacity)
            context = await self.qualified.load_context(checkpoint)
            if context is None:
                context = await assembler.assemble_async(checkpoint.subgoal)
            return assembler, context
        assembler = ContextAssembler(
            self.graph, token_budget=capacity,
            seed_limit=self.settings.retrieval_seed_limit,
            hops=self.settings.retrieval_hops,
            max_nodes=self.settings.retrieval_max_nodes,
            max_triples=self.settings.retrieval_max_triples,
            fanout=self.settings.retrieval_fanout,
        )
        if self.qualified is not None:
            # Qualified recall is deliberately unavailable until Stage 4. Never
            # render a qualified claim through the legacy SPO-only assembler.
            context = ContextResult("", "markdown", 0, capacity, "utf8_upper_bound",
                                    (), (), (), "qualified_recall_unavailable", 0, 0, False, 0.0)
        else:
            context = await assembler.assemble_async(checkpoint.subgoal)
        return assembler, context

    async def _execute_agent(self, agent, checkpoint, context, step):
        """Run the selected role with the existing fallback and rejection policy."""
        try:
            return await agent.execute(
                checkpoint.task, checkpoint.subgoal, context.text, turn=step,
                allow_fallback=self.settings.orchestration_allow_fallback,
            )
        except AgentError as exc:
            if not self.record_reply_errors:
                raise
            return rejected_reply(exc, agent_id=agent.agent_id, turn=step)

    async def _extract_response(self, result):
        """Extract accepted reply text; rejected replies contribute no facts."""
        if result.reply_error is None:
            return await self.extractor.extract(
                result.message, node="node2",
                allow_fallback=self.settings.orchestration_allow_fallback,
            )
        return _SkippedExtraction(ExtractedGraph(triples=[]))

    def _select_facts(self, extracted, result):
        """Apply the existing synchronous acceptance policy to cloned facts.

        This selects facts for the later transaction; it does not write them.
        Source extraction and policy approval do not establish semantic truth.
        """
        accepted = []
        for fact in extracted.graph.triples:
            decision = True if self.accept_fact is None else self.accept_fact(
                SemanticTriple.model_validate(fact.model_dump()),
                AgentMessage.model_validate(result.message.model_dump()),
            )
            if inspect.iscoroutine(decision):
                decision.close()
            if type(decision) is not bool:
                raise ValueError("accept_fact must return a boolean synchronously")
            if decision:
                accepted.append(SemanticTriple.model_validate(fact.model_dump()))
        return accepted

    def _commit_turn(self, checkpoint, agent, owner, *, governance_turn,
                     assembler, context, result, extracted, accepted,
                     next_subgoal, started):
        """Commit memory, governance, telemetry and the turn checkpoint together.

        Called only through the graph's queued write API. Keep the ownership
        check, usage updates, accepted writes, pruning, telemetry capture and
        both checkpoint writes in this one transaction. No inference or CSV
        output belongs inside it. The caller settles an accepted commit even
        if the awaiting task is cancelled.
        """
        run_id = checkpoint.id
        step = checkpoint.next_step + 1
        with self.graph.database.transaction() as connection:
            row = connection.execute("SELECT status,next_step,owner_token FROM workflow_runs WHERE id=?", (run_id,)).fetchone()
            if row["status"] != "RUNNING" or row["next_step"] != checkpoint.next_step or row["owner_token"] != owner:
                raise WorkflowError("checkpoint ownership changed before commit")
            latest_access, latest_commit = connection.execute(
                "SELECT COALESCE((SELECT max(last_access_turn) FROM entity_memory),0),"
                "COALESCE((SELECT max(governance_turn) FROM workflow_turns),0)").fetchone()
            memory = None if self.qualified is None else self.qualified.memory
            if memory is not None:
                latest_access = max(latest_access, connection.execute('SELECT turn FROM q_memory_meta').fetchone()[0])
            turn = max(latest_access, latest_commit) + 1 if governance_turn is None else governance_turn
            if turn < latest_access or turn <= latest_commit:
                raise ValueError("governance_turn must follow committed turns and not precede accesses")
            now = validate_number(self.clock(), "clock")
            observed_at = validate_number(self.observation_clock(), "observation_clock")
            assembler.mark_used(context, turn=turn, now=now)
            writes = []
            for fact in accepted:
                endpoints = []
                for label in (fact.subject, fact.object):
                    exact = next((e for e in self.graph.search_prefix(label, limit=5)
                                  if e.canonical_name == label.casefold()), None)
                    endpoints.append(exact or self.graph.get_or_create_entity(label))
                writes.append(self.writer.write_fact(endpoints[0].id, fact.predicate, endpoints[1].id,
                    confidence=fact.confidence, turn=turn, now=now))
            qualified_admission = None
            if self.qualified is not None and result.reply_error is None:
                qualified_admission = self.qualified.commit(checkpoint)
            pruning = self.pruner.run_once(current_turn=turn, now=now) if self.qualified is None and self.settings.orchestration_prune_between_turns else None
            qualified_pruning = None
            if memory is not None and self.settings.orchestration_prune_between_turns:
                qualified_pruning = memory.prune(f"workflow:{run_id}:{step}:prune", current_turn=turn)
            verified = checkpoint.stop_on_verified and result.complete
            done = step == checkpoint.max_turns or verified
            payload = {"governance_time": now, "task": checkpoint.task, "subgoal": checkpoint.subgoal,
                "context": asdict(context), "next_subgoal": next_subgoal,
                "complete": result.complete, "fact_ids": [w.triple.id for w in writes],
                "superseded_ids": [value for w in writes for value in w.superseded_ids],
                "pruned_ids": [] if pruning is None else list(pruning.pruned_ids),
                "extracted_facts": [] if self.qualified is not None else extracted.graph.model_dump(mode="json")["triples"],
                "agent_generations": [_generation(g) for g in result.generations],
                "extraction_attempts": [_generation(g) for g in extracted.attempts],
                "tools": [asdict(t) for t in result.tools]}
            if self.qualified is not None:
                payload["qualified_admission"] = qualified_admission
                payload["memory_protocol"] = "qualified-ingestion-v1"
                if memory is not None:
                    payload["memory_protocol"] = "qualified-memory-v1"
                    counts = {row[0]: row[1] for row in connection.execute('SELECT status,count(*) FROM q_memory GROUP BY status')}
                    payload["qualified_memory"] = dict(counts=counts, pruning=qualified_pruning,
                        included_claims=len(context.claim_ids), omitted_claims=context.omitted_facts,
                        partial_bundles=list(context.partial_bundles))
            if self.record_reply_errors:
                payload["reply_failure"] = reply_failure_evidence(result)
            if self.record_reply_errors or getattr(self.extractor, "record_errors", False):
                payload["extraction_failure"] = getattr(extracted, "failure", None)
                payload["agent_attempts"] = [generation_evidence(g) for g in result.generations]
                payload["response_attempts"] = [generation_evidence(g) for g in extracted.attempts]
            payload["telemetry"] = self.profiler.capture(connection, run_id=run_id, step=step,
                governance_turn=turn, agent_id=agent.agent_id, node=result.generation.node,
                observed_at=observed_at, started=started, agent=result, extraction=extracted,
                context=context).model_dump(mode="json")
            connection.execute("INSERT INTO workflow_turns(run_id,step,governance_turn,agent_id,node,message,result) VALUES(?,?,?,?,?,?,?)",
                (run_id, step, turn, agent.agent_id, result.generation.node, result.message.model_dump_json(), encode(payload)))
            connection.execute("UPDATE workflow_runs SET next_step=?,subgoal=?,status=?,stop_reason=?,last_response=?,error=NULL,owner_token=NULL,"
                "updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') WHERE id=?",
                (step, next_subgoal, "COMPLETED" if done else "READY", "verified" if verified else "turn_budget" if done else None,
                 result.message.content, run_id))
            return _turn(connection.execute("SELECT * FROM workflow_turns WHERE run_id=? AND step=?", (run_id, step)).fetchone())

    def _record_turn_failure(self, checkpoint, owner, exc, cancelled):
        """Release only this owner's still-uncommitted turn after an error.

        The guarded update leaves another owner's work and an already committed
        turn unchanged, including when cancellation arrives during commit.
        """
        run_id = checkpoint.id
        with self.graph.database.transaction() as connection:
            connection.execute("UPDATE workflow_runs SET status=?,error=?,owner_token=NULL,updated_at=strftime('%Y-%m-%dT%H:%M:%fZ','now') "
                "WHERE id=? AND status='RUNNING' AND next_step=? AND owner_token=?",
                ("CANCELLED" if cancelled else "FAILED", f"{self.stage}: {type(exc).__name__}"[:300], run_id, checkpoint.next_step, owner))

    async def resume(self, run_id: str, *, recover_interrupted: bool = False) -> RunCheckpoint:
        """Continue from the next uncommitted turn, explicitly recovering stale ownership."""
        if type(recover_interrupted) is not bool:
            raise ValueError("recover_interrupted must be boolean")
        checkpoint = await self.get_checkpoint(run_id)
        self._compatible(checkpoint)
        if checkpoint.status == "RUNNING" and not recover_interrupted:
            raise WorkflowError("run is RUNNING; recover only after its previous owner has stopped")
        if checkpoint.status in ("FAILED", "CANCELLED", "RUNNING"):
            def reset(_graph):
                """Reset only the matching interrupted checkpoint before resuming."""
                with self.graph.database.transaction() as connection:
                    changed = connection.execute("UPDATE workflow_runs SET status='READY',error=NULL,owner_token=NULL WHERE id=? AND status=? AND next_step=?",
                        (run_id, checkpoint.status, checkpoint.next_step)).rowcount
                    if changed != 1:
                        raise WorkflowError("checkpoint changed during recovery")
            await _settled(self.graph.write_async(reset))
        while True:
            checkpoint = await self.get_checkpoint(run_id)
            if checkpoint.status == "COMPLETED":
                return checkpoint
            await self.step(run_id)

    async def run(self, task: str, **kwargs) -> RunCheckpoint:
        """Create a run and resume it, retaining the run ID in any workflow error."""
        checkpoint = await self.start(task, **kwargs)
        try:
            return await self.resume(checkpoint.id)
        except Exception as exc:
            raise WorkflowError(f"run {checkpoint.id} failed; its checkpoint is retained") from exc
