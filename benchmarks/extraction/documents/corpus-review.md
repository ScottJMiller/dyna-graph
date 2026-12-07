# Document-derived extraction review

**Legacy SPO labels — human review pending. No measured evaluation has run.**

For the proposed future representation, start with the
[six qualified-claim examples](qualified-claims-review.md) and
[draft contract](../../../docs/development/qualified-claims.md). This sheet remains
a diagnostic reference for the existing extractor; the long predicates below
are not the proposed graph vocabulary. No machine labels, source spans or
corpus fingerprints have been changed by the design review.

Review each original section, normalized excerpt and proposed label. Offsets use
zero-based `[start, end)` Unicode characters. Source offsets select a passage in
the checked-in *selection snapshot*, not the PDF byte stream. Evidence offsets
select a quote within that case. Gold labels and meaning prompts never enter the
model request. The sources are frozen descriptions of what these editions state,
not determinations of current law or engineering correctness.

Exact matching cannot prove that scope, attribution, prerequisites and exceptions
survived. “Meaning checks” are manual review prompts and are **not scored**.
Classify a failure after inspecting the raw output: omission, unsupported claim,
wrong attribution, qualifier/order loss, reasonable unlisted paraphrase, source
ambiguity or a representation limitation. Do not automatically label a model
error as a schema limitation. Resolve disputed labels before baseline execution.

Six excerpts per document share source context. The 18 development passages
come from OSHA/FDA/NIOSH; the 12 held-out passages come from NASA/FAA. No source
document crosses the split. Keep held-out predictions unseen during development.
See [source and annotation policy](README.md).

Corpus SHA-256: `469dab1d673681e3b617096325d4e4698bed83cf0b56753c606c216bf98f7ef2`.

## ex2-document-osha-00

Split: **development**; document: **osha**; section: `d-1`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [0, 282).

```text
(1) Preparation for shutdown. Before an authorized or affected employee turns off a machine or equipment, the authorized employee shall have knowledge of the type and magnitude of the energy, the hazards of the energy to be controlled, and the method or means to control the energy.
```

**Required facts**

- `authorized employee` → `must_know_before_shutdown` → `type and magnitude of the energy`.
  Evidence characters [0, 282): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `authorized employee` → `must_know_before_shutdown` → `hazards of the energy to be controlled`.
  Evidence characters [0, 282): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `authorized employee` → `must_know_before_shutdown` → `method or means to control the energy`.
  Evidence characters [0, 282): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Knowledge is required before shutdown, not merely at some later time.

Review status: pending.

## ex2-document-osha-01

Split: **development**; document: **osha**; section: `d-2`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [284, 575).

```text
(2) Machine or equipment shutdown. The machine or equipment shall be turned off or shut down using the procedures established for the machine or equipment. An orderly shutdown must be utilized to avoid any additional or increased hazard(s) to employees as a result of the equipment stoppage.
```

**Required facts**

- `machine or equipment` → `must_be_shut_down_using` → `procedures established for the machine or equipment`.
  Evidence characters [0, 291): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `orderly shutdown` → `must_avoid` → `additional or increased hazard(s) to employees`.
  Evidence characters [0, 291): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-osha-02

Split: **development**; document: **osha**; section: `d-3`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [577, 831).

```text
(3) Machine or equipment isolation. All energy isolating devices that are needed to control the energy to the machine or equipment shall be physically located and operated in such a manner as to isolate the machine or equipment from the energy source(s).
```

**Required facts**

- `energy isolating devices` → `must_be` → `physically located and operated`.
  Evidence characters [0, 254): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `machine or equipment` → `must_be_isolated_from` → `energy source(s)`.
  Evidence characters [0, 254): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The requirement concerns all devices needed to control the energy, not an arbitrary single device.

Review status: pending.

## ex2-document-osha-03

Split: **development**; document: **osha**; section: `d-4-i-ii`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [833, 1123).

```text
(4) Lockout or tagout device application. (i) Lockout or tagout devices shall be affixed to each energy isolating device by authorized employees. (ii) Lockout devices, where used, shall be affixed in a manner to that will hold the energy isolating devices in a ‘‘safe’’ or ‘‘off’’ position.
```

**Required facts**

- `Lockout or tagout devices` → `must_be_affixed_by` → `authorized employees`.
  Evidence characters [0, 290): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Lockout or tagout devices` → `must_be_affixed_to` → `each energy isolating device`.
  Evidence characters [0, 290): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Lockout devices` → `must_hold_energy_isolating_devices_in` → `‘‘safe’’ or ‘‘off’’ position`.
  Evidence characters [0, 290): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-osha-04

Split: **development**; document: **osha**; section: `d-5-6`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [1125, 1846).

```text
(5) Stored energy. (i) Following the application of lockout or tagout devices to energy isolating devices, all potentially hazardous stored or residual energy shall be relieved, disconnected, restrained, and otherwise rendered safe. (ii) If there is a possibility of reaccumulation of stored energy to a hazardous level, verification of isolation shall be continued until the servicing or maintenance is completed, or until the possibility of such accumulation no longer exists. (6) Verification of isolation. Prior to starting work on machines or equipment that have been locked out or tagged out, the authorized employee shall verify that isolation and deenergization of the machine or equipment have been accomplished.
```

**Required facts**

- `stored or residual energy` → `following_device_application_must_be` → `relieved, disconnected, restrained, and otherwise rendered safe`.
  Evidence characters [0, 721): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `verification of isolation` → `if_energy_may_reaccumulate_must_continue_until` → `servicing or maintenance is completed, or until the possibility of such accumulation no longer exists`.
  Evidence characters [0, 721): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `authorized employee` → `before_starting_work_must_verify` → `isolation and deenergization of the machine or equipment have been accomplished`.
  Evidence characters [0, 721): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Preserve both the possibility-of-reaccumulation condition and the two termination alternatives.
- Verification precedes starting work; endpoint grounding alone does not check temporal order.

Review status: pending.

## ex2-document-osha-05

Split: **development**; document: **osha**; section: `e-3`.

Original: [29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)](https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf). Edition: 2025 annual CFR edition, pp. 504–505.

Snapshot: [sources/osha.txt](sources/osha.txt), source characters [1848, 2953).

```text
(3) Lockout or tagout devices removal. Each lockout or tagout device shall be removed from each energy isolating device by the employee who applied the device. Exception to paragraph (e)(3): When the authorized employee who applied the lockout or tagout device is not available to remove it, that device may be removed under the direction of the employer, provided that specific procedures and training for such removal have been developed, documented and incorporated into the employer’s energy control program. The employer shall demonstrate that the specific procedure provides equivalent safety to the removal of the device by the authorized employee who applied it. The specific procedure shall include at least the following elements: (i) Verfication by the employer that the authorized employee who applied the device is not at the facility; (ii) Making all reasonable efforts to contact the authorized employee to inform him/her that his/her lockout or tagout device has been removed; and (iii) Ensuring that the authorized employee has this knowledge before he/ she resumes work at that facility.
```

**Required facts**

- `lockout or tagout device` → `normally_removed_by` → `employee who applied the device`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `device` → `when_applying_employee_unavailable_may_be_removed_under` → `direction of the employer`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `specific procedures and training` → `must_be` → `developed, documented and incorporated into the employer’s energy control program`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `specific procedure` → `must_provide` → `equivalent safety`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `employer` → `must_verify` → `authorized employee who applied the device is not at the facility`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `employer` → `must_make` → `all reasonable efforts to contact the authorized employee`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `authorized employee` → `must_have_removal_knowledge_before` → `resumes work at that facility`.
  Evidence characters [0, 1105): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The employer exception requires the stated safeguards; it is not unconditional permission to remove another employee’s lock.
- Retain the source spelling “Verfication”; do not silently correct source text.

Review status: pending.

## ex2-document-fda-00

Split: **development**; document: **fda**; section: `3-501-14-a`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [0, 216).

```text
3-501.14 Cooling. (A) Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled: 1. Within 2 hours from 57ºC (135ºF) to 21ºC (70ºF); P and 2. Within a total of 6 hours from 57ºC (135ºF) to 5ºC (41ºF) or less. P
```

**Required facts**

- `Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `first_cooling_stage` → `Within 2 hours from 57ºC (135ºF) to 21ºC (70ºF)`.
  Evidence characters [0, 216): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `total_cooling_deadline` → `Within a total of 6 hours from 57ºC (135ºF) to 5ºC (41ºF) or less`.
  Evidence characters [0, 216): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Six hours is the total from 135ºF, not six additional hours after reaching 70ºF.
- Both stages are required; unit conversion need not be inferred.

Review status: pending.

## ex2-document-fda-01

Split: **development**; document: **fda**; section: `3-501-14-b`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [218, 415).

```text
(B) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled within 4 hours to 5°C (41°F) or less if prepared from ingredients at ambient temperature, such as reconstituted FOODS and canned tuna. P
```

**Required facts**

- `TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `if_prepared_from_ambient_ingredients_cooling_deadline` → `within 4 hours to 5°C (41°F) or less`.
  Evidence characters [0, 197): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The four-hour rule is conditional on ambient-temperature ingredients. Examples are not universal claims about all tuna.

Review status: pending.

## ex2-document-fda-02

Split: **development**; document: **fda**; section: `3-501-14-c-d`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [417, 886).

```text
(C) Except as specified under ¶ (D) of this section, a TIME/TEMPERATURE CONTROL FOR SAFETY FOOD received in compliance with laws allowing a temperature above 5°C (41°F) during shipment from the supplier as specified in ¶ 3-202.11(B), shall be cooled within 4 hours to 5°C (41°F) or less. P (D) Raw EGGS shall be received as specified under ¶ 3-202.11(C) and immediately placed in refrigerated equipment that maintains an ambient air temperature of 7°C (45°F) or less. P
```

**Required facts**

- `TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `when_lawfully_received_above_5c_except_raw_eggs_cooling_deadline` → `within 4 hours to 5°C (41°F) or less`.
  Evidence characters [0, 469): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Raw EGGS` → `must_be_immediately_placed_in` → `refrigerated equipment`.
  Evidence characters [0, 469): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `refrigerated equipment` → `for_raw_eggs_must_maintain_ambient_air_temperature` → `7°C (45°F) or less`.
  Evidence characters [0, 469): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Keep the shipment-law qualification and the raw-egg exception together.
- 7°C describes equipment ambient air, not an asserted egg internal temperature.

Review status: pending.

## ex2-document-fda-03

Split: **development**; document: **fda**; section: `3-501-15-a`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [888, 1448).

```text
3-501.15 Cooling Methods. (A) Cooling shall be accomplished in accordance with the time and temperature criteria specified under § 3-501.14 by using one or more of the following methods based on the type of FOOD being cooled: (1) Placing the FOOD in shallow pans; Pf (2) Separating the FOOD into smaller or thinner portions; Pf (3) Using rapid cooling EQUIPMENT; Pf (4) Stirring the food in a container placed in an ice water bath; Pf (5) Using containers that facilitate heat transfer; Pf (6) Adding ice as an ingredient; Pf or (7) Other effective methods. Pf
```

**Required facts**

- `Cooling` → `must_follow` → `time and temperature criteria specified under § 3-501.14`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Placing the FOOD in shallow pans`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Separating the FOOD into smaller or thinner portions`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Using rapid cooling EQUIPMENT`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Stirring the food in a container placed in an ice water bath`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Using containers that facilitate heat transfer`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Adding ice as an ingredient`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cooling` → `permitted_method` → `Other effective methods`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- These are alternatives chosen for the food, not a mandatory sequence of seven steps.

Review status: pending.

## ex2-document-fda-04

Split: **development**; document: **fda**; section: `3-501-15-b`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [1450, 1862).

```text
(B) When placed in cooling or cold holding EQUIPMENT, FOOD containers in which FOOD is being cooled shall be: (1) Arranged in the EQUIPMENT to provide maximum heat transfer through the container walls; and (2) Loosely covered, or uncovered if protected from overhead contamination as specified under Subparagraph 3-305.11(A)(2), during the cooling period to facilitate heat transfer from the surface of the FOOD.
```

**Required facts**

- `FOOD containers` → `during_cooling_must_be_arranged_for` → `maximum heat transfer through the container walls`.
  Evidence characters [0, 412): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `FOOD containers` → `during_cooling_may_be` → `Loosely covered`.
  Evidence characters [0, 412): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `FOOD containers` → `during_cooling_may_be_uncovered_if` → `protected from overhead contamination`.
  Evidence characters [0, 412): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

- `FOOD containers` → `may_be_uncovered_unconditionally` → `uncovered`.
  Evidence characters [0, 412): the full excerpt above.
  Rationale: Explicitly disallowed or overgeneralized candidate; retain source qualification.

**Meaning checks — manual, not scored**

- Do not turn the conditional uncovered option into unconditional permission.

Review status: pending.

## ex2-document-fda-05

Split: **development**; document: **fda**; section: `3-501-16`.

Original: [Food Code 2022 — cooling and adjacent holding provisions](https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf). Edition: 2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76.

Snapshot: [sources/fda.txt](sources/fda.txt), source characters [1864, 2944).

```text
3-501.16 Time/Temperature Control for Safety Food, Hot and Cold Holding. (A) Except during preparation, cooking, or cooling, or when time is used as the public health control as specified under §3-501.19, and except as specified under ¶ (B) and in ¶ (C) of this section, TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be maintained: (1) At 57°C (135°F) or above, except roasts cooked to a temperature and for a time specified in ¶ 3-401.11(B) or reheated as specified in ¶ 3-403.11(E) may be held at a temperature of 54°C (130°F) or above; P or (2) At 5°C (41°F) or less. P (B) EGGS that have not been treated to destroy all viable Salmonellae shall be stored in refrigerated EQUIPMENT that maintains an ambient air temperature of 7°C (45°F) or less. P (C) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form may be maintained outside of the temperature control requirements, as specified under ¶ (A) of this section, while contained within specially designed EQUIPMENT that complies with the design and construction requirements as specified under ¶ 4-204.13(E).
```

**Required facts**

- `TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `default_hot_holding_temperature` → `57°C (135°F) or above`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `TIME/TEMPERATURE CONTROL FOR SAFETY FOOD` → `default_cold_holding_temperature` → `5°C (41°F) or less`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `roasts` → `when_specified_cooking_or_reheating_requirements_met_may_be_held_at` → `54°C (130°F) or above`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `EGGS that have not been treated to destroy all viable Salmonellae` → `must_be_stored_in` → `refrigerated EQUIPMENT`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `refrigerated EQUIPMENT` → `for_untreated_eggs_must_maintain_ambient_air_temperature` → `7°C (45°F) or less`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form` → `outside_temperature_control_only_while_contained_within` → `specially designed EQUIPMENT that complies with the design and construction requirements as specified under ¶ 4-204.13(E)`.
  Evidence characters [0, 1080): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Default holding limits have preparation/cooking/cooling/time-control and specified-equipment exceptions.
- The equipment clause is a cross-reference; do not claim the referenced design requirements were extracted from this excerpt.

Review status: pending.

## ex2-document-niosh-00

Split: **development**; document: **niosh**; section: `4-4-first`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [0, 1025).

```text
Engineering controls reduce user exposures by removing the hazard from the process or by placing a barrier between the hazard and the user. Properly designed, used, and maintained engineering controls protect users effectively without placing primary responsibility of implementation on the user. For example, acceptable room ventilation should help remove particles and maintain a healthy work environment. Based on assessing three makerspaces at a university, Secondo et al. [2020] recommended a minimum of six air changes per hour (ACH) within the makerspace and/or using a portable HEPA (high efficiency particulate air) filter to lower ultrafine particle concentrations during printer operation. A study by Viitanen et al. [2021] concluded that for regular or long-time use of desktop 3D printers, the general ventilation specification of three ACH was not a sufficient control measure for ultrafine emissions. Some localities may also have specific codes that require mechanical exhaust in addition to room ventilation.
```

**Required facts**

- `Engineering controls` → `reduce` → `user exposures`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Engineering controls` → `mechanism` → `removing the hazard from the process or by placing a barrier between the hazard and the user`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Secondo et al. [2020]` → `recommended_within_assessed_makerspaces` → `a minimum of six air changes per hour (ACH)`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Secondo et al. [2020]` → `recommended_and_or` → `using a portable HEPA (high efficiency particulate air) filter`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Viitanen et al. [2021]` → `for_regular_or_long_time_desktop_printing_found_insufficient` → `three ACH`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Some localities` → `may_have` → `specific codes that require mechanical exhaust in addition to room ventilation`.
  Evidence characters [0, 1025): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The six-ACH recommendation is attributed to a study; it is not a universal binding requirement.
- Preserve and/or alternatives and the insufficiency finding’s regular/long-time-use scope.

Review status: pending.

## ex2-document-niosh-01

Split: **development**; document: **niosh**; section: `4-4-enclosures`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [1027, 2022).

```text
Engineering controls can also include placing 3D printers inside ventilated enclosures, or installing printers under a fume hood or next to a local exhaust to provide source control. Such a strategy is more efficient than general dilution ventilation. NIOSH engineers have evaluated control of particulate emissions (including ultrafine) at the point of generation using local exhaust ventilation (LEV) and HEPA filtration [Dunn et al. 2020b, Stefaniak et al. 2019a]. Using a filtered enclosing hood placed over a 3D printer resulted in a reduction of 97% to 99% of particle emissions [Hall et al. 2019]. Viitanen et al. [2021] retrofitted an enclosure around a 3D printer and were able to reduce particle emissions by 97%. When a LEV system was attached to the enclosure and the exhausted air was vented outdoor through a HEPA filter, the reduction increased to 99% [Viitanen et al. 2021]. Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses |
```

**Required facts**

- `Engineering controls` → `can_include` → `placing 3D printers inside ventilated enclosures`.
  Evidence characters [0, 995): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Engineering controls` → `can_include` → `installing printers under a fume hood or next to a local exhaust`.
  Evidence characters [0, 995): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `filtered enclosing hood placed over a 3D printer` → `reported_particle_emission_reduction_hall_2019` → `97% to 99%`.
  Evidence characters [0, 995): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Viitanen et al. [2021]` → `reported_enclosure_particle_emission_reduction` → `97%`.
  Evidence characters [0, 995): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `LEV system` → `with_enclosure_and_outdoor_hepa_exhaust_reported_reduction` → `99%`.
  Evidence characters [0, 995): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Keep percentages attached to the cited experimental configurations; they are not guaranteed reductions for every printer.

Review status: pending.

## ex2-document-niosh-02

Split: **development**; document: **niosh**; section: `4-5-intro`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [2024, 2623).

```text
“Administrative controls” refer to employer-established work practices and policies to reduce or prevent hazardous exposures. Their effectiveness depends on employer commitment and user acceptance. Regular monitoring and reinforcement are necessary to ensure that policies and procedures are followed consistently. If the risk cannot be avoided, policies should limit personnel exposure to 3D printers, printer emissions, and associated activities. For example, keep printers in a separately ventilated room that users only enter when necessary to retrieve completed parts or do printer maintenance.
```

**Required facts**

- `“Administrative controls”` → `refer_to` → `employer-established work practices and policies`.
  Evidence characters [0, 599): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Their effectiveness` → `depends_on` → `employer commitment and user acceptance`.
  Evidence characters [0, 599): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Regular monitoring and reinforcement` → `necessary_for` → `policies and procedures are followed consistently`.
  Evidence characters [0, 599): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `policies` → `if_risk_cannot_be_avoided_should_limit` → `personnel exposure to 3D printers, printer emissions, and associated activities`.
  Evidence characters [0, 599): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The separately ventilated room is an example, not a claim that all workplaces have such a room.

Review status: pending.

## ex2-document-niosh-03

Split: **development**; document: **niosh**; section: `4-5-cleaning`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [2625, 3101).

```text
Cleaning • Cleaning work areas frequently, including between prints or daily. • Using wet wiping for cleaning purposes. • Using a HEPA-filtered vacuum. Do not dry sweep or use compressed air. • • Properly handling filters during removal, replacement, and disposal, as well as checking and replacing seals as needed. Handling and disposing of all waste materials (including cleaning materials and gloves) in compliance with all applicable federal, state, and local regulations.
```

**Required facts**

- `Cleaning` → `recommended_frequency` → `frequently, including between prints or daily`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cleaning` → `recommended_method` → `wet wiping`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Cleaning` → `recommended_method` → `HEPA-filtered vacuum`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `filters` → `must_be_properly_handled_during` → `removal, replacement, and disposal`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `all waste materials` → `disposal_must_comply_with` → `all applicable federal, state, and local regulations`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

- `Cleaning` → `recommended_method` → `dry sweep`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Explicitly disallowed or overgeneralized candidate; retain source qualification.
- `Cleaning` → `recommended_method` → `compressed air`.
  Evidence characters [0, 476): the full excerpt above.
  Rationale: Explicitly disallowed or overgeneralized candidate; retain source qualification.

**Meaning checks — manual, not scored**

- Do not promote the two expressly prohibited cleaning methods into recommendations.

Review status: pending.

## ex2-document-niosh-04

Split: **development**; document: **niosh**; section: `4-5-hot`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [3103, 3240).

```text
Hot temperatures • Turning off an FFF printer if the nozzle clogs and allowing time to ventilate and cool down before removing the cover.
```

**Required facts**

- `FFF printer` → `if_nozzle_clogs_recommended_action` → `Turning off`.
  Evidence characters [0, 137): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `removing the cover` → `must_follow_time_to` → `ventilate and cool down`.
  Evidence characters [0, 137): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Keep the clogged-nozzle condition and the ventilate/cool-before-opening order.

Review status: pending.

## ex2-document-niosh-05

Split: **development**; document: **niosh**; section: `4-6-policy`.

Original: [Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses](https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf). Edition: NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19.

Snapshot: [sources/niosh.txt](sources/niosh.txt), source characters [3242, 3895).

```text
4.6 Personal protective equipment PPE is the least effective means for controlling hazardous exposures. Proper use of PPE requires a comprehensive program and a high level of user involvement and commitment. The correct PPE must be chosen for each hazard. Supporting programs such as training, fit testing, changeout schedules, and medical assessment (for respirator usage) may be needed or required by law. PPE should not be the sole method for controlling hazardous exposures. Because PPE is only effective if properly selected, used, and maintained, PPE should be relied upon only until effective engineering and administrative controls are in place.
```

**Required facts**

- `PPE` → `effectiveness_rank` → `least effective means for controlling hazardous exposures`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Proper use of PPE` → `requires` → `a comprehensive program and a high level of user involvement and commitment`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `correct PPE` → `must_be_chosen_for` → `each hazard`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Supporting programs` → `may_be_needed_or_required` → `training, fit testing, changeout schedules, and medical assessment (for respirator usage)`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `PPE` → `should_be_relied_upon_only_until` → `effective engineering and administrative controls are in place`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

- `PPE` → `should_be` → `sole method for controlling hazardous exposures`.
  Evidence characters [0, 653): the full excerpt above.
  Rationale: Explicitly disallowed or overgeneralized candidate; retain source qualification.

**Meaning checks — manual, not scored**

- Preserve may versus must and the prohibition on relying solely on PPE.

Review status: pending.

## ex2-document-nasa-00

Split: **heldout**; document: **nasa**; section: `overview`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [0, 443).

```text
Webb has two sides, divided by its sunshield: a hot side facing the Sun and Earth, and a cold side facing out into space, away from the Sun and Earth. The solar panels, communications antenna, navigation system, and electronic systems reside on the hot side facing the Sun and Earth. The mirrors and scientific instruments, which are very sensitive to infrared radiation, are housed on the cold side, where they are protected by the sunshield.
```

**Required facts**

- `Webb` → `has` → `two sides`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `hot side` → `faces` → `Sun and Earth`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `cold side` → `faces` → `out into space, away from the Sun and Earth`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `solar panels` → `reside_on` → `hot side`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `communications antenna` → `reside_on` → `hot side`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `navigation system` → `reside_on` → `hot side`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `electronic systems` → `reside_on` → `hot side`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `mirrors and scientific instruments` → `housed_on` → `cold side`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `mirrors and scientific instruments` → `protected_by` → `sunshield`.
  Evidence characters [0, 443): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-nasa-01

Split: **heldout**; document: **nasa**; section: `primary-mirror`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [445, 1005).

```text
Primary Mirror: made up of 18 hexagonal segments that work together as a single, 6.5-meter mirror. The mirror segments are made of beryllium, a very lightweight and strong material. Each mirror segment is mounted on a hexapod with actuators that enable fine adjustments to each segment in six degrees of freedom: x and y position, piston, tip, tilt and clocking. An additional actuator at the center of each primary mirror segment provides radius of curvature control. This system enables controllers to finely time all 18 segments to work as one large mirror.
```

**Required facts**

- `Primary Mirror` → `made_up_of` → `18 hexagonal segments`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `18 hexagonal segments` → `work_together_as` → `single, 6.5-meter mirror`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `mirror segments` → `made_of` → `beryllium`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Each mirror segment` → `mounted_on` → `hexapod`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `actuators` → `enable` → `fine adjustments to each segment in six degrees of freedom`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `additional actuator` → `provides` → `radius of curvature control`.
  Evidence characters [0, 560): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Do not confuse individual mirror segments, their actuators and the assembled mirror.

Review status: pending.

## ex2-document-nasa-02

Split: **heldout**; document: **nasa**; section: `aft-optics`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [1007, 1275).

```text
Aft-Optics Subsystem: contains the fixed tertiary mirror and the fine steering mirror. The Aft-Optics Subsystem's most prominent feature is a central baffle protruding from the center of the Primary mirror. This baffle prevents stray light from entering Webb's optics.
```

**Required facts**

- `Aft-Optics Subsystem` → `contains` → `fixed tertiary mirror`.
  Evidence characters [0, 268): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Aft-Optics Subsystem` → `contains` → `fine steering mirror`.
  Evidence characters [0, 268): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `Aft-Optics Subsystem` → `has_feature` → `central baffle`.
  Evidence characters [0, 268): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `central baffle` → `protrudes_from` → `center of the Primary mirror`.
  Evidence characters [0, 268): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `baffle` → `prevents` → `stray light from entering Webb's optics`.
  Evidence characters [0, 268): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-nasa-03

Split: **heldout**; document: **nasa**; section: `secondary-mirror`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [1277, 1470).

```text
Secondary Mirror: dissects the light from the primary mirror to where it can be controlled by Webb's instruments. The secondary mirror is moveable and can be adjusted to focus on the telescope.
```

**Required facts**

- `Secondary Mirror` → `dissects` → `light from the primary mirror`.
  Evidence characters [0, 193): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `secondary mirror` → `property` → `moveable`.
  Evidence characters [0, 193): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `secondary mirror` → `can_be_adjusted_to` → `focus on the telescope`.
  Evidence characters [0, 193): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The source says “dissects”; preserve and flag that wording rather than silently correcting it or presenting it as an independently verified optical description.

Review status: pending.

## ex2-document-nasa-04

Split: **heldout**; document: **nasa**; section: `isim`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [1472, 1574).

```text
Integrated Science Instrument Module (ISIM): the structure that holds Webb's four science instruments.
```

**Required facts**

- `Integrated Science Instrument Module (ISIM)` → `holds` → `Webb's four science instruments`.
  Evidence characters [0, 102): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-nasa-05

Split: **heldout**; document: **nasa**; section: `sunshield`.

Original: [Webb Telescope Spacecraft Diagram — accompanying component descriptions](https://science.nasa.gov/asset/webb/webb-telescope-spacecraft-diagram/). Edition: Web page release date May 31, 2018; text retrieved 2026-12-05.

Snapshot: [sources/nasa.txt](sources/nasa.txt), source characters [1576, 1776).

```text
Sunshield: its five Kapton-based layers keep the infrared light (or heat) from the Sun, Earth and Moon, as well as the spacecraft bus electronics, from reaching Webb's mirrors and science instruments.
```

**Required facts**

- `Sunshield` → `has` → `five Kapton-based layers`.
  Evidence characters [0, 200): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `five Kapton-based layers` → `keep_from_reaching_webb_mirrors_and_instruments` → `infrared light (or heat) from the Sun, Earth and Moon, as well as the spacecraft bus electronics`.
  Evidence characters [0, 200): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Keep the spacecraft-electronics heat source as well as Sun/Earth/Moon; do not reverse the shielding relation.

Review status: pending.

## ex2-document-faa-00

Split: **heldout**; document: **faa**; section: `107-51-intro`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [0, 220).

```text
A remote pilot in command and the person manipulating the flight controls of the small unmanned aircraft system must comply with all of the following operating limitations when operating a small unmanned aircraft system:
```

**Required facts**

- `remote pilot in command` → `must_comply_with` → `all of the following operating limitations`.
  Evidence characters [0, 220): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `person manipulating the flight controls of the small unmanned aircraft system` → `must_comply_with` → `all of the following operating limitations`.
  Evidence characters [0, 220): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Verify entity attribution, direction and completeness against the entire excerpt.

Review status: pending.

## ex2-document-faa-01

Split: **heldout**; document: **faa**; section: `107-51-a`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [222, 318).

```text
(a) The groundspeed of the small unmanned aircraft may not exceed 87 knots (100 miles per hour).
```

**Required facts**

- `small unmanned aircraft` → `maximum_groundspeed` → `87 knots (100 miles per hour)`.
  Evidence characters [0, 96): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- The limit concerns groundspeed, not airspeed. Keep the paired units together.

Review status: pending.

## ex2-document-faa-02

Split: **heldout**; document: **faa**; section: `107-51-b`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [320, 599).

```text
(b) The altitude of the small unmanned aircraft cannot be higher than 400 feet above ground level, unless the small unmanned aircraft: (1) Is flown within a 400-foot radius of a structure; and (2) Does not fly higher than 400 feet above the structure’s immediate uppermost limit.
```

**Required facts**

- `small unmanned aircraft` → `default_altitude_limit` → `400 feet above ground level`.
  Evidence characters [0, 279): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `small unmanned aircraft` → `altitude_exception_requires_both` → `(1) Is flown within a 400-foot radius of a structure; and (2) Does not fly higher than 400 feet above the structure’s immediate uppermost limit.`.
  Evidence characters [0, 279): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

- `small unmanned aircraft` → `unconditional_maximum_altitude` → `400 feet above ground level`.
  Evidence characters [0, 279): the full excerpt above.
  Rationale: Explicitly disallowed or overgeneralized candidate; retain source qualification.

**Meaning checks — manual, not scored**

- Both structure-exception conditions are required, and ground level differs from the structure’s uppermost limit.

Review status: pending.

## ex2-document-faa-03

Split: **heldout**; document: **faa**; section: `107-51-c-minimum`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [601, 726).

```text
(c) The minimum flight visibility, as observed from the location of the control station must be no less than 3 statute miles.
```

**Required facts**

- `minimum flight visibility` → `as_observed_from_control_station_minimum` → `3 statute miles`.
  Evidence characters [0, 125): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Preserve the control-station observation point and statute-mile units.

Review status: pending.

## ex2-document-faa-04

Split: **heldout**; document: **faa**; section: `107-51-c-definition`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [728, 971).

```text
For purposes of this section, flight visibility means the average slant distance from the control station at which prominent unlighted objects may be seen and identified by day and prominent lighted objects may be seen and identified by night.
```

**Required facts**

- `flight visibility` → `means` → `average slant distance from the control station`.
  Evidence characters [0, 243): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `prominent unlighted objects` → `may_be_seen_and_identified_by` → `day`.
  Evidence characters [0, 243): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `prominent lighted objects` → `may_be_seen_and_identified_by` → `night`.
  Evidence characters [0, 243): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Do not swap the lighted/unlighted or day/night pairings.

Review status: pending.

## ex2-document-faa-05

Split: **heldout**; document: **faa**; section: `107-51-d`.

Original: [14 CFR 107.51 — Operating limitations for small unmanned aircraft](https://www.govinfo.gov/content/pkg/CFR-2025-title14-vol2/pdf/CFR-2025-title14-vol2-sec107-51.pdf). Edition: 2025 annual CFR edition, printed p. 919.

Snapshot: [sources/faa.txt](sources/faa.txt), source characters [973, 1140).

```text
(d) The minimum distance of the small unmanned aircraft from clouds must be no less than: (1) 500 feet below the cloud; and (2) 2,000 feet horizontally from the cloud.
```

**Required facts**

- `small unmanned aircraft` → `minimum_distance_below_cloud` → `500 feet`.
  Evidence characters [0, 167): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.
- `small unmanned aircraft` → `minimum_distance_horizontally_from_cloud` → `2,000 feet`.
  Evidence characters [0, 167): the full excerpt above.
  Rationale: Source-stated relationship; predicate encodes the indicated scope. Exact wording and representation require human review.

**Forbidden candidates**

None explicitly listed. Other unlisted predictions still count as strict-label false positives.


**Meaning checks — manual, not scored**

- Retain both directional limits; do not exchange vertical and horizontal distances.

Review status: pending.

