"""Local Ollama role adapter; experimental orchestration has no fixed node identities."""
from dataclasses import asdict
import json
from pathlib import Path

from benchmarks.extraction import baseline_protocol as baseline
from benchmarks.extraction.comparison_client import Metadata, NativeGeneration, show_identity
from src.network.ollama_client import OllamaClient, OllamaError
from src.storage.claim_store import digest

ROLE_NODES = {'coordinator': 'node1', 'worker': 'node2'}
LIMIT = 6 * 1024**3


class RoleClient(OllamaClient):
    """Own one explicitly assigned local model; never download, evict or fall back."""

    def __init__(self, settings, role, *, audit_path=None, transport=None):
        super().__init__(settings, transport=transport, record_prediction_aborts=True)
        self.role, self.node = role, ROLE_NODES[role]
        self.audit_path = None if audit_path is None else Path(audit_path)
        self.phase, self.owns_model, self.pin = 'metadata', False, None
        self.schema = None
        self.task = None
        if self.audit_path is not None:
            self.audit_path.parent.mkdir(parents=True, exist_ok=True)
            self.audit_path.open('x').close()

    def audit(self, entry):
        """Flush role, physical assignment and native replies before processing them."""
        if self.audit_path is not None:
            with self.audit_path.open('a') as stream:
                stream.write(json.dumps(dict(role=self.role, node=self.node, phase=self.phase,
                    task=self.task, **entry), ensure_ascii=False, allow_nan=False) + '\n')

    async def _request(self, node, endpoint, schema, *, payload=None, timeout_seconds):
        generated = endpoint == '/api/generate' and bool(payload and payload.get('prompt'))
        if node != self.node:
            raise ValueError('role client cannot use another physical node')
        if generated:
            payload = dict(payload, format=self.schema,
                options=dict(payload['options'], **baseline.SAMPLER, seed=11, num_gpu=0))
            if self.pin and 'thinking' in self.pin['show']['capabilities']:
                payload['think'] = False
        try:
            parsed, latency = await super()._request(node, endpoint, NativeGeneration if generated else schema,
                payload=payload, timeout_seconds=timeout_seconds)
        except BaseException as exc:
            error = dict(type=type(exc).__name__)
            if isinstance(exc, OllamaError):
                error.update(kind=exc.kind, status_code=exc.status_code, server_error=exc.server_error)
            self.audit(dict(endpoint=endpoint, request=payload, error=error))
            raise
        self.audit(dict(endpoint=endpoint, request=payload, response=parsed.model_dump(mode='json'), latency_ms=latency))
        if generated:
            if not parsed.done or parsed.model != self.settings.node_model(self.node) or parsed.thinking:
                raise ValueError('native generation identity/thinking differs')
            if parsed.prompt_eval_count is not None and parsed.prompt_eval_count + (parsed.eval_count or 0) > 8192:
                raise ValueError('native token counts exceed context budget')
            await self.allocation()
        return parsed, latency

    async def metadata(self, endpoint, payload=None):
        """Read native metadata; no model generation or discovery side effects."""
        parsed, _ = await self._request(self.node, endpoint, Metadata, payload=payload,
            timeout_seconds=self.settings.ollama_health_timeout_seconds)
        return parsed.root

    async def describe(self):
        """Pin installed artifact, runtime, template, defaults and conservative tokenizer support."""
        version = (await self.ping(self.node)).version
        model = self.settings.node_model(self.node)
        tags = await self.metadata('/api/tags')
        raw = next((m for m in tags['models'] if m.get('name') == model), None)
        if raw is None or raw.get('remote_host') or raw.get('remote_model'):
            raise ValueError('role requires an installed local artifact; no download or remote inference')
        installed = next(m for m in (await self.list_models(self.node)).models if m.name == model)
        show = await self.metadata('/api/show', dict(model=model, verbose=False))
        info = show.get('model_info', {})
        sha = installed.digest or ''
        if (len(sha) != 64 or any(c not in '0123456789abcdef' for c in sha)
                or not installed.size_bytes or not installed.quantization_level
                or show.get('remote_host') or show.get('remote_model')
                or 'completion' not in show.get('capabilities', [])
                or info.get('tokenizer.ggml.model') != 'gpt2'
                or type(info.get(str(info.get('general.architecture')) + '.context_length')) is not int
                or info[str(info.get('general.architecture')) + '.context_length'] < 8192
                or show.get('details', {}).get('quantization_level') != installed.quantization_level
                or not (show.get('template') or show.get('renderer') or show.get('template_source') == 'gguf_chat_template')):
            raise ValueError('unsupported or incomplete native artifact/template/tokenizer identity')
        identity = show_identity(show)
        return dict(role=self.role, node=self.node, endpoint=self.settings.node_url(self.node),
            model=model, threads=self.settings.node_threads(self.node), allocation_limit_bytes=LIMIT,
            installed=asdict(installed), server_version=version, show=identity, show_sha256=digest(identity))

    async def idle(self):
        """Refuse to disturb resident workloads on either role's machine."""
        if (await self.metadata('/api/ps'))['models']:
            raise ValueError('role endpoint has resident models; stop them explicitly before execution')

    async def allocation(self):
        """Audit reported allocation; OS peak RSS and physical contention remain unknown."""
        models = (await self.metadata('/api/ps'))['models']
        if len(models) != 1:
            raise ValueError('role residency changed')
        model = models[0]
        if (model.get('name') != self.pin['model'] or model.get('digest') != self.pin['installed']['digest']
                or model.get('context_length') != 8192 or model.get('size_vram') != 0
                or type(model.get('size')) is not int or not 0 < model['size'] <= LIMIT):
            raise ValueError('role exceeds pinned CPU/context/allocation budget')

    async def load(self):
        """Load an owned artifact; keep cold-start overhead outside measured cases."""
        await self.idle()
        self.phase, self.owns_model = 'load', True
        result = await self.metadata('/api/generate', dict(model=self.pin['model'], prompt='', stream=False,
            keep_alive='5m', options=dict(num_ctx=8192, num_gpu=0, num_thread=self.pin['threads'])))
        if result.get('done') is not True or result.get('response', ''):
            raise ValueError('load unexpectedly generated content')
        await self.allocation()

    async def unload(self):
        """Release only the model loaded by this client, even after cancellation."""
        if self.owns_model:
            self.phase, self.task = 'unload', None
            result = await self.metadata('/api/generate', dict(model=self.pin['model'], prompt='', stream=False, keep_alive=0))
            if result.get('done') is not True:
                raise ValueError('unload did not complete')
            self.owns_model = False
            await self.idle()

    async def generate(self, task, prompt, system, schema, budget):
        """Use explicit role identity and unchanged bounded, no-fallback generation."""
        self.schema, self.task = schema, task
        return await self.generate_structured(prompt, system=system, node=self.node, max_tokens=budget)
