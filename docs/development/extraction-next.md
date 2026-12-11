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
2. **Screen one encoder candidate — completed; primary-extractor role deprioritized.**
   The [full record screen](encoder-screen-001.md) and
   [bounded native/span diagnostic](encoder-span-001.md) are preserved. The
   checkpoint passed native examples but did not improve complete-fact coverage
   over its parser control. Further narrowing is paused pending a concrete need.
   Start any future encoder work with its supported local runtime.
   Test complete claims, qualifier attachment and escalation errors on the
   reviewed corpus, alongside the unchanged controls. Exact source spans and
   confidence scores do not establish semantic entailment. ONNX/OpenVINO export
   or acceleration must be verified, not assumed.
3. **Compare Ollama and llama.cpp on the same Llama 1B artifact — completed.**
   The [Phase 3 protocol](../testing/backend_comparison.md) adds native-reference,
   shared raw microtask and full qualified-extraction workloads. The installed
   bundled server permits matching the observed engine as well as weights.
   The [completed comparison](backend-comparison-001.md) found identical paired
   returned text: 8/51 exact microtask passages and 2/51 qualified passages on
   either backend, with 26 qualified deadlines each and negligible overall timing
   difference. It supports retaining the current backend. Broader accuracy stays
   separate from the router-limited speed control. Hold weights,
   quantization, effective template, context, sampler and hardware constant as
   closely as feasible. Separate cold load, prompt processing, decoding and cache
   reuse. Do not attribute the old failures to a default temperature that the
   measured requests already overrode.
4. **Compare three native extraction candidates — completed.** The
   [Phase 4 protocol](../testing/specialist_extraction.md) expands this phase to
   NuExtract-1.5-tiny, NuExtract-1.5-smol and Qwen3-1.7B, serially on the same
   accepted sources. The [completed report](specialist-extraction-001.md) separates
   native smoke capability from full-contract delivery and documents limitations.
   Verify each exact artifact, native
   extraction prompt, backend compatibility and license, then evaluate its
   contribution to complete usable claims. Tune cache, speculation or batching
   only where measured bottlenecks justify the extra configuration space.

These phases are separate from the original capstone and earlier development
numbering. Phase 1 is accepted and Phase 2 has been reviewed. Phase 3 has completed its
approved comparison and is accepted. Phase 4 has completed its approved comparison and awaits review;
later pipeline changes remain deferred. No production backend
replacement, new model pull or VM change is authorized merely by this order.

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
