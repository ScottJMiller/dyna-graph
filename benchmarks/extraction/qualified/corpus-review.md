# Qualified-claim annotations — reconciled v2 review

**Accepted 2026-12-07: Phase 2 and all 30 reconciled v2 cases approved.**

The [approval record](reviews/approval-2026-12-07.json) pins the reviewed bytes.
Nine original Accept and 21 Revise decisions below record the submitted review;
they are not pending decisions. Frozen machine review_status fields retain the
reconciliation-time status. No real model run has occurred or is authorized by
this approval.

This version has 99 qualified claims and three unresolved fragments across the
same 30 passages. The [submitted review](reviews/2026-12-07-submitted.md.txt) is
preserved verbatim as plain text, including the original labels, your comments
and all 36 proposed JSON blocks. See the
[reconciliation decisions](reconciliation.md), [receipt](reviews/reconciliation-2026-12-07.json)
and [v1 input archive](archive/v1/README.md).

The JSON below is the current executable annotation. It replaces the original
plus-proposal layout so that each case has one unambiguous current target.
Empty optional defaults are omitted for readability; machine defaults remain
explicit in annotations.jsonl. Evidence is still literal: clarified names use
scope or explicit subject/value bindings with exact antecedent quotes. These
links are proposed interpretations, not proof produced by the grounding validator.

Review the reconciliation notes and current claims, especially independent receipt
and placement obligations, roast alternative scope, advisory NOT and coreference.
Original Accept decisions are not reset. Revised cases are not automatically
accepted merely because validation/tests pass. Canonical matching normalizes local
binding-key names and ALL/ANY order; it does not perform general logical rewriting,
unit conversion, paraphrase matching or semantic adjudication. Never pool this
format's scores with legacy SPO or v1 results.

Current annotation SHA-256: `1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44`.

## ex2-document-osha-00

Split: **development**; source: `osha`; section `d-1`.

[Source snapshot](../documents/sources/osha.txt), characters [0, 282).

```text
(1) Preparation for shutdown. Before an authorized or affected employee turns off a machine or equipment, the authorized employee shall have knowledge of the type and magnitude of the energy, the hazards of the energy to be controlled, and the method or means to control the energy.
```

Original review: **Revise**.

### Reconciliation notes

- Applied the prose request to all three clock origins; knowledge remains an obligation of the authorized employee.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "authorized employee",
  "relation": "knowledge",
  "object": {
    "type": "text",
    "text": "type and magnitude of the energy",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "before",
    "origin": "an authorized or affected employee turns off a machine or equipment",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 282
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "authorized employee",
  "relation": "knowledge",
  "object": {
    "type": "text",
    "text": "hazards of the energy to be controlled",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "before",
    "origin": "an authorized or affected employee turns off a machine or equipment",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 282
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "authorized employee",
  "relation": "knowledge",
  "object": {
    "type": "text",
    "text": "method or means to control the energy",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "before",
    "origin": "an authorized or affected employee turns off a machine or equipment",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 282
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-osha-01

Split: **development**; source: `osha`; section `d-2`.

[Source snapshot](../documents/sources/osha.txt), characters [284, 575).

```text
(2) Machine or equipment shutdown. The machine or equipment shall be turned off or shut down using the procedures established for the machine or equipment. An orderly shutdown must be utilized to avoid any additional or increased hazard(s) to employees as a result of the equipment stoppage.
```

Original review: **Revise**.

### Reconciliation notes

- Kept the machine shutdown requirement and added a linked purpose claim. The submitted composite sentence was not a literal source quote.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "machine or equipment",
  "relation": "shutdown_method",
  "object": {
    "type": "text",
    "text": "procedures established for the machine or equipment",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 291
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "machine or equipment",
  "relation": "shutdown_method",
  "object": {
    "type": "entity",
    "text": "An orderly shutdown",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 291
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "An orderly shutdown",
  "relation": "purpose",
  "object": {
    "type": "text",
    "text": "avoid any additional or increased hazard(s) to employees as a result of the equipment stoppage",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 291
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-osha-02

Split: **development**; source: `osha`; section `d-3`.

[Source snapshot](../documents/sources/osha.txt), characters [577, 831).

```text
(3) Machine or equipment isolation. All energy isolating devices that are needed to control the energy to the machine or equipment shall be physically located and operated in such a manner as to isolate the machine or equipment from the energy source(s).
```

Original review: **Revise**.

### Reconciliation notes

- Accepted the all-devices quantifier and complete device scope. The isolation method uses the literal phrase physically located and operated.

Current claims: **2**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "all energy isolating devices",
  "relation": "state",
  "object": {
    "type": "text",
    "text": "physically located and operated",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "device_scope",
    "binding": null,
    "value": {
      "type": "text",
      "text": "that are needed to control the energy to the machine or equipment",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 254
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "machine or equipment",
  "relation": "isolation",
  "object": {
    "type": "text",
    "text": "energy source(s)",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "method",
    "binding": null,
    "value": {
      "type": "text",
      "text": "physically located and operated",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 254
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-osha-03

Split: **development**; source: `osha`; section `d-4-i-ii`.

[Source snapshot](../documents/sources/osha.txt), characters [833, 1123).

```text
(4) Lockout or tagout device application. (i) Lockout or tagout devices shall be affixed to each energy isolating device by authorized employees. (ii) Lockout devices, where used, shall be affixed in a manner to that will hold the energy isolating devices in a ‘‘safe’’ or ‘‘off’’ position.
```

Original review: **Revise**.

### Reconciliation notes

- Registered function as a short relation; retained the requested complete safe/off positioning function.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "Lockout or tagout devices",
  "relation": "actor",
  "object": {
    "type": "text",
    "text": "authorized employees",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 290
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "Lockout or tagout devices",
  "relation": "attachment",
  "object": {
    "type": "text",
    "text": "each energy isolating device",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 290
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "Lockout devices",
  "relation": "function",
  "object": {
    "type": "text",
    "text": "hold the energy isolating devices in a ‘‘safe’’ or ‘‘off’’ position",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "usage",
    "binding": null,
    "value": {
      "type": "text",
      "text": "where used",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 290
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-osha-04

Split: **development**; source: `osha`; section `d-5-6`.

[Source snapshot](../documents/sources/osha.txt), characters [1125, 1846).

```text
(5) Stored energy. (i) Following the application of lockout or tagout devices to energy isolating devices, all potentially hazardous stored or residual energy shall be relieved, disconnected, restrained, and otherwise rendered safe. (ii) If there is a possibility of reaccumulation of stored energy to a hazardous level, verification of isolation shall be continued until the servicing or maintenance is completed, or until the possibility of such accumulation no longer exists. (6) Verification of isolation. Prior to starting work on machines or equipment that have been locked out or tagged out, the authorized employee shall verify that isolation and deenergization of the machine or equipment have been accomplished.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted hazardous-energy quantification and the full before-work context.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "all potentially hazardous stored or residual energy",
  "relation": "energy_control",
  "object": {
    "type": "text",
    "text": "relieved, disconnected, restrained, and otherwise rendered safe",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "after",
    "origin": "application of lockout or tagout devices to energy isolating devices",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 721
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "verification of isolation",
  "relation": "verification_duration",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "termination",
        "binding": null,
        "value": {
          "type": "text",
          "text": "servicing or maintenance is completed",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "termination",
        "binding": null,
        "value": {
          "type": "text",
          "text": "possibility of such accumulation no longer exists",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "hazard",
    "binding": null,
    "value": {
      "type": "text",
      "text": "possibility of reaccumulation of stored energy to a hazardous level",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 721
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "authorized employee",
  "relation": "verification",
  "object": {
    "type": "text",
    "text": "isolation and deenergization of the machine or equipment have been accomplished",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "before",
    "origin": "starting work on machines or equipment that have been locked out or tagged out",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 721
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-osha-05

Split: **development**; source: `osha`; section `e-3`.

[Source snapshot](../documents/sources/osha.txt), characters [1848, 2953).

```text
(3) Lockout or tagout devices removal. Each lockout or tagout device shall be removed from each energy isolating device by the employee who applied the device. Exception to paragraph (e)(3): When the authorized employee who applied the lockout or tagout device is not available to remove it, that device may be removed under the direction of the employer, provided that specific procedures and training for such removal have been developed, documented and incorporated into the employer’s energy control program. The employer shall demonstrate that the specific procedure provides equivalent safety to the removal of the device by the authorized employee who applied it. The specific procedure shall include at least the following elements: (i) Verfication by the employer that the authorized employee who applied the device is not at the facility; (ii) Making all reasonable efforts to contact the authorized employee to inform him/her that his/her lockout or tagout device has been removed; and (iii) Ensuring that the authorized employee has this knowledge before he/ she resumes work at that facility.
```

Original review: **Revise**.

### Reconciliation notes

- Separated employee absence from employer verification; preserved the source spelling Verfication and corrected employeeto. Contact purpose is explicit; this knowledge links to the quoted removal notice.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "lockout or tagout device",
  "relation": "removal_actor",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "actor",
        "binding": null,
        "value": {
          "type": "text",
          "text": "employee who applied the device",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "availability",
            "binding": "applying_employee",
            "value": {
              "type": "text",
              "text": "not available to remove it",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "oversight",
            "binding": null,
            "value": {
              "type": "text",
              "text": "direction of the employer",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "procedure",
            "binding": null,
            "value": {
              "type": "text",
              "text": "specific procedures and training for such removal have been developed, documented and incorporated into the employer’s energy control program",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "safety",
            "binding": null,
            "value": {
              "type": "text",
              "text": "equivalent safety",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "presence",
            "binding": "applying_employee",
            "value": {
              "type": "text",
              "text": "not at the facility",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "verification",
            "binding": "employer",
            "value": {
              "type": "text",
              "text": "Verfication by the employer that the authorized employee who applied the device is not at the facility",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "contact",
            "binding": "employer",
            "value": {
              "type": "text",
              "text": "all reasonable efforts to contact the authorized employee to inform him/her that his/her lockout or tagout device has been removed",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "knowledge",
            "binding": "applying_employee",
            "value": {
              "type": "text",
              "text": "this knowledge",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": "removal_notice"
            },
            "args": [],
            "references": [],
            "timing": {
              "relation": "before",
              "origin": "resumes work at that facility",
              "limit": null
            }
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "bindings": [
    {
      "role": "applying_employee",
      "mention": "employee who applied the device",
      "evidence": {
        "start": 0,
        "end": 1105
      },
      "antecedents": []
    },
    {
      "role": "employer",
      "mention": "employer",
      "evidence": {
        "start": 0,
        "end": 1105
      },
      "antecedents": []
    },
    {
      "role": "removal_notice",
      "mention": "his/her lockout or tagout device has been removed",
      "evidence": {
        "start": 942,
        "end": 991
      },
      "antecedents": [
        {
          "mention": "his/her lockout or tagout device has been removed",
          "evidence": {
            "start": 942,
            "end": 991
          }
        }
      ]
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 1105
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-fda-00

Split: **development**; source: `fda`; section `3-501-14-a`.

[Source snapshot](../documents/sources/fda.txt), characters [0, 216).

```text
3-501.14 Cooling. (A) Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled: 1. Within 2 hours from 57ºC (135ºF) to 21ºC (70ºF); P and 2. Within a total of 6 hours from 57ºC (135ºF) to 5ºC (41ºF) or less. P
```

Original review: **Revise**.

### Reconciliation notes

- Kept the two nested milestones, the shared cooling-start reference and LE comparisons. LE for the first endpoint is an explicit threshold interpretation adopted in this reconciliation, not just a formatting change.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
  "relation": "cooling_schedule",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "21ºC",
              "amount": 21.0,
              "unit": "celsius",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": {
              "relation": "within",
              "origin": "from 57ºC (135ºF)",
              "limit": {
                "type": "quantity",
                "text": "2 hours",
                "amount": 2.0,
                "unit": "hours",
                "reference": null,
                "binding": null
              }
            }
          },
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "70ºF",
              "amount": 70.0,
              "unit": "fahrenheit",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": {
              "relation": "within",
              "origin": "from 57ºC (135ºF)",
              "limit": {
                "type": "quantity",
                "text": "2 hours",
                "amount": 2.0,
                "unit": "hours",
                "reference": null,
                "binding": null
              }
            }
          }
        ],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "5ºC",
              "amount": 5.0,
              "unit": "celsius",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": {
              "relation": "within",
              "origin": "from 57ºC (135ºF)",
              "limit": {
                "type": "quantity",
                "text": "6 hours",
                "amount": 6.0,
                "unit": "hours",
                "reference": null,
                "binding": null
              }
            }
          },
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "41ºF",
              "amount": 41.0,
              "unit": "fahrenheit",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": {
              "relation": "within",
              "origin": "from 57ºC (135ºF)",
              "limit": {
                "type": "quantity",
                "text": "6 hours",
                "amount": 6.0,
                "unit": "hours",
                "reference": null,
                "binding": null
              }
            }
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 216
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-fda-01

Split: **development**; source: `fda`; section `3-501-14-b`.

[Source snapshot](../documents/sources/fda.txt), characters [218, 415).

```text
(B) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled within 4 hours to 5°C (41°F) or less if prepared from ingredients at ambient temperature, such as reconstituted FOODS and canned tuna. P
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
  "relation": "temperature",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "5°C",
          "amount": 5.0,
          "unit": "celsius",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "LE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "41°F",
          "amount": 41.0,
          "unit": "fahrenheit",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "preparation",
    "binding": null,
    "value": {
      "type": "text",
      "text": "prepared from ingredients at ambient temperature",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "timing": {
    "relation": "within",
    "origin": "prepared from ingredients at ambient temperature",
    "limit": {
      "type": "quantity",
      "text": "4 hours",
      "amount": 4.0,
      "unit": "hours",
      "reference": null,
      "binding": null
    }
  },
  "evidence": [
    {
      "start": 0,
      "end": 197
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-fda-02

Split: **development**; source: `fda`; section `3-501-14-c-d`.

[Source snapshot](../documents/sources/fda.txt), characters [417, 886).

```text
(C) Except as specified under ¶ (D) of this section, a TIME/TEMPERATURE CONTROL FOR SAFETY FOOD received in compliance with laws allowing a temperature above 5°C (41°F) during shipment from the supplier as specified in ¶ 3-202.11(B), shall be cooled within 4 hours to 5°C (41°F) or less. P (D) Raw EGGS shall be received as specified under ¶ 3-202.11(C) and immediately placed in refrigerated equipment that maintains an ambient air temperature of 7°C (45°F) or less. P
```

Original review: **Revise**.

### Reconciliation notes

- Attached the receipt reference to a separate mandatory receipt claim. Immediate placement remains mandatory after receipt; noncompliant receipt does not disable that obligation.

Current claims: **4**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
  "relation": "temperature",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "5°C",
          "amount": 5.0,
          "unit": "celsius",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "LE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "41°F",
          "amount": 41.0,
          "unit": "fahrenheit",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "receipt",
    "binding": null,
    "value": {
      "type": "text",
      "text": "received in compliance with laws allowing a temperature above 5°C (41°F) during shipment from the supplier",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [
      {
        "relation": "specified_by",
        "text": "3-202.11(B)"
      }
    ],
    "timing": null
  },
  "exceptions": [
    {
      "when": {
        "op": "EQ",
        "field": "food_type",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Raw EGGS",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      "effect": "disapply"
    }
  ],
  "timing": {
    "relation": "within",
    "origin": "received",
    "limit": {
      "type": "quantity",
      "text": "4 hours",
      "amount": 4.0,
      "unit": "hours",
      "reference": null,
      "binding": null
    }
  },
  "evidence": [
    {
      "start": 0,
      "end": 469
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "Raw EGGS",
  "relation": "placement",
  "object": {
    "type": "text",
    "text": "immediately placed in refrigerated equipment",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "timing": {
    "relation": "after",
    "origin": "received",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 469
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "refrigerated equipment",
  "relation": "air_temperature",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "air_temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "7°C",
          "amount": 7.0,
          "unit": "celsius",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "LE",
        "field": "air_temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "45°F",
          "amount": 45.0,
          "unit": "fahrenheit",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "food_type",
    "binding": null,
    "value": {
      "type": "text",
      "text": "Raw EGGS",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 469
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "rule",
  "subject": "Raw EGGS",
  "relation": "receipt",
  "object": {
    "type": "text",
    "text": "received as specified under ¶ 3-202.11(C)",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "references": [
    {
      "relation": "specified_by",
      "text": "3-202.11(C)"
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 469
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-fda-03

Split: **development**; source: `fda`; section `3-501-15-a`.

[Source snapshot](../documents/sources/fda.txt), characters [888, 1448).

```text
3-501.15 Cooling Methods. (A) Cooling shall be accomplished in accordance with the time and temperature criteria specified under § 3-501.14 by using one or more of the following methods based on the type of FOOD being cooled: (1) Placing the FOOD in shallow pans; Pf (2) Separating the FOOD into smaller or thinner portions; Pf (3) Using rapid cooling EQUIPMENT; Pf (4) Stirring the food in a container placed in an ice water bath; Pf (5) Using containers that facilitate heat transfer; Pf (6) Adding ice as an ingredient; Pf or (7) Other effective methods. Pf
```

Original review: **Revise**.

### Reconciliation notes

- Removed method-selection scope from the general criteria claim; retained it on the alternative methods claim.

Current claims: **2**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "Cooling",
  "relation": "criteria",
  "object": {
    "type": "text",
    "text": "time and temperature criteria specified under § 3-501.14",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "references": [
    {
      "relation": "specified_by",
      "text": "3-501.14"
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "Cooling",
  "relation": "method",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Placing the FOOD in shallow pans",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Separating the FOOD into smaller or thinner portions",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Using rapid cooling EQUIPMENT",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Stirring the food in a container placed in an ice water bath",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Using containers that facilitate heat transfer",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Adding ice as an ingredient",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Other effective methods",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "permitted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "selection",
    "binding": null,
    "value": {
      "type": "text",
      "text": "based on the type of FOOD being cooled",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-fda-04

Split: **development**; source: `fda`; section `3-501-15-b`.

[Source snapshot](../documents/sources/fda.txt), characters [1450, 1862).

```text
(B) When placed in cooling or cold holding EQUIPMENT, FOOD containers in which FOOD is being cooled shall be: (1) Arranged in the EQUIPMENT to provide maximum heat transfer through the container walls; and (2) Loosely covered, or uncovered if protected from overhead contamination as specified under Subparagraph 3-305.11(A)(2), during the cooling period to facilitate heat transfer from the surface of the FOOD.
```

Original review: **Revise**.

### Reconciliation notes

- Retained literal cooling as the value of the equipment field because cooling EQUIPMENT is not contiguous source text. Kept the requested cooling-period timing and purpose scope; the protection reference remains on its exact condition.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "FOOD containers",
  "relation": "arrangement",
  "object": {
    "type": "text",
    "text": "maximum heat transfer through the container walls",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "activity",
        "binding": null,
        "value": {
          "type": "text",
          "text": "FOOD is being cooled",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ANY",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cooling",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cold holding EQUIPMENT",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 412
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "FOOD containers",
  "relation": "covering",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "covering",
        "binding": null,
        "value": {
          "type": "text",
          "text": "Loosely covered",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "covering",
            "binding": null,
            "value": {
              "type": "text",
              "text": "uncovered",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "overhead_protection",
            "binding": null,
            "value": {
              "type": "text",
              "text": "protected from overhead contamination",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [
              {
                "relation": "specified_by",
                "text": "3-305.11(A)(2)"
              }
            ],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "activity",
        "binding": null,
        "value": {
          "type": "text",
          "text": "FOOD is being cooled",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ANY",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cooling",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cold holding EQUIPMENT",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "timing": {
    "relation": "during",
    "origin": "cooling period",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 412
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "FOOD containers",
  "relation": "purpose",
  "object": {
    "type": "text",
    "text": "facilitate heat transfer from the surface of the FOOD",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "activity",
        "binding": null,
        "value": {
          "type": "text",
          "text": "FOOD is being cooled",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ANY",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cooling",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "equipment",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cold holding EQUIPMENT",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "timing": {
    "relation": "during",
    "origin": "cooling period",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 412
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-fda-05

Split: **development**; source: `fda`; section `3-501-16`.

[Source snapshot](../documents/sources/fda.txt), characters [1864, 2944).

```text
3-501.16 Time/Temperature Control for Safety Food, Hot and Cold Holding. (A) Except during preparation, cooking, or cooling, or when time is used as the public health control as specified under §3-501.19, and except as specified under ¶ (B) and in ¶ (C) of this section, TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be maintained: (1) At 57°C (135°F) or above, except roasts cooked to a temperature and for a time specified in ¶ 3-401.11(B) or reheated as specified in ¶ 3-403.11(E) may be held at a temperature of 54°C (130°F) or above; P or (2) At 5°C (41°F) or less. P (B) EGGS that have not been treated to destroy all viable Salmonellae shall be stored in refrigerated EQUIPMENT that maintains an ambient air temperature of 7°C (45°F) or less. P (C) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form may be maintained outside of the temperature control requirements, as specified under ¶ (A) of this section, while contained within specially designed EQUIPMENT that complies with the design and construction requirements as specified under ¶ 4-204.13(E).
```

Original review: **Revise**.

### Reconciliation notes

- Egg and qualified-liquid exceptions apply to the general rule. The qualified roast temperature is an additional holding alternative, not an exemption from all hot/cold limits. The unresolved fragment now records unseen target provisions, not the reconciled local exception linkage.

Current claims: **5**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
  "relation": "holding_temperature",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "GE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "57°C",
              "amount": 57.0,
              "unit": "celsius",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "GE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "135°F",
              "amount": 135.0,
              "unit": "fahrenheit",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "5°C",
              "amount": 5.0,
              "unit": "celsius",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "LE",
            "field": "temperature",
            "binding": null,
            "value": {
              "type": "quantity",
              "text": "41°F",
              "amount": 41.0,
              "unit": "fahrenheit",
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "food_type",
            "binding": null,
            "value": {
              "type": "text",
              "text": "roasts",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "ANY",
            "field": null,
            "binding": null,
            "value": null,
            "args": [
              {
                "op": "EQ",
                "field": "preparation",
                "binding": null,
                "value": {
                  "type": "text",
                  "text": "cooked to a temperature and for a time specified",
                  "amount": null,
                  "unit": null,
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [
                  {
                    "relation": "specified_by",
                    "text": "3-401.11(B)"
                  }
                ],
                "timing": null
              },
              {
                "op": "EQ",
                "field": "preparation",
                "binding": null,
                "value": {
                  "type": "text",
                  "text": "reheated as specified",
                  "amount": null,
                  "unit": null,
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [
                  {
                    "relation": "specified_by",
                    "text": "3-403.11(E)"
                  }
                ],
                "timing": null
              }
            ],
            "references": [],
            "timing": null
          },
          {
            "op": "ALL",
            "field": null,
            "binding": null,
            "value": null,
            "args": [
              {
                "op": "GE",
                "field": "temperature",
                "binding": null,
                "value": {
                  "type": "quantity",
                  "text": "54°C",
                  "amount": 54.0,
                  "unit": "celsius",
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [],
                "timing": null
              },
              {
                "op": "GE",
                "field": "temperature",
                "binding": null,
                "value": {
                  "type": "quantity",
                  "text": "130°F",
                  "amount": 130.0,
                  "unit": "fahrenheit",
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [],
                "timing": null
              }
            ],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "exceptions": [
    {
      "when": {
        "op": "ANY",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "EQ",
            "field": "activity",
            "binding": null,
            "value": {
              "type": "text",
              "text": "preparation",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "activity",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cooking",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "activity",
            "binding": null,
            "value": {
              "type": "text",
              "text": "cooling",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "time_control",
            "binding": null,
            "value": {
              "type": "text",
              "text": "time is used as the public health control",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [
              {
                "relation": "specified_by",
                "text": "3-501.19"
              }
            ],
            "timing": null
          },
          {
            "op": "EQ",
            "field": "food_type",
            "binding": null,
            "value": {
              "type": "text",
              "text": "EGGS that have not been treated to destroy all viable Salmonellae",
              "amount": null,
              "unit": null,
              "reference": null,
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "ALL",
            "field": null,
            "binding": null,
            "value": null,
            "args": [
              {
                "op": "EQ",
                "field": "food_type",
                "binding": null,
                "value": {
                  "type": "text",
                  "text": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form",
                  "amount": null,
                  "unit": null,
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [],
                "timing": null
              },
              {
                "op": "EQ",
                "field": "equipment",
                "binding": null,
                "value": {
                  "type": "text",
                  "text": "specially designed EQUIPMENT that complies with the design and construction requirements",
                  "amount": null,
                  "unit": null,
                  "reference": null,
                  "binding": null
                },
                "args": [],
                "references": [
                  {
                    "relation": "specified_by",
                    "text": "4-204.13(E)"
                  }
                ],
                "timing": null
              }
            ],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      },
      "effect": "disapply"
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 1080
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "roasts",
  "relation": "holding_temperature",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "GE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "54°C",
          "amount": 54.0,
          "unit": "celsius",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "GE",
        "field": "temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "130°F",
          "amount": 130.0,
          "unit": "fahrenheit",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "permitted",
  "polarity": "positive",
  "requires": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "preparation",
        "binding": null,
        "value": {
          "type": "text",
          "text": "cooked to a temperature and for a time specified",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [
          {
            "relation": "specified_by",
            "text": "3-401.11(B)"
          }
        ],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "preparation",
        "binding": null,
        "value": {
          "type": "text",
          "text": "reheated as specified",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [
          {
            "relation": "specified_by",
            "text": "3-403.11(E)"
          }
        ],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 1080
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "EGGS that have not been treated to destroy all viable Salmonellae",
  "relation": "placement",
  "object": {
    "type": "text",
    "text": "refrigerated EQUIPMENT",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 1080
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "rule",
  "subject": "refrigerated EQUIPMENT",
  "relation": "air_temperature",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "air_temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "7°C",
          "amount": 7.0,
          "unit": "celsius",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "LE",
        "field": "air_temperature",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "45°F",
          "amount": 45.0,
          "unit": "fahrenheit",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "food_type",
    "binding": null,
    "value": {
      "type": "text",
      "text": "EGGS that have not been treated to destroy all viable Salmonellae",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 1080
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "rule",
  "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form",
  "relation": "temperature_control",
  "object": {
    "type": "text",
    "text": "outside of the temperature control requirements",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "permitted",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "equipment",
    "binding": null,
    "value": {
      "type": "text",
      "text": "specially designed EQUIPMENT that complies with the design and construction requirements",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [
      {
        "relation": "specified_by",
        "text": "4-204.13(E)"
      }
    ],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 1080
    }
  ]
}
```

### Explicit unresolved fragments

- **unsupported**, characters [0, 1080): Referenced cooking, reheating and equipment provisions are not present; their detailed requirements or actual satisfaction cannot be established from this excerpt.
  Quote: 3-501.16 Time/Temperature Control for Safety Food, Hot and Cold Holding. (A) Except during preparation, cooking, or cooling, or when time is used as the public health control as specified under §3-501.19, and except as specified under ¶ (B) and in ¶ (C) of this section, TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be maintained: (1) At 57°C (135°F) or above, except roasts cooked to a temperature and for a time specified in ¶ 3-401.11(B) or reheated as specified in ¶ 3-403.11(E) may be held at a temperature of 54°C (130°F) or above; P or (2) At 5°C (41°F) or less. P (B) EGGS that have not been treated to destroy all viable Salmonellae shall be stored in refrigerated EQUIPMENT that maintains an ambient air temperature of 7°C (45°F) or less. P (C) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form may be maintained outside of the temperature control requirements, as specified under ¶ (A) of this section, while contained within specially designed EQUIPMENT that complies with the design and construction requirements as specified under ¶ 4-204.13(E).

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-niosh-00

Split: **development**; source: `niosh`; section `4-4-first`.

[Source snapshot](../documents/sources/niosh.txt), characters [0, 1025).

```text
Engineering controls reduce user exposures by removing the hazard from the process or by placing a barrier between the hazard and the user. Properly designed, used, and maintained engineering controls protect users effectively without placing primary responsibility of implementation on the user. For example, acceptable room ventilation should help remove particles and maintain a healthy work environment. Based on assessing three makerspaces at a university, Secondo et al. [2020] recommended a minimum of six air changes per hour (ACH) within the makerspace and/or using a portable HEPA (high efficiency particulate air) filter to lower ultrafine particle concentrations during printer operation. A study by Viitanen et al. [2021] concluded that for regular or long-time use of desktop 3D printers, the general ventilation specification of three ACH was not a sufficient control measure for ultrafine emissions. Some localities may also have specific codes that require mechanical exhaust in addition to room ventilation.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **4**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Engineering controls",
  "relation": "reduce",
  "object": {
    "type": "text",
    "text": "user exposures",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 1025
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "Engineering controls",
  "relation": "mechanism",
  "object": {
    "type": "text",
    "text": "removing the hazard from the process or by placing a barrier between the hazard and the user",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 1025
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "Secondo et al. [2020]",
  "relation": "exposure_control",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "GE",
        "field": "air_changes",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "six air changes per hour",
          "amount": 6.0,
          "unit": "ach",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "filtration",
        "binding": null,
        "value": {
          "type": "text",
          "text": "using a portable HEPA (high efficiency particulate air) filter",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "study_context",
    "binding": null,
    "value": {
      "type": "text",
      "text": "assessing three makerspaces at a university",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "attribution": "Secondo et al. [2020]",
  "evidence": [
    {
      "start": 0,
      "end": 1025
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "description",
  "subject": "Viitanen et al. [2021]",
  "relation": "sufficiency",
  "object": {
    "type": "text",
    "text": "three ACH",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "negative",
  "scope": {
    "op": "EQ",
    "field": "usage",
    "binding": null,
    "value": {
      "type": "text",
      "text": "regular or long-time use of desktop 3D printers",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "attribution": "Viitanen et al. [2021]",
  "evidence": [
    {
      "start": 0,
      "end": 1025
    }
  ]
}
```

### Explicit unresolved fragments

- **unspecified**, characters [916, 1025): Possibility does not identify an applicable local requirement.
  Quote: Some localities may also have specific codes that require mechanical exhaust in addition to room ventilation.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-niosh-01

Split: **development**; source: `niosh`; section `4-4-enclosures`.

[Source snapshot](../documents/sources/niosh.txt), characters [1027, 2022).

```text
Engineering controls can also include placing 3D printers inside ventilated enclosures, or installing printers under a fume hood or next to a local exhaust to provide source control. Such a strategy is more efficient than general dilution ventilation. NIOSH engineers have evaluated control of particulate emissions (including ultrafine) at the point of generation using local exhaust ventilation (LEV) and HEPA filtration [Dunn et al. 2020b, Stefaniak et al. 2019a]. Using a filtered enclosing hood placed over a 3D printer resulted in a reduction of 97% to 99% of particle emissions [Hall et al. 2019]. Viitanen et al. [2021] retrofitted an enclosure around a 3D printer and were able to reduce particle emissions by 97%. When a LEV system was attached to the enclosure and the exhausted air was vented outdoor through a HEPA filter, the reduction increased to 99% [Viitanen et al. 2021]. Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses |
```

Original review: **Revise**.

### Reconciliation notes

- The enclosure, not the study author, receives the reduction property; attribution stays explicit. The added efficiency comparison is scoped to the described enclosure/local-exhaust strategies.

Current claims: **6**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Engineering controls",
  "relation": "options",
  "object": {
    "type": "text",
    "text": "placing 3D printers inside ventilated enclosures",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "Engineering controls",
  "relation": "options",
  "object": {
    "type": "text",
    "text": "installing printers under a fume hood or next to a local exhaust",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "filtered enclosing hood placed over a 3D printer",
  "relation": "emission_reduction",
  "object": {
    "type": "text",
    "text": "97% to 99%",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "attribution": "Hall et al. 2019",
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "description",
  "subject": "an enclosure",
  "relation": "emission_reduction",
  "object": {
    "type": "text",
    "text": "97%",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "equipment",
    "binding": null,
    "value": {
      "type": "text",
      "text": "around a 3D printer",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "attribution": "Viitanen et al. [2021]",
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "description",
  "subject": "LEV system",
  "relation": "emission_reduction",
  "object": {
    "type": "text",
    "text": "99%",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "requires": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "equipment",
        "binding": null,
        "value": {
          "type": "text",
          "text": "attached to the enclosure",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "exhaust",
        "binding": null,
        "value": {
          "type": "text",
          "text": "exhausted air was vented outdoor through a HEPA filter",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "attribution": "Viitanen et al. 2021",
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Claim 6

```json
{
  "kind": "description",
  "subject": "source control",
  "relation": "property",
  "object": {
    "type": "text",
    "text": "more efficient than general dilution ventilation",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "placing 3D printers inside ventilated enclosures",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "method",
        "binding": null,
        "value": {
          "type": "text",
          "text": "installing printers under a fume hood or next to a local exhaust",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 995
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-niosh-02

Split: **development**; source: `niosh`; section `4-5-intro`.

[Source snapshot](../documents/sources/niosh.txt), characters [2024, 2623).

```text
“Administrative controls” refer to employer-established work practices and policies to reduce or prevent hazardous exposures. Their effectiveness depends on employer commitment and user acceptance. Regular monitoring and reinforcement are necessary to ensure that policies and procedures are followed consistently. If the risk cannot be avoided, policies should limit personnel exposure to 3D printers, printer emissions, and associated activities. For example, keep printers in a separately ventilated room that users only enter when necessary to retrieve completed parts or do printer maintenance.
```

Original review: **Revise**.

### Reconciliation notes

- Preserved Their effectiveness literally and linked its effectiveness attribute to the quoted administrative-controls antecedent. Accepted the source-written limit-personnel-exposure action.

Current claims: **4**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "“Administrative controls”",
  "relation": "refer_to",
  "object": {
    "type": "text",
    "text": "employer-established work practices and policies",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 599
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "Their effectiveness",
  "subject_binding": "administrative_controls",
  "subject_attribute": "effectiveness",
  "relation": "depends_on",
  "object": {
    "type": "text",
    "text": "employer commitment and user acceptance",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "bindings": [
    {
      "role": "administrative_controls",
      "mention": "“Administrative controls”",
      "evidence": {
        "start": 0,
        "end": 25
      },
      "antecedents": [
        {
          "mention": "“Administrative controls” refer to employer-established work practices and policies to reduce or prevent hazardous exposures.",
          "evidence": {
            "start": 0,
            "end": 125
          }
        }
      ]
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 599
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "Regular monitoring and reinforcement",
  "relation": "necessary_for",
  "object": {
    "type": "text",
    "text": "policies and procedures are followed consistently",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 599
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "rule",
  "subject": "policies",
  "relation": "exposure",
  "object": {
    "type": "text",
    "text": "limit personnel exposure to 3D printers, printer emissions, and associated activities",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "risk",
    "binding": null,
    "value": {
      "type": "text",
      "text": "risk cannot be avoided",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 599
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-niosh-03

Split: **development**; source: `niosh`; section `4-5-cleaning`.

[Source snapshot](../documents/sources/niosh.txt), characters [2625, 3101).

```text
Cleaning • Cleaning work areas frequently, including between prints or daily. • Using wet wiping for cleaning purposes. • Using a HEPA-filtered vacuum. Do not dry sweep or use compressed air. • • Properly handling filters during removal, replacement, and disposal, as well as checking and replacing seals as needed. Handling and disposing of all waste materials (including cleaning materials and gloves) in compliance with all applicable federal, state, and local regulations.
```

Original review: **Revise**.

### Reconciliation notes

- Filter handling now preserves the literal action. Compliance remains guide-recommended handling/disposal; this passage alone does not identify a specific binding legal obligation. The compliance relation is retained.

Current claims: **8**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "Cleaning",
  "relation": "frequency",
  "object": {
    "type": "text",
    "text": "frequently, including between prints or daily",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "Cleaning",
  "relation": "method",
  "object": {
    "type": "text",
    "text": "wet wiping",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "Cleaning",
  "relation": "method",
  "object": {
    "type": "text",
    "text": "HEPA-filtered vacuum",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "rule",
  "subject": "filters",
  "relation": "handling",
  "object": {
    "type": "text",
    "text": "Properly handling filters during removal, replacement, and disposal",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "rule",
  "subject": "all waste materials",
  "relation": "compliance",
  "object": {
    "type": "text",
    "text": "all applicable federal, state, and local regulations",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "activity",
    "binding": null,
    "value": {
      "type": "text",
      "text": "Handling and disposing",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 6

```json
{
  "kind": "rule",
  "subject": "Cleaning",
  "relation": "method",
  "object": {
    "type": "text",
    "text": "dry sweep",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "prohibited",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 7

```json
{
  "kind": "rule",
  "subject": "Cleaning",
  "relation": "method",
  "object": {
    "type": "text",
    "text": "compressed air",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "prohibited",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Claim 8

```json
{
  "kind": "rule",
  "subject": "seals",
  "relation": "maintenance",
  "object": {
    "type": "text",
    "text": "checking and replacing seals as needed",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 476
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-niosh-04

Split: **development**; source: `niosh`; section `4-5-hot`.

[Source snapshot](../documents/sources/niosh.txt), characters [3103, 3240).

```text
Hot temperatures • Turning off an FFF printer if the nozzle clogs and allowing time to ventilate and cool down before removing the cover.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted the complete waiting/ventilation/cool-down action with its before-cover-removal timing.

Current claims: **2**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "FFF printer",
  "relation": "action",
  "object": {
    "type": "text",
    "text": "Turning off",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "fault",
    "binding": null,
    "value": {
      "type": "text",
      "text": "nozzle clogs",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 137
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "FFF printer",
  "relation": "sequence",
  "object": {
    "type": "text",
    "text": "allowing time to ventilate and cool down",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "fault",
    "binding": null,
    "value": {
      "type": "text",
      "text": "nozzle clogs",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "timing": {
    "relation": "before",
    "origin": "removing the cover",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 137
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-niosh-05

Split: **development**; source: `niosh`; section `4-6-policy`.

[Source snapshot](../documents/sources/niosh.txt), characters [3242, 3895).

```text
4.6 Personal protective equipment PPE is the least effective means for controlling hazardous exposures. Proper use of PPE requires a comprehensive program and a high level of user involvement and commitment. The correct PPE must be chosen for each hazard. Supporting programs such as training, fit testing, changeout schedules, and medical assessment (for respirator usage) may be needed or required by law. PPE should not be the sole method for controlling hazardous exposures. Because PPE is only effective if properly selected, used, and maintained, PPE should be relied upon only until effective engineering and administrative controls are in place.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted the proper-use prerequisite and until timing. Should not is an explicit recommended NOT expression, not a mandatory prohibition or negation hidden in object text.

Current claims: **5**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "PPE",
  "relation": "effectiveness_rank",
  "object": {
    "type": "text",
    "text": "least effective means for controlling hazardous exposures",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 653
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "Proper use of PPE",
  "relation": "requires",
  "object": {
    "type": "text",
    "text": "a comprehensive program and a high level of user involvement and commitment",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 653
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "rule",
  "subject": "correct PPE",
  "relation": "selection",
  "object": {
    "type": "text",
    "text": "each hazard",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 653
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "rule",
  "subject": "PPE",
  "relation": "reliance",
  "object": {
    "type": "text",
    "text": "relied upon only until effective engineering and administrative controls are in place",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "requires": {
    "op": "EQ",
    "field": "usage",
    "binding": null,
    "value": {
      "type": "text",
      "text": "properly selected, used, and maintained",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "timing": {
    "relation": "until",
    "origin": "effective engineering and administrative controls are in place",
    "limit": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 653
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "rule",
  "subject": "PPE",
  "relation": "reliance",
  "object": {
    "op": "NOT",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "reliance",
        "binding": null,
        "value": {
          "type": "text",
          "text": "sole method for controlling hazardous exposures",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "recommended",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 653
    }
  ]
}
```

### Explicit unresolved fragments

- **unspecified**, characters [256, 407): Preserve possibility; do not infer which programs are actually legally required.
  Quote: Supporting programs such as training, fit testing, changeout schedules, and medical assessment (for respirator usage) may be needed or required by law.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-nasa-00

Split: **heldout**; source: `nasa`; section `overview`.

[Source snapshot](../documents/sources/nasa.txt), characters [0, 443).

```text
Webb has two sides, divided by its sunshield: a hot side facing the Sun and Earth, and a cold side facing out into space, away from the Sun and Earth. The solar panels, communications antenna, navigation system, and electronic systems reside on the hot side facing the Sun and Earth. The mirrors and scientific instruments, which are very sensitive to infrared radiation, are housed on the cold side, where they are protected by the sunshield.
```

Original review: **Revise**.

### Reconciliation notes

- Retained literal hot/cold side mentions with explicit Webb scope. Added both requested facts; the sunshield division is source-grounded context rather than an invented composite object phrase.

Current claims: **11**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Webb",
  "relation": "has",
  "object": {
    "type": "text",
    "text": "two sides",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "hot side",
  "relation": "faces",
  "object": {
    "type": "text",
    "text": "Sun and Earth",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "observatory",
    "binding": null,
    "value": {
      "type": "text",
      "text": "Webb",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "cold side",
  "relation": "faces",
  "object": {
    "type": "text",
    "text": "out into space, away from the Sun and Earth",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "observatory",
    "binding": null,
    "value": {
      "type": "text",
      "text": "Webb",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "description",
  "subject": "solar panels",
  "relation": "reside_on",
  "object": {
    "type": "text",
    "text": "hot side",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "description",
  "subject": "communications antenna",
  "relation": "reside_on",
  "object": {
    "type": "text",
    "text": "hot side",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 6

```json
{
  "kind": "description",
  "subject": "navigation system",
  "relation": "reside_on",
  "object": {
    "type": "text",
    "text": "hot side",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 7

```json
{
  "kind": "description",
  "subject": "electronic systems",
  "relation": "reside_on",
  "object": {
    "type": "text",
    "text": "hot side",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 8

```json
{
  "kind": "description",
  "subject": "mirrors and scientific instruments",
  "relation": "housed_on",
  "object": {
    "type": "text",
    "text": "cold side",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 9

```json
{
  "kind": "description",
  "subject": "mirrors and scientific instruments",
  "relation": "protected_by",
  "object": {
    "type": "text",
    "text": "sunshield",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 10

```json
{
  "kind": "description",
  "subject": "Webb",
  "relation": "has_feature",
  "object": {
    "type": "text",
    "text": "sunshield",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "division",
    "binding": null,
    "value": {
      "type": "text",
      "text": "two sides, divided by its sunshield",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Claim 11

```json
{
  "kind": "description",
  "subject": "mirrors and scientific instruments",
  "relation": "property",
  "object": {
    "type": "text",
    "text": "very sensitive to infrared radiation",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 443
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-nasa-01

Split: **heldout**; source: `nasa`; section `primary-mirror`.

[Source snapshot](../documents/sources/nasa.txt), characters [445, 1005).

```text
Primary Mirror: made up of 18 hexagonal segments that work together as a single, 6.5-meter mirror. The mirror segments are made of beryllium, a very lightweight and strong material. Each mirror segment is mounted on a hexapod with actuators that enable fine adjustments to each segment in six degrees of freedom: x and y position, piston, tip, tilt and clocking. An additional actuator at the center of each primary mirror segment provides radius of curvature control. This system enables controllers to finely time all 18 segments to work as one large mirror.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted mount and actuator specificity. This system now explicitly points to a local subject binding supported by two exact antecedent quotes, not the synthesized mention or invalid role identifier in the submission.

Current claims: **8**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Primary Mirror",
  "relation": "components",
  "object": {
    "type": "text",
    "text": "18 hexagonal segments",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "18 hexagonal segments",
  "relation": "assembly",
  "object": {
    "type": "text",
    "text": "single, 6.5-meter mirror",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "mirror segments",
  "relation": "made_of",
  "object": {
    "type": "text",
    "text": "beryllium",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "description",
  "subject": "Each mirror segment",
  "relation": "mounted_on",
  "object": {
    "type": "text",
    "text": "hexapod with actuators",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "description",
  "subject": "actuators",
  "relation": "enable",
  "object": {
    "type": "text",
    "text": "fine adjustments to each segment in six degrees of freedom",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 6

```json
{
  "kind": "description",
  "subject": "additional actuator at the center of each primary mirror segment",
  "relation": "provides",
  "object": {
    "type": "text",
    "text": "radius of curvature control",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 7

```json
{
  "kind": "description",
  "subject": "six degrees of freedom",
  "relation": "components",
  "object": {
    "type": "text",
    "text": "x and y position, piston, tip, tilt and clocking",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Claim 8

```json
{
  "kind": "description",
  "subject": "This system",
  "subject_binding": "mirror_control_system",
  "relation": "enables",
  "object": {
    "type": "text",
    "text": "controllers to finely time all 18 segments to work as one large mirror",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "bindings": [
    {
      "role": "mirror_control_system",
      "mention": "hexapod with actuators",
      "evidence": {
        "start": 218,
        "end": 240
      },
      "antecedents": [
        {
          "mention": "Each mirror segment is mounted on a hexapod with actuators that enable fine adjustments to each segment in six degrees of freedom: x and y position, piston, tip, tilt and clocking.",
          "evidence": {
            "start": 182,
            "end": 362
          }
        },
        {
          "mention": "An additional actuator at the center of each primary mirror segment provides radius of curvature control.",
          "evidence": {
            "start": 363,
            "end": 468
          }
        }
      ]
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 560
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-nasa-02

Split: **heldout**; source: `nasa`; section `aft-optics`.

[Source snapshot](../documents/sources/nasa.txt), characters [1007, 1275).

```text
Aft-Optics Subsystem: contains the fixed tertiary mirror and the fine steering mirror. The Aft-Optics Subsystem's most prominent feature is a central baffle protruding from the center of the Primary mirror. This baffle prevents stray light from entering Webb's optics.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **5**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Aft-Optics Subsystem",
  "relation": "contains",
  "object": {
    "type": "text",
    "text": "fixed tertiary mirror",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 268
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "Aft-Optics Subsystem",
  "relation": "contains",
  "object": {
    "type": "text",
    "text": "fine steering mirror",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 268
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "Aft-Optics Subsystem",
  "relation": "has_feature",
  "object": {
    "type": "text",
    "text": "central baffle",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 268
    }
  ]
}
```

### Claim 4

```json
{
  "kind": "description",
  "subject": "central baffle",
  "relation": "protrudes_from",
  "object": {
    "type": "text",
    "text": "center of the Primary mirror",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 268
    }
  ]
}
```

### Claim 5

```json
{
  "kind": "description",
  "subject": "baffle",
  "relation": "prevents",
  "object": {
    "type": "text",
    "text": "stray light from entering Webb's optics",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "bindings": [
    {
      "role": "baffle",
      "mention": "central baffle",
      "evidence": {
        "start": 0,
        "end": 268
      },
      "antecedents": []
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 268
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-nasa-03

Split: **heldout**; source: `nasa`; section `secondary-mirror`.

[Source snapshot](../documents/sources/nasa.txt), characters [1277, 1470).

```text
Secondary Mirror: dissects the light from the primary mirror to where it can be controlled by Webb's instruments. The secondary mirror is moveable and can be adjusted to focus on the telescope.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted the complete light-routing and adjustment phrases, preserving the source wording dissects without silently correcting it.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Secondary Mirror",
  "relation": "dissects",
  "object": {
    "type": "text",
    "text": "light from the primary mirror to where it can be controlled by Webb's instruments",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 193
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "secondary mirror",
  "relation": "property",
  "object": {
    "type": "text",
    "text": "moveable",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 193
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "secondary mirror",
  "relation": "adjustment",
  "object": {
    "type": "text",
    "text": "can be adjusted to focus on the telescope",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 193
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-nasa-04

Split: **heldout**; source: `nasa`; section `isim`.

[Source snapshot](../documents/sources/nasa.txt), characters [1472, 1574).

```text
Integrated Science Instrument Module (ISIM): the structure that holds Webb's four science instruments.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Integrated Science Instrument Module (ISIM)",
  "relation": "holds",
  "object": {
    "type": "text",
    "text": "Webb's four science instruments",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 102
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-nasa-05

Split: **heldout**; source: `nasa`; section `sunshield`.

[Source snapshot](../documents/sources/nasa.txt), characters [1576, 1776).

```text
Sunshield: its five Kapton-based layers keep the infrared light (or heat) from the Sun, Earth and Moon, as well as the spacecraft bus electronics, from reaching Webb's mirrors and science instruments.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **2**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "Sunshield",
  "relation": "has",
  "object": {
    "type": "text",
    "text": "five Kapton-based layers",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 200
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "five Kapton-based layers",
  "relation": "shielding",
  "object": {
    "type": "text",
    "text": "infrared light (or heat) from the Sun, Earth and Moon, as well as the spacecraft bus electronics",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "protected_components",
    "binding": null,
    "value": {
      "type": "text",
      "text": "Webb's mirrors and science instruments",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 200
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-faa-00

Split: **heldout**; source: `faa`; section `107-51-intro`.

[Source snapshot](../documents/sources/faa.txt), characters [0, 220).

```text
A remote pilot in command and the person manipulating the flight controls of the small unmanned aircraft system must comply with all of the following operating limitations when operating a small unmanned aircraft system:
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **2**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "remote pilot in command",
  "relation": "compliance",
  "object": {
    "type": "text",
    "text": "all of the following operating limitations",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "activity",
    "binding": null,
    "value": {
      "type": "text",
      "text": "when operating a small unmanned aircraft system",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 220
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "rule",
  "subject": "person manipulating the flight controls of the small unmanned aircraft system",
  "relation": "compliance",
  "object": {
    "type": "text",
    "text": "all of the following operating limitations",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "activity",
    "binding": null,
    "value": {
      "type": "text",
      "text": "when operating a small unmanned aircraft system",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 220
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-faa-01

Split: **heldout**; source: `faa`; section `107-51-a`.

[Source snapshot](../documents/sources/faa.txt), characters [222, 318).

```text
(a) The groundspeed of the small unmanned aircraft may not exceed 87 knots (100 miles per hour).
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "small unmanned aircraft",
  "relation": "groundspeed",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "groundspeed",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "87 knots",
          "amount": 87.0,
          "unit": "knots",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "LE",
        "field": "groundspeed",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "100 miles per hour",
          "amount": 100.0,
          "unit": "mph",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 96
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-faa-02

Split: **heldout**; source: `faa`; section `107-51-b`.

[Source snapshot](../documents/sources/faa.txt), characters [320, 599).

```text
(b) The altitude of the small unmanned aircraft cannot be higher than 400 feet above ground level, unless the small unmanned aircraft: (1) Is flown within a 400-foot radius of a structure; and (2) Does not fly higher than 400 feet above the structure’s immediate uppermost limit.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "small unmanned aircraft",
  "relation": "altitude",
  "object": {
    "op": "ANY",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "LE",
        "field": "altitude_above_ground",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "400 feet",
          "amount": 400.0,
          "unit": "feet",
          "reference": "ground level",
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "ALL",
        "field": null,
        "binding": null,
        "value": null,
        "args": [
          {
            "op": "LE",
            "field": "distance_to_structure",
            "binding": "structure",
            "value": {
              "type": "quantity",
              "text": "400-foot",
              "amount": 400.0,
              "unit": "feet",
              "reference": "a structure",
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          },
          {
            "op": "LE",
            "field": "altitude_above_structure",
            "binding": "structure",
            "value": {
              "type": "quantity",
              "text": "400 feet",
              "amount": 400.0,
              "unit": "feet",
              "reference": "structure’s immediate uppermost limit",
              "binding": null
            },
            "args": [],
            "references": [],
            "timing": null
          }
        ],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "bindings": [
    {
      "role": "structure",
      "mention": "a structure",
      "evidence": {
        "start": 0,
        "end": 279
      },
      "antecedents": []
    }
  ],
  "evidence": [
    {
      "start": 0,
      "end": 279
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

## ex2-document-faa-03

Split: **heldout**; source: `faa`; section `107-51-c-minimum`.

[Source snapshot](../documents/sources/faa.txt), characters [601, 726).

```text
(c) The minimum flight visibility, as observed from the location of the control station must be no less than 3 statute miles.
```

Original review: **Revise**.

### Reconciliation notes

- Registered visibility as an expression field and retained the minimum GE comparison.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "minimum flight visibility",
  "relation": "visibility",
  "object": {
    "op": "GE",
    "field": "visibility",
    "binding": null,
    "value": {
      "type": "quantity",
      "text": "3 statute miles",
      "amount": 3.0,
      "unit": "statute_miles",
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "observation_point",
    "binding": null,
    "value": {
      "type": "text",
      "text": "location of the control station",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 125
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-faa-04

Split: **heldout**; source: `faa`; section `107-51-c-definition`.

[Source snapshot](../documents/sources/faa.txt), characters [728, 971).

```text
For purposes of this section, flight visibility means the average slant distance from the control station at which prominent unlighted objects may be seen and identified by day and prominent lighted objects may be seen and identified by night.
```

Original review: **Revise**.

### Reconciliation notes

- Accepted section scope, control-station context and the paired day/unlighted versus night/lighted clauses.

Current claims: **3**.

### Claim 1

```json
{
  "kind": "description",
  "subject": "flight visibility",
  "relation": "means",
  "object": {
    "type": "text",
    "text": "average slant distance from the control station",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "EQ",
    "field": "usage",
    "binding": null,
    "value": {
      "type": "text",
      "text": "For purposes of this section",
      "amount": null,
      "unit": null,
      "reference": null,
      "binding": null
    },
    "args": [],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 243
    }
  ]
}
```

### Claim 2

```json
{
  "kind": "description",
  "subject": "prominent unlighted objects",
  "relation": "visibility_context",
  "object": {
    "type": "text",
    "text": "may be seen and identified by day",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "usage",
        "binding": null,
        "value": {
          "type": "text",
          "text": "For purposes of this section",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "observation_point",
        "binding": null,
        "value": {
          "type": "text",
          "text": "control station",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 243
    }
  ]
}
```

### Claim 3

```json
{
  "kind": "description",
  "subject": "prominent lighted objects",
  "relation": "visibility_context",
  "object": {
    "type": "text",
    "text": "may be seen and identified by night",
    "amount": null,
    "unit": null,
    "reference": null,
    "binding": null
  },
  "modality": "asserted",
  "polarity": "positive",
  "scope": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "EQ",
        "field": "usage",
        "binding": null,
        "value": {
          "type": "text",
          "text": "For purposes of this section",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "EQ",
        "field": "observation_point",
        "binding": null,
        "value": {
          "type": "text",
          "text": "control station",
          "amount": null,
          "unit": null,
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "evidence": [
    {
      "start": 0,
      "end": 243
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Reconciled — awaiting your confirmation.**

## ex2-document-faa-05

Split: **heldout**; source: `faa`; section `107-51-d`.

[Source snapshot](../documents/sources/faa.txt), characters [973, 1140).

```text
(d) The minimum distance of the small unmanned aircraft from clouds must be no less than: (1) 500 feet below the cloud; and (2) 2,000 feet horizontally from the cloud.
```

Original review: **Accept**.

### Reconciliation notes

- Carried forward the reviewer’s Accept decision without semantic edits.

Current claims: **1**.

### Claim 1

```json
{
  "kind": "rule",
  "subject": "small unmanned aircraft",
  "relation": "cloud_clearance",
  "object": {
    "op": "ALL",
    "field": null,
    "binding": null,
    "value": null,
    "args": [
      {
        "op": "GE",
        "field": "below_cloud",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "500 feet",
          "amount": 500.0,
          "unit": "feet",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      },
      {
        "op": "GE",
        "field": "horizontal_cloud_distance",
        "binding": null,
        "value": {
          "type": "quantity",
          "text": "2,000 feet",
          "amount": 2000.0,
          "unit": "feet",
          "reference": null,
          "binding": null
        },
        "args": [],
        "references": [],
        "timing": null
      }
    ],
    "references": [],
    "timing": null
  },
  "modality": "required",
  "polarity": "positive",
  "evidence": [
    {
      "start": 0,
      "end": 167
    }
  ]
}
```

### Explicit unresolved fragments

None proposed. Check completeness against the full passage.

Review decision: **Accept — carried forward without semantic changes.**

