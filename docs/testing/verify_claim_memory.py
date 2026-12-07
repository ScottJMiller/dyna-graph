"""Verify Stage 4 in a disposable workspace using synthetic responses only."""

import asyncio
from dataclasses import asdict
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.extraction.claim_extractor import ClaimExtractor
from src.extraction.claim_ingestion import ClaimIngestor, SourceSnapshot
from src.governance.claim_memory import ClaimMemory, MemoryPolicy
from src.network.ollama_client import GenerationResult
from src.retrieval.claim_context import ClaimContext, ClaimContextAssembler
from src.storage.claim_store import ClaimStore, encode


async def verify(directory):
    """Exercise complete qualification, dependency budgets, pruning and safe recovery."""
    async def generate(prompt, system):
        """Return exact fixture statements; this function never opens a network socket."""
        text = json.loads(prompt)['message']
        subject = 'Project Maple' if 'Maple' in text else 'Project Cedar'
        obj = 'PostgreSQL' if 'PostgreSQL' in text else 'SQLite'
        claim = dict(kind='description', subject=subject, relation='uses', object=dict(type='entity', text=obj),
            modality='asserted', evidence=[dict(start=0, end=len(text))])
        if 'development' in text:
            claim['scope'] = dict(op='EQ', field='phase', value=dict(type='text', text='development'))
        response = encode(dict(claims=[claim], unresolved=[]))
        return GenerationResult(node='synthetic', model='synthetic', response=response, latency_ms=0.0,
            node_latency_ms=0.0, server_duration_ms=None, generated_tokens=0, failed_attempts=(),
            done_reason='stop', prompt_tokens=0)
    store = ClaimStore.open(Path(directory) / 'memory.db')
    try:
        memory = ClaimMemory(store, policy=MemoryPolicy(single_valued_relations=('uses',), prune_after_turns=1))
        vocabulary = dict(relations=['uses'], fields=['phase'], units=[], bound_fields=[])
        ingestion = ClaimIngestor(store, ClaimExtractor(generate, vocabulary), model_identity={'model': 'synthetic'})
        async def add(identifier, text):
            """Archive a reviewed fixture source through the actual admission service."""
            snapshot = SourceSnapshot(source_id=identifier, document_id='manual', edition='1', content=text,
                publisher='Example publisher', authority='reviewed')
            return (await ingestion.ingest(identifier, snapshot))[0]['claim_id']
        a = await add('a', 'Project Cedar uses SQLite during development.')
        b = await add('b', 'Project Cedar uses PostgreSQL.')
        memory.declare_bundle('bundle', 'example', [a, b], reason='Both diagnostic statements needed')
        reader = ClaimContextAssembler(memory, token_budget=100000)
        context = reader.assemble(claim_ids=[a])
        assert set(context.claim_ids) == {a, b}
        assert next(c for c in context.units[0]['claims'] if c['id'] == a)['claim']['scope']['value']['text'] == 'development'
        print('QUALIFIED CONTEXT OK: scope and exact source evidence retained')
        narrow = reader.assemble(claim_ids=[a], allow_partial_bundles=True)
        small = ClaimContextAssembler(memory, token_budget=narrow.budget_used + 1).assemble(claim_ids=[a])
        assert not small.claim_ids and small.omitted_facts == 2 and narrow.partial_bundles == ('example',)
        print('DEPENDENCY BUDGET OK: whole bundle omitted; narrow lookup explicitly partial')
        memory.prune('prune', current_turn=1)
        assert memory.state(a)['status'] == memory.state(b)['status'] == 'PRUNED'
        assert store.claim(a)['supports'] and store.claim(b)['supports']
        print('PRUNING OK: whole bundle inactivated; source archive preserved')
        assert set(memory.recover('restore-bundle', a, reason='Needed again')['claim_ids']) == {a, b}
        print('RECOVERY OK: complete supported bundle restored')
        old = await add('old', 'Project Maple uses SQLite.')
        new = await add('new', 'Project Maple uses PostgreSQL.')
        memory.supersede('replace', old, new, reason='Explicit reviewed correction')
        assert memory.recover('blocked-old', old, reason='Cannot revive obsolete state')['outcome'] == 'blocked'
        memory.invalidate('invalid-new', new, reason='Correction reviewed as faulty')
        assert memory.recover_previous('restore-old', new, reason='Verified predecessor')['claim_ids'] == [old]
        print('HISTORY OK: obsolete recovery blocked; verified predecessor restored after invalidation')
        assert ClaimContext.restore(json.loads(json.dumps(asdict(context)))).text == context.text
        print('CHECKPOINT INPUT OK: exact serialized context survives JSON round trip')
        print('STAGE 4 OK: synthetic responses only; no models or historical evidence writes')
    finally:
        await store.database.aclose()


if __name__ == '__main__':
    with TemporaryDirectory(prefix='dynagraph-qualified-memory-') as directory:
        asyncio.run(verify(directory))
