"""Checkpoint adapter for opt-in qualified ingestion and complete-claim memory."""

from dataclasses import asdict
import json

from src.agents.base_agent import AgentResult, ToolResult
from src.extraction.claim_ingestion import SourceSnapshot, pack_generation, unpack_generation
from src.models import AgentMessage
from src.storage.claim_store import digest, encode


class QualifiedTurns:
    """Archive role results before extraction so failed commits can reuse them.

    Drafts are scoped to exact workflow inputs/configuration. Caller must acquire
    workflow ownership before loading, saving or recovering extraction requests.
    Agent messages have unverified authority and are quarantined by default.
    """

    def __init__(self, ingestor, memory=None):
        """Borrow ingestion and its checkpoint-compatible Database."""
        self.memory = memory
        self.ingestor = ingestor
        self.database = ingestor.store.database

    @staticmethod
    def event_id(checkpoint):
        """Keep idempotency keys distinct across runs and logical role steps."""
        return f'workflow:{checkpoint.id}:{checkpoint.next_step + 1}'

    @staticmethod
    def _input_hash(checkpoint):
        """Reject resume with changed task/sub-goal after a draft was archived."""
        return digest([checkpoint.id, checkpoint.next_step, checkpoint.task, checkpoint.subgoal, checkpoint.config_hash])

    async def load(self, checkpoint):
        """Restore one saved role result without invoking an agent or its tools."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT input_hash,payload FROM q_workflow_drafts WHERE run_id=? AND step=?',
                                     (checkpoint.id, checkpoint.next_step + 1)).fetchone()
        if row is None:
            return None
        if row['input_hash'] != self._input_hash(checkpoint):
            raise ValueError('qualified draft inputs differ; resume the original task/sub-goal')
        payload = json.loads(row['payload'])
        return AgentResult(message=AgentMessage.model_validate(payload['message']),
            next_subgoal=payload['next_subgoal'], complete=payload['complete'],
            generations=tuple(unpack_generation(g) for g in payload['generations']),
            tools=tuple(ToolResult(**t) for t in payload['tools']), reply_error=payload['reply_error'])

    async def load_context(self, checkpoint):
        """Restore the exact context archived with a role result before its failure."""
        from src.retrieval.claim_context import ClaimContext
        with self.database.connection() as connection:
            row = connection.execute('SELECT input_hash,payload FROM q_workflow_drafts WHERE run_id=? AND step=?',
                                     (checkpoint.id, checkpoint.next_step + 1)).fetchone()
        if row is None:
            return None
        if row['input_hash'] != self._input_hash(checkpoint):
            raise ValueError('qualified draft inputs differ; resume the original task/sub-goal')
        data = json.loads(row['payload']).get('context')
        if data is None:
            raise ValueError('qualified memory draft has no archived context')
        return ClaimContext.restore(data)

    async def save(self, checkpoint, result, *, context=None):
        """Persist a completed role result before any response extraction occurs."""
        payload = dict(message=result.message.model_dump(mode='json'), next_subgoal=result.next_subgoal,
            complete=result.complete, generations=[pack_generation(g) for g in result.generations],
            tools=[asdict(t) for t in result.tools], reply_error=result.reply_error)
        if context is not None:
            payload['context'] = asdict(context)
        def write(connection):
            """Save the exact role result under its immutable workflow input hash."""
            connection.execute('INSERT INTO q_workflow_drafts VALUES(?,?,?,?)',
                (checkpoint.id, checkpoint.next_step + 1, self._input_hash(checkpoint), encode(payload)))
        await self.ingestor._write(write)

    async def extract(self, checkpoint, result):
        """Keep an agent citation as message evidence, never as document provenance."""
        source = SourceSnapshot(source_id=self.event_id(checkpoint),
            document_id=f'agent:{result.message.agent_id}', edition=f'{checkpoint.id}:{checkpoint.next_step + 1}',
            content=result.message.content, kind='agent', authority='unverified', publisher=result.message.agent_id)
        return await self.ingestor.prepare(self.event_id(checkpoint), source, recover_interrupted=True)

    def commit(self, checkpoint):
        """Join admission to the caller's ownership-checked checkpoint transaction."""
        decisions = self.ingestor.commit(self.event_id(checkpoint))
        return dict(event_id=self.event_id(checkpoint),
            claim_ids=sorted({d['claim_id'] for d in decisions if d['claim_id'] is not None}),
            accepted=sum(d['status'] == 'accepted' for d in decisions),
            unresolved=sum(d['status'] == 'unresolved' for d in decisions),
            rejected=sum(d['status'] == 'rejected' for d in decisions),
            recall='qualified_complete_claims' if self.memory is not None else 'unavailable_until_stage4',
            legacy_telemetry_counts='legacy_spo_only')
