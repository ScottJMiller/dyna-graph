"""Run an offline disposable Stage 3 smoke check; no model or network is used."""

import asyncio
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.extraction.claim_extractor import ClaimExtractor
from src.extraction.claim_ingestion import ClaimIngestor, SourceSnapshot
from src.network.ollama_client import GenerationResult
from src.storage.claim_store import ClaimStore, encode


async def verify(directory):
    """Verify source retention, contamination rejection, replay and reopen behavior."""
    calls = []
    async def generate(prompt, system):
        calls.append(prompt)
        import json
        text = json.loads(prompt)['message']
        obj = 'Unknown' if 'Unknown' in text else 'SQLite'
        payload = dict(claims=[dict(kind='description', subject='Project Cedar', relation='uses',
            object=dict(type='entity', text=obj), modality='asserted', evidence=[dict(start=0, end=len(text))])], unresolved=[])
        return GenerationResult(node='synthetic', model='synthetic', response=encode(payload), latency_ms=0.0,
            node_latency_ms=0.0, server_duration_ms=None, generated_tokens=0, failed_attempts=(),
            done_reason='stop', prompt_tokens=0)
    vocabulary = dict(relations=['uses'], fields=[], units=[], bound_fields=[])
    def worker(store):
        return ClaimIngestor(store, ClaimExtractor(generate, vocabulary), model_identity={'model': 'synthetic'})
    snapshot = SourceSnapshot(source_id='manual-v1', document_id='manual', edition='1',
                              content='Project Cedar uses SQLite.', authority='reviewed')
    path = Path(directory) / 'qualified.db'
    store = ClaimStore.open(path)
    try:
        ingestor = worker(store)
        result = await ingestor.ingest('valid', snapshot)
        claim_id = result[0]['claim_id']
        assert store.claim(claim_id)['supports'][0]['quote'] == snapshot.content
        print('SOURCE ARCHIVE OK: immutable snapshot and exact Unicode evidence')
        bad = snapshot.model_copy(update=dict(source_id='bad', content='Project Cedar uses Unknown.'))
        decision = (await ingestor.ingest('bad', bad))[0]
        assert decision['reason'] == 'placeholder_value' and decision['claim_id'] is None
        assert store.claim(claim_id)['supports']
        print('ADMISSION OK: valid assertion retained; Unknown quarantined')
        await ingestor.ingest('valid', snapshot)
        assert len(calls) == 2
        print('REPLAY OK: committed event reused without duplicate extraction')
        await ingestor.prepare('atomic', snapshot)
        def rollback(connection):
            ingestor.commit('atomic')
            raise RuntimeError('synthetic checkpoint failure')
        try:
            await ingestor._write(rollback)
        except RuntimeError:
            pass
        else:
            raise AssertionError('synthetic rollback did not execute')
        assert store.audit('atomic')['state'] == 'EXTRACTED' and store.audit('atomic')['decisions'] == []
        print('TRANSACTION OK: failed checkpoint rolls back admission; raw attempt survives')
    finally:
        await store.database.aclose()
    store = ClaimStore.open(path)
    try:
        await worker(store).ingest('atomic', snapshot)
        assert len(calls) == 3 and len(store.claim(claim_id)['supports']) == 1
        print('RESTART OK: archived extraction admitted once without another generation')
    finally:
        await store.database.aclose()
    print('STAGE 3 OK: synthetic responses only; no network or historical evidence writes')


if __name__ == '__main__':
    with TemporaryDirectory(prefix='dynagraph-qualified-smoke-') as directory:
        asyncio.run(verify(directory))
