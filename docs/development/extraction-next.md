# Revised extraction investigation order

The latest microtask screen completed all 20 model/arm cells and all 60 passage
opportunities without timeout. It demonstrated that smaller literal-copy work
with controller reconstruction can be useful on a constrained worker. The
Llama 1B bundled/examples configuration delivered all three passages exactly at
about 7.9 seconds per passage. This is not a general model selection: the source
router supplies semantic templates, the deterministic parser already solves those
forms, and only one seed/three related sources were measured.

The next work follows this order, one phase at a time:

1. **Broaden development sources.** Keep the frozen Llama 1B microtask pipeline
   and deterministic parser as controls. Add paraphrases, realistic qualifications,
   ambiguity and unsupported inputs; expose routing coverage and inherited
   document provenance. The [accepted revision-2 corpus](../../benchmarks/extraction/generalization/README.md)
   and [Phase 1 checks](../testing/generalization_stage1.md) now implement this
   review step. No inference or additional router is included. The reconciled labels are accepted in the separate approval receipt.
2. **Screen one encoder candidate.** Start with its supported local runtime.
   Test complete claims, qualifier attachment and escalation errors on the
   reviewed corpus, alongside the unchanged controls. Exact source spans and
   confidence scores do not establish semantic entailment. ONNX/OpenVINO export
   or acceleration must be verified, not assumed.
3. **Compare Ollama and llama.cpp on the same Llama 1B artifact.** Hold weights,
   quantization, effective template, context, sampler and hardware constant as
   closely as feasible. Separate cold load, prompt processing, decoding and cache
   reuse. Do not attribute the old failures to a default temperature that the
   measured requests already overrode.
4. **Add one specialized extraction model.** Verify its exact artifact, native
   extraction prompt, backend compatibility and license, then evaluate its
   contribution to complete usable claims. Tune cache, speculation or batching
   only where measured bottlenecks justify the extra configuration space.

These phases are separate from the original capstone and earlier development
numbering. Phase 1 is accepted; the [Phase 2 encoder screen](../testing/encoder_stage2.md)
is implemented for offline review. No automatic encoder
download, model pull, backend replacement, VM change or live inference follows
from agreeing to this order.

After those comparisons, trace facts through admission, qualified storage,
updates, pruning and retrieval before claiming end-to-end memory benefit. Compare
deadline-qualified complete delivery, source-family coverage, fallback cost,
worker readiness and coordinator busy time separately. A reduction in coordinator
compute does not automatically reduce response latency; worker/queue/network/
validation costs remain on the critical path. Quality thresholds must be agreed
before held-out evaluation; do not accept an arbitrary F1 loss as a speed trade.

The final product should support interchangeable models/backends, arbitrary
participating nodes and equivalent cross-platform capability records. Current
Ollama role mapping and Linux inventory collection are experimental adapters,
not the final architecture. Keep accuracy, auditability, speed and then size in
that priority order, and keep research tools outside the concise runtime.
