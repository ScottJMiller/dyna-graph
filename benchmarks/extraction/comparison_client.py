"""Benchmark-only Ollama controls and native-template/model identity auditing.

The production client/backend interface is unchanged. This adapter pins existing
local artifacts, never pulls models, never falls back and never calls a cloud API.
"""

from dataclasses import asdict
import json
from pathlib import Path

from pydantic import ConfigDict, Field, RootModel

from src.network.ollama_client import OllamaClient, OllamaError, _GenerationPayload
from src.storage.claim_store import digest


class Metadata(RootModel[dict]):
    """Keep complete native metadata/control replies for explicit audit."""


class NativeGeneration(_GenerationPayload):
    """Retain thinking and timing/cache fields rather than silently discarding them."""

    model_config = ConfigDict(strict=True, str_strip_whitespace=False)
    response: str = Field(max_length=1_000_000)
    thinking: str | None = None
    load_duration: int | None = Field(default=None, ge=0)
    prompt_eval_duration: int | None = Field(default=None, ge=0)
    eval_duration: int | None = Field(default=None, ge=0)
    prompt_eval_cached_count: int | None = Field(default=None, ge=0)


def show_identity(show):
    """Pin effective template/renderer, defaults, capabilities and tokenizer metadata."""
    identity = {key: show.get(key) for key in ('template', 'system', 'parameters', 'details', 'model_info',
        'capabilities', 'renderer', 'parser', 'template_source', 'projector_info')}
    parameters = identity['parameters']
    if isinstance(parameters, str):
        # Ollama serializes defaults from a map. Preserve order within repeated keys.
        identity['parameters'] = '\n'.join(sorted(parameters.splitlines(),
            key=lambda line: line.split(maxsplit=1)[0] if line.strip() else ''))
    return identity


class ComparisonClient(OllamaClient):
    """Borrow the same private-LAN worker for every candidate and own its HTTP pool."""

    def __init__(self, settings, candidate, *, seed=11, allocation_limit=6 * 1024**3,
                 audit_path=None, transport=None):
        """Override only benchmark sampling/CPU controls; record native replies locally."""
        settings = settings.model_copy(update={'node2_ollama_model': candidate['model']})
        super().__init__(settings, transport=transport, record_prediction_aborts=True)
        self.candidate, self.seed = candidate, seed
        self.allocation_limit = allocation_limit
        self.audit_path = None if audit_path is None else Path(audit_path)
        self.phase, self.owns_model = 'metadata', False
        self.installed_digest = None
        if self.audit_path is not None:
            self.audit_path.parent.mkdir(parents=True, exist_ok=True)
            self.audit_path.open('x').close()

    def _audit(self, value):
        """Flush every native response/failure before higher-level validation proceeds."""
        if self.audit_path is not None:
            with self.audit_path.open('a') as stream:
                stream.write(json.dumps(value, ensure_ascii=False, allow_nan=False) + '\n')
                stream.flush()

    async def _request(self, node, endpoint, schema, *, payload=None, timeout_seconds):
        """Freeze benchmark options while retaining native prompts and response counters."""
        generated = endpoint == '/api/generate' and bool(payload and payload.get('prompt'))
        if generated:
            payload = dict(payload)
            payload['options'] = dict(payload['options'], seed=self.seed, num_gpu=0,
                                      temperature=0, repeat_penalty=1.1)
            if self.candidate['thinking']:
                payload['think'] = False
        try:
            parsed, latency = await super()._request(node, endpoint, NativeGeneration if generated else schema,
                                                    payload=payload, timeout_seconds=timeout_seconds)
        except BaseException as exc:
            error = dict(type=type(exc).__name__)
            if isinstance(exc, OllamaError):
                error.update(kind=exc.kind, status_code=exc.status_code, server_error=exc.server_error,
                             latency_ms=exc.latency_ms)
            self._audit(dict(phase=self.phase, endpoint=endpoint, request=payload, error=error))
            raise
        self._audit(dict(phase=self.phase, endpoint=endpoint, request=payload,
                         response=parsed.model_dump(mode='json'), latency_ms=latency))
        if generated:
            if not parsed.done or parsed.model != self.candidate['model']:
                raise ValueError('native generation is unfinished or uses another model')
            if parsed.thinking:
                raise ValueError('unexpected thinking output; fix model/template before comparing')
            if parsed.prompt_eval_count is not None and parsed.prompt_eval_count + (parsed.eval_count or 0) > payload['options']['num_ctx']:
                raise ValueError('native token counts exceed the declared context window')
            await self.allocation()
        return parsed, latency

    async def metadata(self, endpoint, payload=None):
        """Read native local metadata; this helper does not generate tokens."""
        parsed, _ = await self._request('node2', endpoint, Metadata, payload=payload,
                                        timeout_seconds=self.settings.ollama_health_timeout_seconds)
        return parsed.root

    async def describe(self):
        """Require a local installed artifact with a supported, reviewable native template."""
        health = await self.ping('node2')
        raw_tags = await self.metadata('/api/tags')
        raw = next((m for m in raw_tags['models'] if m['name'] == self.candidate['model']), None)
        if raw is None:
            raise ValueError(f"candidate {self.candidate['model']} is not installed; no automatic download")
        if raw.get('remote_host') or raw.get('remote_model') or self.candidate['model'].endswith(':cloud'):
            raise ValueError('cloud/remote model artifacts are excluded')
        inventory = await self.list_models('node2')
        installed = next(m for m in inventory.models if m.name == self.candidate['model'])
        if installed.digest is None or len(installed.digest) != 64 or any(c not in '0123456789abcdef' for c in installed.digest):
            raise ValueError('installed model needs a full SHA-256 digest')
        if installed.quantization_level != self.candidate['quantization'] or not installed.size_bytes:
            raise ValueError('installed quantization/size differs from candidate specification')
        show = await self.metadata('/api/show', dict(model=self.candidate['model'], verbose=False))
        if show.get('remote_host') or show.get('remote_model'):
            raise ValueError('remote inference is excluded')
        capabilities = show.get('capabilities', [])
        if 'completion' not in capabilities or ('thinking' in capabilities) != self.candidate['thinking']:
            raise ValueError('candidate completion/thinking capabilities differ')
        info = show.get('model_info', {})
        if info.get('tokenizer.ggml.model') != 'gpt2':
            raise ValueError('this comparison requires verified byte-level BPE metadata')
        architecture = info.get('general.architecture')
        context = info.get(f'{architecture}.context_length')
        if type(context) is not int or context < 8192:
            raise ValueError('candidate metadata must support the fixed 8192-token window')
        if not show.get('template') and not show.get('renderer') and show.get('template_source') != 'gguf_chat_template':
            raise ValueError('effective native prompt template is unavailable')
        if self.installed_digest is None:
            self.installed_digest = installed.digest
        if show.get('details', {}).get('quantization_level') != installed.quantization_level:
            raise ValueError('show and inventory quantization differ')
        identity = show_identity(show)
        return dict(id=self.candidate['id'], model=self.candidate['model'], installed=asdict(installed),
                    server_version=health.version, show=identity, show_sha256=digest(identity))

    async def assert_idle(self):
        """Refuse to evict another workload; execution requires a dedicated idle worker."""
        if (await self.metadata('/api/ps'))['models']:
            raise ValueError('worker has resident models; stop them explicitly before this comparison')

    async def load(self):
        """Load only this benchmark-owned artifact, keeping load cost separate from cases."""
        await self.assert_idle()
        self.phase, self.owns_model = 'load', True
        parsed, _ = await self._request('node2', '/api/generate', Metadata,
            payload=dict(model=self.candidate['model'], prompt='', stream=False, keep_alive='5m',
                options=dict(num_ctx=8192, num_thread=self.settings.node_threads('node2'), num_gpu=0)),
            timeout_seconds=self.settings.ollama_inference_timeout_seconds)
        if parsed.root.get('done') is not True or parsed.root.get('response', ''):
            raise ValueError('load control unexpectedly generated content')
        await self.allocation()

    async def allocation(self):
        """Record Ollama-reported allocation; this is not sampled OS RSS or peak RAM."""
        models = (await self.metadata('/api/ps'))['models']
        if len(models) != 1 or models[0].get('name') != self.candidate['model']:
            raise ValueError('worker residency changed during the comparison')
        model = models[0]
        size, vram, context = (model.get(k) for k in ('size', 'size_vram', 'context_length'))
        if (type(size) is not int or not 0 < size <= self.allocation_limit or type(vram) is not int
                or vram != 0 or context != 8192 or model.get('digest') != self.installed_digest):
            raise ValueError('resident model exceeds allocation budget or differs from CPU/context configuration')
        return model

    async def unload(self):
        """Release only the artifact explicitly loaded by this benchmark block."""
        if self.owns_model:
            self.phase = 'unload'
            parsed, _ = await self._request('node2', '/api/generate', Metadata,
                payload=dict(model=self.candidate['model'], prompt='', stream=False, keep_alive=0),
                timeout_seconds=self.settings.ollama_inference_timeout_seconds)
            if parsed.root.get('done') is not True:
                raise ValueError('unload did not complete')
            self.owns_model = False
            await self.assert_idle()
