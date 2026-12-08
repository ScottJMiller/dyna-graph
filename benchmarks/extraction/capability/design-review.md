# Extraction and Validation Capability Battery: design review

Status: **Proposed; no measured battery run**.

| Decision | Proposal | Review focus |
| --- | --- | --- |
| Capability definition | Conditional profile for model digest + quantization + runtime + hardware + prompt/schema/settings | Do not infer a universal model maximum. |
| Workloads | 72 development / 72 confirmation cases; three phrasing families per split | Inspect full expected claims, qualifications and family diversity. |
| Representational conventions | Full identifiers; nonnumeric `text`; typed quantities; trigger `scope`; disapplying exceptions; explicit pronoun bindings | Ensure strict mismatches represent a useful contract, not arbitrary scoring trivia. |
| Mixed passages | Two fixed target-unit claims; unrelated facts added under an explicit task scope | Background text is factual but not requested for that task. |
| Ordering | Contiguous frontiers only for fact count and background characters | Logical operators and references are categorical skills, not a universal ladder. |
| Latency | Exploratory 5/15/30/60/120/300 s targets | Which deadlines should become binding for interactive/background use? |
| Safety limit | 1200 s per request; at most one correction | Sufficient to evaluate slower outputs; timeouts stay unknown accuracy. |
| Quality gates | 0.95 precision, 0.95 recall, 0.90 exact agreement; valid, complete measurements | Small cells do not establish statistical reliability. |
| First execution | Eight-case screening for one candidate, after approval | Do not start 216-case profiles or a four-model matrix automatically. |
| Hardware | Private worker inventory, physical host inventory for VMs, fixed guest allocation | Verify kernel, CPU type, vCPUs/affinity, RAM, contention and swap. |
| Confirmation | Separately gated after a completed full development profile with matching frozen configuration | Do not tune on confirmation predictions. |
| Future scope | Backend/model exploration and end-to-end admission/retrieval measurements | Current results measure extraction/validation only. |

Suggested review order:

1. Decide whether the public representation policy and level/axis definitions
   answer the capability question.
2. Review the development source/expected pairs. Mark decisions and revisions in
   `development-review.md`; resolve ambiguities before approving its checksum.
3. Review the proposed deadlines, gates, single-model screening plan and hardware
   recording requirements. They are editable proposals, not established utility
   thresholds.
4. Freeze the accepted corpus/configuration/implementation before development
   inference. Keep confirmation predictions unseen during tuning.

Decision: Unreviewed
