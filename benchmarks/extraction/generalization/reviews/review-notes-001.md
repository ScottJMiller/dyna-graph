All **51 cards** (`30` new synthetic, `3` original anchors, and `18` existing OSHA/FDA/NIOSH excerpts) parse cleanly as valid JSON with in-bounds character offsets, and the semantic coverage across templates, paraphrases, qualifications, and robustness edge cases is strong. Several specific items need revision or confirmation before accepting the manifest:

### 1. Mechanical Issue Across All 33 Synthetic & Anchor Cards

* **`source_sha256` mismatch (33/33 cards):** Every `source_sha256` in `authored-synthetic` (30) and `original-microtask-anchor` (3) differs from `sha256(Source)` (both with and without a trailing `\n`). Before locking the manifest, verify what exact string or envelope was hashed so offline replay and provenance checks don't fail.
* **Duplicate `source_sha256` across different task scopes:** `gen-dev-two-materials-template` and `gen-dev-focus-multiple-subjects` share the exact same `Source` and `source_sha256`, differing only in `Task scope` (`all assertions` vs. `Module Alder`). Ensure your runner and cache key on `(source_sha256, task_scope)` rather than `source_sha256` alone.

### 2. Synthetic Cards to Revise or Clarify

* **`gen-dev-unsupported-after-supported` (Clarify ID / Intent):** The card ID implies the second sentence (`Operator Mina must inspect Module Alder before opening Module Alder.`) is unsupported, yet both sentences are annotated as valid `claims` (matching `gen-dev-temporal-before`). In practice, this tests **router-unsupported** (mixed easy + complex) rather than **vocabulary-unsupported** (`gen-dev-unsupported-quantity`). Rename the card or note this distinction in `Review notes` to avoid confusion.
* **`gen-dev-clear-pronoun` (Confirm Binding Convention):** `claims[1]` retains `"subject": "They"` with `subject_binding: "operator"` and `bindings` pointing to `"Operator Mina"` (`[0, 13]`). This is consistent with `ex2-document-niosh-02` (`"Their effectiveness"`), so it can be accepted as-is as long as your scorer evaluates `subject_binding`/`bindings` rather than expecting surface-form replacement.
* **`gen-dev-ambiguous-pronoun` (Policy Confirmation):** Rejecting recency bias (`"Module Birch"`) and placing `"It must not be opened."` (`[64, 86]`) into `unresolved` (`reason: "ambiguous"`) is the right conservative policy for safety-critical memory—recommend **Accept**.
* **`gen-dev-formatting-noise` & `gen-dev-unknown-proper-name` (Strong Robustness Cases):** Using `claims: []` (with no `unresolved`) for pure punctuation vs. `unresolved` for `"Unknown"` (`gen-dev-unknown-material`) vs. a valid claim for `"Unknown Sensor"` (`gen-dev-unknown-proper-name`) cleanly separates noise, missing values, and literal proper names—recommend **Accept**.

### 3. Evidence-Span Granularity Note (For Future Span-Anchored Scoring)

* Across all 51 cards, `bindings` and `unresolved` use tight character offsets (e.g., `[41, 45]`, `[64, 86]`), whereas every `claims[*].evidence` block spans `[0, len(source)]` (the entire excerpt). That is fine for passage-level attribution, but on multi-claim cards (`gen-dev-two-materials-template`, `gen-dev-mixed-template`, `gen-dev-two-owner-conditions`), passage-wide offsets cannot verify whether a worker grounded each claim to its own clause. If you adopt span-anchored scoring from the research plan, tightening `claims[*].evidence` to clause/sentence offsets on multi-claim cards would make ownership errors directly measurable.

### Summary Decision Recommendation

* **Accept as-is (pending `source_sha256` reconciliation):** `supported_templates` (6), `paraphrases` (6), `qualifications` (10, confirming `gen-dev-clear-pronoun` binding convention), `robustness` (7 of 8), `original_anchors` (3), and `documents_*` (18).
* **Revise / Clarify:** `gen-dev-unsupported-after-supported` (card name/note vs. `claims` label), plus regenerate/verify `source_sha256` across all 33 synthetic/anchor cards before computing the new manifest hash.