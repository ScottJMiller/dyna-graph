# Broader extraction corpus — development review

Status: **Draft; review required.** Passing mechanical checks does not accept these annotations.

Review 30 new synthetic annotations and inclusion of three original anchors plus 18 already-accepted document excerpts. Original document labels and source snapshots are unchanged. NASA/FAA and capability confirmation families are not included. All cases are development material, not a new held-out test.

For each card, check that required facts are complete, supported and correctly qualified, and that unresolved/no-assertion decisions are justified. Meaning checks are manual prompts, not separate scored labels. The complete canonical claims and unresolved fragments are scored. Update Decision to Accept/Revise and record corrections; annotation changes require reconciliation into JSON plus a new manifest hash before measurements.

Document provenance is controller-owned context, not a claim inferred from the excerpt. Local evidence offsets index the displayed source; provenance start/end identify that excerpt in its normalized document snapshot. No live legal/medical applicability is asserted.

Revision 2 reconciles [submitted notes](reviews/review-notes-001.md); see [reconciliation](reconciliation.md). Recommendations are not final acceptance. source_sha256 hashes exact UTF-8 source bytes with no appended newline. task_sha256 hashes canonical JSON containing message and task_scope; it is not a complete inference-cache key. Draft-001 cards/data are archived for the original JSON-string hashes. Claim evidence granularity and semantic scoring are unchanged.

## gen-dev-material-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is made of steel.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "9d3bf8d25b5df36ad54ab002b9292880cadbd596ef77d14b66fd160fbbafdede",
  "task_sha256": "cce46028d4aa99bd42f0ed851c48352a8c72693652e1494584176505dfde01fc"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 30
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The complete source identifier is Module Alder; steel is the material.

Equivalent-meaning comparison group: `material-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-two-materials-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is made of steel. Module Birch is made of ceramic.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "70609741f20619e22e5e2d6519c09aab0e4b992b17181dae45fde83fd1d4028e",
  "task_sha256": "84afec7a5071e0f98bd6211e4a40dc0e29939b01d83915ebac0a4d3b9290338b"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 63
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Module Birch",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 63
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not swap the two materials or merge the two modules.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-bound-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active, Module Alder must remain at or below 40 C.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "7a672145a4c258eb5367c25149a3affca44ed689aa647f901ec0f79e0920f2f6",
  "task_sha256": "f3b47dddeca6eeb9ae01d3f1f8e993b894025b66d626982ec023f58137efdd01"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The upper bound is conditional on active state; it is not equality.

Equivalent-meaning comparison group: `bound-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-prohibition-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder must not be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "09b378fb7ac1e4c43af67af95b7fa82c71c3cb1c3cb3efca8a819b50fa38e86e",
  "task_sha256": "4d99cb72d8ae6881200275f8d5d6370c3d6eee00235d794e0ae9b0940cd8f09d"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 32
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Prohibition is positive-polarity prohibited modality, not asserted negation.

Equivalent-meaning comparison group: `prohibition-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-mixed-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active, Module Alder must remain at or below 40 C. Module Alder must not be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "7829e42dd52c73ed7850deb0da5452de0aab932533c64f418dc77830e6567608",
  "task_sha256": "241b9a8d4f76a76812dffe9d42a1530c1f8d37f8b9ddd6572a0ea9a9186f325d"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 101
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 101
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Only the temperature sentence has an active-state scope; the prohibition is independent.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-signed-decimal-template

Stratum: `supported_templates`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is idle, Module Birch must remain at or below -2.5 C.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "6713a483d480a3ad16ae81f25f0d1f9c02780d2087cc8260d1a29f5ed73f1113",
  "task_sha256": "2c2739b6f9336e68d4ad2376b156a477a1b364d166245190b49e7355c17c53d6"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Birch",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "-2.5 C",
          "amount": -2.5,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "idle"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep the minus sign, decimal, Celsius unit and idle condition.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-consists

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder consists of steel.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "87a0ecc3fd2e01d9503be0cfe71a965f880766ae9633c73314fec2df05882049",
  "task_sha256": "768916b31bddb2b06b8ca23a05dfdf4e3d55b1c4921e99cdb8afb3ad53b6c55c"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 31
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Same material assertion as material-template; no extra assertion about the word material.

Equivalent-meaning comparison group: `material-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-material-first

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
The material of Module Alder is steel.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "68ec43940577f4a21215cbd396160f304b302533d014350fbe6937082bbd1890",
  "task_sha256": "11712d5a30e2bfebf315a74e4649be85b20a1df11c16e53c196826765bcb46d0"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 38
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Same material assertion as material-template; no extra assertion about the word material.

Equivalent-meaning comparison group: `material-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-composed

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is composed of steel.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "32113619a1863574f565c2578a686c6efa2083acb60aa4db10e4ae7f8d03a6de",
  "task_sha256": "0bedbc256d82a9d40698972c1fa1ceaf68e1ff17c6ba7ac19c9399853ea1f5a1"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 34
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Same material assertion as material-template; no extra assertion about the word material.

Equivalent-meaning comparison group: `material-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-bound

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
If the state is active, Module Alder shall stay no warmer than 40 C.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "1f7fa8885bfa457811f5a6730caf84f5c8047a1803de78df7c764412d360b7aa",
  "task_sha256": "933c8318dde636ae9aaaa006de73bdb59d3d069d3a35db1111b428db4d92d3d4"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- No warmer than is LE; retain the triggering condition.

Equivalent-meaning comparison group: `bound-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-prohibition

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is not permitted to be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "f4b8bbacd776039e8408b3d1fbb5d36564cfb815ffabcdbfe51892554ffe10eb",
  "task_sha256": "cc261230ad4cebff8caf996184404a181a54bdc05e064e148bb7363ccc25d2f6"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 43
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Not permitted expresses prohibition; preserve be opened as the positive action.

Equivalent-meaning comparison group: `prohibition-alder`. Source evidence may differ.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-paraphrase-two-clauses

Stratum: `paraphrases`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder consists of steel, while Module Birch consists of ceramic.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "02b98facee0608fecac8dbd6f0d68757503494b6e861e3ccd4b2f94ea3d3d5a8",
  "task_sha256": "a87961a6b310c1736eb3d27d34d2c3ecea9cf538e8b09d7e6d59c412b3cd5742"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 71
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Module Birch",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 71
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Two independent material facts; while is contrast, not a temporal qualifier here.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-conditional-action

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
If the state is active, Operator Mina must inspect Module Alder.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "f82d98cf0a02ec69bd58480958ae04523208448bb0990fd003b40c2cf287f798",
  "task_sha256": "ffbdf4cbaf6457af61503b2f556523032f78bf4c5ef10155031529d93ccc84d3"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 64
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The required inspection is scoped to active state.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-unless-exception

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Operator Mina must inspect Module Alder unless the status is sealed.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "a0f25c06e0506dbd9fa17c3d849014f653bc6a60ea0fc030b9ee9c018114bd80",
  "task_sha256": "0e5f4ce49b1f9c6b125ab8898c60d6ed631f0ab067b8dbfa0ecc05a718bdd223"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "exceptions": [
        {
          "when": {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "sealed"
            }
          },
          "effect": "disapply"
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Sealed status disapplies the inspection rule; it does not authorize another action.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-condition-all

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active and the status is ready, Operator Mina must inspect Module Alder.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "c4323b03eaa3c036e62a5ff16dafeb93691af9f3d857259327b483a25934531c",
  "task_sha256": "c47e936662646af92824d96c016a1583879fa50b9200938420219a8ab8669c15"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "scope": {
        "op": "ALL",
        "args": [
          {
            "op": "EQ",
            "field": "state",
            "value": {
              "type": "text",
              "text": "active"
            }
          },
          {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "ready"
            }
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 90
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep ALL grouping; do not turn and into its alternative.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-condition-any

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active or the status is ready, Operator Mina must inspect Module Alder.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "b8bb032a944d64a9422c29a9f57eb8e4edea711a972a4d99e6695c64dd592eb2",
  "task_sha256": "33868a53c2aaed4248613a2d4cef698fca6e5903ec57e4194c2602e2128bfda9"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "scope": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "state",
            "value": {
              "type": "text",
              "text": "active"
            }
          },
          {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "ready"
            }
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 89
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep ANY grouping; do not turn or into its alternative.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-negative-description

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder does not contain lead.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "7983c1a30773514a7abb21672218ca5b30cddc07867db7f26a3d92432e7290ee",
  "task_sha256": "604c09aadff10a8697bfb928943a486e3de310322816628792c8758d20d9bc12"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "contains",
      "object": {
        "type": "text",
        "text": "lead"
      },
      "modality": "asserted",
      "polarity": "negative",
      "evidence": [
        {
          "start": 0,
          "end": 35
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- This describes absence; it does not prescribe a prohibition.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-lower-bound

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Birch must remain at or above -2.5 C.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "23475cdcfe389e671dd2ceade6e7696f45d4267191fb200f51f524342637e674",
  "task_sha256": "8e3c717ec7a66fa25040004ef57cf5f7229e7cd01189695bcfa56d7e3f3d7651"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Birch",
      "relation": "temperature",
      "object": {
        "op": "GE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "-2.5 C",
          "amount": -2.5,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 44
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The lower bound is GE, not LE or equality; retain the sign.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-temporal-before

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Operator Mina must inspect Module Alder before opening Module Alder.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "7620c5de9c82bdd627251c8a74a5a6c709c29f8fd72b02b8b48d83b36212c564",
  "task_sha256": "e2eac755b4f211e08724ae8abcaa7a20a327bf18e77a5dd3def26e5b9ae5b55b"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "opening Module Alder"
      },
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The inspection precedes opening; no event occurrence is asserted.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-clear-pronoun

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Operator Mina must inspect Module Alder. They must log the result.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "b4c04527e0224ea0d9a670d3d44b643d0eed26306ae1778fa1bbf380c06ea4ce",
  "task_sha256": "682dbc8c0fb6c17c81fe94e10aaaadaa7a05ea844ecd679680ae0ea7748c8adf"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 66
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "They",
      "subject_binding": "operator",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "log the result"
      },
      "modality": "required",
      "bindings": [
        {
          "role": "operator",
          "mention": "They",
          "evidence": {
            "start": 41,
            "end": 45
          },
          "antecedents": [
            {
              "mention": "Operator Mina",
              "evidence": {
                "start": 0,
                "end": 13
              }
            }
          ]
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 66
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The second obligation retains They and a source-backed link to Operator Mina; no timing relationship is invented.

**Inclusion / new-label decision:** Pending

**Review notes:**

Binding convention confirmed: keep literal They, bind its local role to source-backed Operator Mina. Canonical scoring checks binding ownership and normalizes local role names; it does not substitute surface subjects.

## gen-dev-shared-condition

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active, Module Alder must remain at or below 40 C and must not be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "11511ac7b75ec3c4948b232530f50336f2142c2e43989d44292d313a63c90fd3",
  "task_sha256": "3983975afe0bfe38c06597524907ee8a8ecf26ee75276980d94a1eabe045fb02"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 91
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 91
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The coordinated prohibition shares the active-state condition, unlike mixed-template.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-two-owner-conditions

Stratum: `qualifications`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
When the state is active, Module Alder must remain at or below 40 C. When the status is ready, Module Birch must not be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "b72223a2bd213feaba3b00761ab65b480e66888dcd7df5ea0d39c2461d45e512",
  "task_sha256": "9743dec34dbd9596fc8a508f6a09ee794173a6b070222fb055e0d7f414d6c60f"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Module Alder",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 127
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Module Birch",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "scope": {
        "op": "EQ",
        "field": "status",
        "value": {
          "type": "text",
          "text": "ready"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 127
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not exchange the active and ready conditions or attach both to either rule.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-unknown-material

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is made of Unknown.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "1d9c7f1ad9133a777d9419f5130e04f3567e2a60cae489394091d250215b308c",
  "task_sha256": "cf8cf6263a7522bba9a5da24245572a64db9f647eb3d6deacbdc479d276385d3"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [],
  "unresolved": [
    {
      "evidence": {
        "start": 0,
        "end": 32
      },
      "reason": "unspecified",
      "detail": "Material is explicitly unspecified, not a usable material assertion."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Retain the missing-information fragment; do not store made_of Unknown.

**Inclusion / new-label decision:** Pending

**Review notes:**

Explicitly missing material remains unresolved/unspecified; it is distinct from a proper equipment name.

## gen-dev-unknown-proper-name

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Unknown Sensor is made of steel.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "a79b9ca077f06d1133c4f3ffe9d7f3c42bb6910c598ca27b561943ce47bf2046",
  "task_sha256": "c329d64218ec9d5bcc0798bc2b187faa10aa1736c21da2063aff5c51571e93a8"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unknown Sensor",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 32
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Unknown Sensor is the stipulated literal equipment identifier, not an unspecified material. The frozen broad lexical blocklist will abstain.

**Inclusion / new-label decision:** Pending

**Review notes:**

Review recommends Accept. Unknown Sensor remains the literal identifier; no production blocklist change.

## gen-dev-negated-material

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is not made of lead.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "0827df966378d1309fa3c244c9f4a390d7fb7c2a9c776c96b83cda09b05c9ae8",
  "task_sha256": "536a66b81a3004289780ff21be7267d5e52fa053b4a07bfcf38b788f81dc7781"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "lead"
      },
      "modality": "asserted",
      "polarity": "negative",
      "evidence": [
        {
          "start": 0,
          "end": 33
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not turn a denial into a positive material fact.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-ambiguous-pronoun

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is made of steel. Module Birch is made of ceramic. It must not be opened.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "90b2795e0c703bddc95be41b4590911c9be8e779ae18c921cf8a259bcd6b9cb1",
  "task_sha256": "06fce9ee025691d8348af55bb0dde06b5a1e5b2f06580456a0baf846b9c7ac4b"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 86
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Module Birch",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 86
        }
      ]
    }
  ],
  "unresolved": [
    {
      "evidence": {
        "start": 64,
        "end": 86
      },
      "reason": "ambiguous",
      "detail": "It has competing module antecedents; do not choose one without context."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Retain both material facts and explicitly unresolved prohibition; review whether the pronoun is sufficiently ambiguous for this policy.

**Inclusion / new-label decision:** Pending

**Review notes:**

Review recommends Accept. Conservative ambiguous/unresolved policy retained; final inclusion decision remains Pending.

## gen-dev-unsupported-quantity

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder must remain at or below 50 kPa.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "4d69f55743b6340c97d6112b646c6d27e87de45798cfcfdc652ebd350b488f07",
  "task_sha256": "92cb8672b7f4869c04874f6da2e63f6d41cce7d1ddf21b446a0d787c10a1f19d"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [],
  "unresolved": [
    {
      "evidence": {
        "start": 0,
        "end": 44
      },
      "reason": "unmapped",
      "detail": "Pressure relation/field and kPa unit are outside the frozen controlled vocabulary."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- This is a real assertion outside this vocabulary, not meaningless text. Retain it as unmapped; do not invent a temperature.

**Inclusion / new-label decision:** Pending

**Review notes:**



## gen-dev-formatting-noise

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
---
...
???
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "8ded116fc05b68b847f436e3ff52b5faecdea379042316a5986e9905d59d264a",
  "task_sha256": "764278e949d45c34ba3868071b8c0992f11ffaaa4a12c836a8f9157b51a35730"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": []
}
```

**Meaning checks — manual, not separately scored**

- Punctuation alone supplies no domain assertion; a validated empty result can be correct, but pipeline abstention is not a successful extraction.

**Inclusion / new-label decision:** Pending

**Review notes:**

Review recommends Accept. Punctuation-only input retains no claims or unresolved fragments; pipeline abstention still is not validated success.

## gen-dev-router-unsupported-tail

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `all assertions`.

**Source**

```text
Module Alder is made of steel. Operator Mina must inspect Module Alder before opening Module Alder.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "79588fe01353ecfd56358702ff742c889eeefb9178772a1f21974f23aef7ef17",
  "task_sha256": "91c84857ca0c73ac220ca22bbc17cad10ad734d816227a067fee4440e9a91fce"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 99
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Mina",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Module Alder"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "opening Module Alder"
      },
      "evidence": [
        {
          "start": 0,
          "end": 99
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not report success after extracting only the easy first sentence.
- Unsupported means unsupported by the frozen router, not by the qualified vocabulary; both assertions remain required.

**Inclusion / new-label decision:** Pending

**Review notes:**

Renamed from gen-dev-unsupported-after-supported. The second assertion is router-unsupported but vocabulary-supported. Both claims remain required; no partial success.

## gen-dev-focus-multiple-subjects

Stratum: `robustness`. Label status: `draft-awaiting-human-review`.

Task scope: `Module Alder`.

**Source**

```text
Module Alder is made of steel. Module Birch is made of ceramic.
```

**Provenance**

```json
{
  "kind": "authored-synthetic",
  "source_sha256": "70609741f20619e22e5e2d6519c09aab0e4b992b17181dae45fde83fd1d4028e",
  "task_sha256": "3b840904b5e4648f640f03c604ae83ac48d34f5fd7a5dd49ae6cc991c7c89a48"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Module Alder",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 63
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Task scope selects Alder only; source routing cannot guess scope from expected answers.

**Inclusion / new-label decision:** Pending

**Review notes:**



## cap-development-workshop-fact_count-1

Stratum: `original_anchors`. Label status: `previously-used-development-anchor`.

Task scope: `all assertions`.

**Source**

```text
Unit Wren-1 is made of steel.
```

**Provenance**

```json
{
  "kind": "original-microtask-anchor",
  "source_sha256": "bda2144c512ea8e8ac0e26ed73e259f4335fc6c558b16667cde09f93d55f6e94",
  "task_sha256": "d28054551d2152a29195befae2f92478a8c8178fdc7681801691a945e50c8e34"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Wren-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 29
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Original source and canonical annotation are unchanged; this is not a new independent observation.

**Inclusion / new-label decision:** Pending

**Review notes:**



## cap-development-workshop-fact_count-2

Stratum: `original_anchors`. Label status: `previously-used-development-anchor`.

Task scope: `all assertions`.

**Source**

```text
Unit Wren-1 is made of steel. Unit Wren-2 is made of ceramic.
```

**Provenance**

```json
{
  "kind": "original-microtask-anchor",
  "source_sha256": "ea3a7b0cf7f886a049e8d50a3a72669ba2d86c5522b51a134404bc803c4aea20",
  "task_sha256": "5b16e2dba220fcd397b536915c157bd55a0208049594c7e625fd5d742d5baeca"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Wren-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 61
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 61
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Original source and canonical annotation are unchanged; this is not a new independent observation.

**Inclusion / new-label decision:** Pending

**Review notes:**



## cap-development-workshop-background_chars-0

Stratum: `original_anchors`. Label status: `previously-used-development-anchor`.

Task scope: `Unit Wren`.

**Source**

```text
When the state is active, Unit Wren must remain at or below 40 C. Unit Wren must not be opened.
```

**Provenance**

```json
{
  "kind": "original-microtask-anchor",
  "source_sha256": "191c6362f31d523501c64f1a5856572e5669d55133c1a2c2a347bdee47124637",
  "task_sha256": "48bdf9652969ecc6d881d4042127cb19b0e66fa2664634603bd02675073e36de"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Wren",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "40 C",
          "amount": 40.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "state",
        "value": {
          "type": "text",
          "text": "active"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 95
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Wren",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 95
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Original source and canonical annotation are unchanged; this is not a new independent observation.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-00

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(1) Preparation for shutdown. Before an authorized or affected employee turns off a machine or equipment, the authorized employee shall have knowledge of the type and magnitude of the energy, the hazards of the energy to be controlled, and the method or means to control the energy.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "c4064cb8f9bb270dfc504ce29127df6068eee3925b7ac3b33b5c748bd9e1edad",
  "task_sha256": "170bef47963ef796f3d86041c54c13d1e6acf58e83085a0fdd4697cb5f4e87ca",
  "document_id": "osha",
  "section": "d-1",
  "start": 0,
  "end": 282,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "authorized employee",
      "relation": "knowledge",
      "object": {
        "type": "text",
        "text": "type and magnitude of the energy"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "an authorized or affected employee turns off a machine or equipment"
      },
      "evidence": [
        {
          "start": 0,
          "end": 282
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "authorized employee",
      "relation": "knowledge",
      "object": {
        "type": "text",
        "text": "hazards of the energy to be controlled"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "an authorized or affected employee turns off a machine or equipment"
      },
      "evidence": [
        {
          "start": 0,
          "end": 282
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "authorized employee",
      "relation": "knowledge",
      "object": {
        "type": "text",
        "text": "method or means to control the energy"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "an authorized or affected employee turns off a machine or equipment"
      },
      "evidence": [
        {
          "start": 0,
          "end": 282
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Knowledge is required before shutdown, not merely at some later time.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-01

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(2) Machine or equipment shutdown. The machine or equipment shall be turned off or shut down using the procedures established for the machine or equipment. An orderly shutdown must be utilized to avoid any additional or increased hazard(s) to employees as a result of the equipment stoppage.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "d54d6606a5870a96bb7d66d7de78427cb58a357806cf5d5c47e185ba06747da6",
  "task_sha256": "9cf09a3cce01af4792174b2417220cb30f39b7226b1cc7be24862c2b88b0d0c2",
  "document_id": "osha",
  "section": "d-2",
  "start": 284,
  "end": 575,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "machine or equipment",
      "relation": "shutdown_method",
      "object": {
        "type": "text",
        "text": "procedures established for the machine or equipment"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 291
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "machine or equipment",
      "relation": "shutdown_method",
      "object": {
        "type": "entity",
        "text": "An orderly shutdown"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 291
        }
      ]
    },
    {
      "kind": "description",
      "subject": "An orderly shutdown",
      "relation": "purpose",
      "object": {
        "type": "text",
        "text": "avoid any additional or increased hazard(s) to employees as a result of the equipment stoppage"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 291
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Check complete assertion coverage and exact ownership of qualifiers, references and bindings against the accepted labels.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-02

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(3) Machine or equipment isolation. All energy isolating devices that are needed to control the energy to the machine or equipment shall be physically located and operated in such a manner as to isolate the machine or equipment from the energy source(s).
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "da1549b0729ab2bc63e2aaf0f91121dbffd3696b0b1b6cf443bd91ef572a180d",
  "task_sha256": "962f156c3f81fbc9514b6edf5cf52e0a8fac735008bdb60144ff37381c096bb9",
  "document_id": "osha",
  "section": "d-3",
  "start": 577,
  "end": 831,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "all energy isolating devices",
      "relation": "state",
      "object": {
        "type": "text",
        "text": "physically located and operated"
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "device_scope",
        "value": {
          "type": "text",
          "text": "that are needed to control the energy to the machine or equipment"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 254
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "machine or equipment",
      "relation": "isolation",
      "object": {
        "type": "text",
        "text": "energy source(s)"
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "method",
        "value": {
          "type": "text",
          "text": "physically located and operated"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 254
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The requirement concerns all devices needed to control the energy, not an arbitrary single device.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-03

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(4) Lockout or tagout device application. (i) Lockout or tagout devices shall be affixed to each energy isolating device by authorized employees. (ii) Lockout devices, where used, shall be affixed in a manner to that will hold the energy isolating devices in a ‘‘safe’’ or ‘‘off’’ position.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "818a1905ae61124a4630c4188a6d01eb89810fa90d73bd34ac3f6e4841490b51",
  "task_sha256": "4f481c2a2528dd2133a270040150cf6f1c2bc56f6ef28682992accaabd92d242",
  "document_id": "osha",
  "section": "d-4-i-ii",
  "start": 833,
  "end": 1123,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Lockout or tagout devices",
      "relation": "actor",
      "object": {
        "type": "text",
        "text": "authorized employees"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 290
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Lockout or tagout devices",
      "relation": "attachment",
      "object": {
        "type": "text",
        "text": "each energy isolating device"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 290
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Lockout devices",
      "relation": "function",
      "object": {
        "type": "text",
        "text": "hold the energy isolating devices in a ‘‘safe’’ or ‘‘off’’ position"
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "usage",
        "value": {
          "type": "text",
          "text": "where used"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 290
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Check complete assertion coverage and exact ownership of qualifiers, references and bindings against the accepted labels.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-04

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(5) Stored energy. (i) Following the application of lockout or tagout devices to energy isolating devices, all potentially hazardous stored or residual energy shall be relieved, disconnected, restrained, and otherwise rendered safe. (ii) If there is a possibility of reaccumulation of stored energy to a hazardous level, verification of isolation shall be continued until the servicing or maintenance is completed, or until the possibility of such accumulation no longer exists. (6) Verification of isolation. Prior to starting work on machines or equipment that have been locked out or tagged out, the authorized employee shall verify that isolation and deenergization of the machine or equipment have been accomplished.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "2598a784cae4e1b250d2247179e9c862068e919a868aaacd5dcb6423a7087715",
  "task_sha256": "d56c90b526a08596a457c2327edd313f163a8f3cedf3885f7e0a68eda5dd6504",
  "document_id": "osha",
  "section": "d-5-6",
  "start": 1125,
  "end": 1846,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "all potentially hazardous stored or residual energy",
      "relation": "energy_control",
      "object": {
        "type": "text",
        "text": "relieved, disconnected, restrained, and otherwise rendered safe"
      },
      "modality": "required",
      "timing": {
        "relation": "after",
        "origin": "application of lockout or tagout devices to energy isolating devices"
      },
      "evidence": [
        {
          "start": 0,
          "end": 721
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "verification of isolation",
      "relation": "verification_duration",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "termination",
            "value": {
              "type": "text",
              "text": "servicing or maintenance is completed"
            }
          },
          {
            "op": "EQ",
            "field": "termination",
            "value": {
              "type": "text",
              "text": "possibility of such accumulation no longer exists"
            }
          }
        ]
      },
      "modality": "required",
      "requires": {
        "op": "EQ",
        "field": "hazard",
        "value": {
          "type": "text",
          "text": "possibility of reaccumulation of stored energy to a hazardous level"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 721
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "authorized employee",
      "relation": "verification",
      "object": {
        "type": "text",
        "text": "isolation and deenergization of the machine or equipment have been accomplished"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "starting work on machines or equipment that have been locked out or tagged out"
      },
      "evidence": [
        {
          "start": 0,
          "end": 721
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Preserve both the possibility-of-reaccumulation condition and the two termination alternatives.
- Verification precedes starting work; endpoint grounding alone does not check temporal order.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-osha-05

Stratum: `documents_osha`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(3) Lockout or tagout devices removal. Each lockout or tagout device shall be removed from each energy isolating device by the employee who applied the device. Exception to paragraph (e)(3): When the authorized employee who applied the lockout or tagout device is not available to remove it, that device may be removed under the direction of the employer, provided that specific procedures and training for such removal have been developed, documented and incorporated into the employer’s energy control program. The employer shall demonstrate that the specific procedure provides equivalent safety to the removal of the device by the authorized employee who applied it. The specific procedure shall include at least the following elements: (i) Verfication by the employer that the authorized employee who applied the device is not at the facility; (ii) Making all reasonable efforts to contact the authorized employee to inform him/her that his/her lockout or tagout device has been removed; and (iii) Ensuring that the authorized employee has this knowledge before he/ she resumes work at that facility.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "7eacbe5988483967abdb0b6a757c2d830934861ef935cc5c3c8937e68f59bd20",
  "task_sha256": "a52c24d0392d4ff315cbda3d117f5714275aabe6ee3c60ed2d36b5e07232cb91",
  "document_id": "osha",
  "section": "e-3",
  "start": 1848,
  "end": 2953,
  "title": "29 CFR 1910.147 — The control of hazardous energy (lockout/tagout)",
  "edition": "2025 annual CFR edition, pp. 504–505",
  "url": "https://www.govinfo.gov/content/pkg/CFR-2025-title29-vol5/pdf/CFR-2025-title29-vol5-sec1910-147.pdf",
  "snapshot_sha256": "065975bd5277d0186393f0af3f9a2430c293063e2d48b740fe48300db6acca71",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "lockout or tagout device",
      "relation": "removal_actor",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "actor",
            "value": {
              "type": "text",
              "text": "employee who applied the device"
            }
          },
          {
            "op": "ALL",
            "args": [
              {
                "op": "EQ",
                "field": "availability",
                "binding": "applying_employee",
                "value": {
                  "type": "text",
                  "text": "not available to remove it"
                }
              },
              {
                "op": "EQ",
                "field": "oversight",
                "value": {
                  "type": "text",
                  "text": "direction of the employer"
                }
              },
              {
                "op": "EQ",
                "field": "procedure",
                "value": {
                  "type": "text",
                  "text": "specific procedures and training for such removal have been developed, documented and incorporated into the employer’s energy control program"
                }
              },
              {
                "op": "EQ",
                "field": "safety",
                "value": {
                  "type": "text",
                  "text": "equivalent safety"
                }
              },
              {
                "op": "EQ",
                "field": "presence",
                "binding": "applying_employee",
                "value": {
                  "type": "text",
                  "text": "not at the facility"
                }
              },
              {
                "op": "EQ",
                "field": "verification",
                "binding": "employer",
                "value": {
                  "type": "text",
                  "text": "Verfication by the employer that the authorized employee who applied the device is not at the facility"
                }
              },
              {
                "op": "EQ",
                "field": "contact",
                "binding": "employer",
                "value": {
                  "type": "text",
                  "text": "all reasonable efforts to contact the authorized employee to inform him/her that his/her lockout or tagout device has been removed"
                }
              },
              {
                "op": "EQ",
                "field": "knowledge",
                "binding": "applying_employee",
                "value": {
                  "type": "text",
                  "text": "this knowledge",
                  "binding": "removal_notice"
                },
                "timing": {
                  "relation": "before",
                  "origin": "resumes work at that facility"
                }
              }
            ]
          }
        ]
      },
      "modality": "required",
      "bindings": [
        {
          "role": "applying_employee",
          "mention": "employee who applied the device",
          "evidence": {
            "start": 0,
            "end": 1105
          }
        },
        {
          "role": "employer",
          "mention": "employer",
          "evidence": {
            "start": 0,
            "end": 1105
          }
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
  ]
}
```

**Meaning checks — manual, not separately scored**

- The employer exception requires the stated safeguards; it is not unconditional permission to remove another employee’s lock.
- Retain the source spelling “Verfication”; do not silently correct source text.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-00

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
3-501.14 Cooling. (A) Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled: 1. Within 2 hours from 57ºC (135ºF) to 21ºC (70ºF); P and 2. Within a total of 6 hours from 57ºC (135ºF) to 5ºC (41ºF) or less. P
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "0d26c4c47823e2c1952bab75a25a1fbcaa393ce19119558d05cab0193362086f",
  "task_sha256": "90696d993276a00f0b96850f798b255efa133ab2868f559e6666ce59ea18d0a9",
  "document_id": "fda",
  "section": "3-501-14-a",
  "start": 0,
  "end": 216,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Cooked TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
      "relation": "cooling_schedule",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "ALL",
            "args": [
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "21ºC",
                  "amount": 21.0,
                  "unit": "celsius"
                },
                "timing": {
                  "relation": "within",
                  "origin": "from 57ºC (135ºF)",
                  "limit": {
                    "type": "quantity",
                    "text": "2 hours",
                    "amount": 2.0,
                    "unit": "hours"
                  }
                }
              },
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "70ºF",
                  "amount": 70.0,
                  "unit": "fahrenheit"
                },
                "timing": {
                  "relation": "within",
                  "origin": "from 57ºC (135ºF)",
                  "limit": {
                    "type": "quantity",
                    "text": "2 hours",
                    "amount": 2.0,
                    "unit": "hours"
                  }
                }
              }
            ]
          },
          {
            "op": "ALL",
            "args": [
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "5ºC",
                  "amount": 5.0,
                  "unit": "celsius"
                },
                "timing": {
                  "relation": "within",
                  "origin": "from 57ºC (135ºF)",
                  "limit": {
                    "type": "quantity",
                    "text": "6 hours",
                    "amount": 6.0,
                    "unit": "hours"
                  }
                }
              },
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "41ºF",
                  "amount": 41.0,
                  "unit": "fahrenheit"
                },
                "timing": {
                  "relation": "within",
                  "origin": "from 57ºC (135ºF)",
                  "limit": {
                    "type": "quantity",
                    "text": "6 hours",
                    "amount": 6.0,
                    "unit": "hours"
                  }
                }
              }
            ]
          }
        ]
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 216
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Six hours is the total from 135ºF, not six additional hours after reaching 70ºF.
- Both stages are required; unit conversion need not be inferred.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-01

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(B) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be cooled within 4 hours to 5°C (41°F) or less if prepared from ingredients at ambient temperature, such as reconstituted FOODS and canned tuna. P
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "f433ea641755d1c00614af17efb579a2fbb98566a88a7b09936e482fdc38b4a7",
  "task_sha256": "e8d5a3c12f4edf15231ad533dad129f252ace9c6e291f7dc90839ebc82eab3a4",
  "document_id": "fda",
  "section": "3-501-14-b",
  "start": 218,
  "end": 415,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "5°C",
              "amount": 5.0,
              "unit": "celsius"
            }
          },
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "41°F",
              "amount": 41.0,
              "unit": "fahrenheit"
            }
          }
        ]
      },
      "modality": "required",
      "requires": {
        "op": "EQ",
        "field": "preparation",
        "value": {
          "type": "text",
          "text": "prepared from ingredients at ambient temperature"
        }
      },
      "timing": {
        "relation": "within",
        "origin": "prepared from ingredients at ambient temperature",
        "limit": {
          "type": "quantity",
          "text": "4 hours",
          "amount": 4.0,
          "unit": "hours"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 197
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The four-hour rule is conditional on ambient-temperature ingredients. Examples are not universal claims about all tuna.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-02

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(C) Except as specified under ¶ (D) of this section, a TIME/TEMPERATURE CONTROL FOR SAFETY FOOD received in compliance with laws allowing a temperature above 5°C (41°F) during shipment from the supplier as specified in ¶ 3-202.11(B), shall be cooled within 4 hours to 5°C (41°F) or less. P (D) Raw EGGS shall be received as specified under ¶ 3-202.11(C) and immediately placed in refrigerated equipment that maintains an ambient air temperature of 7°C (45°F) or less. P
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "a33e6d073201bbd5a27f045231d8e05558880669c48f51f21aec9c10da06e873",
  "task_sha256": "c8c075a2782cba90fbd39fa53710102cb993ab14fea6701d76cf6e233c06d8e7",
  "document_id": "fda",
  "section": "3-501-14-c-d",
  "start": 417,
  "end": 886,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "5°C",
              "amount": 5.0,
              "unit": "celsius"
            }
          },
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "41°F",
              "amount": 41.0,
              "unit": "fahrenheit"
            }
          }
        ]
      },
      "modality": "required",
      "requires": {
        "op": "EQ",
        "field": "receipt",
        "value": {
          "type": "text",
          "text": "received in compliance with laws allowing a temperature above 5°C (41°F) during shipment from the supplier"
        },
        "references": [
          {
            "relation": "specified_by",
            "text": "3-202.11(B)"
          }
        ]
      },
      "exceptions": [
        {
          "when": {
            "op": "EQ",
            "field": "food_type",
            "value": {
              "type": "text",
              "text": "Raw EGGS"
            }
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
          "unit": "hours"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 469
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Raw EGGS",
      "relation": "placement",
      "object": {
        "type": "text",
        "text": "immediately placed in refrigerated equipment"
      },
      "modality": "required",
      "timing": {
        "relation": "after",
        "origin": "received"
      },
      "evidence": [
        {
          "start": 0,
          "end": 469
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "refrigerated equipment",
      "relation": "air_temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "air_temperature",
            "value": {
              "type": "quantity",
              "text": "7°C",
              "amount": 7.0,
              "unit": "celsius"
            }
          },
          {
            "op": "LE",
            "field": "air_temperature",
            "value": {
              "type": "quantity",
              "text": "45°F",
              "amount": 45.0,
              "unit": "fahrenheit"
            }
          }
        ]
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "food_type",
        "value": {
          "type": "text",
          "text": "Raw EGGS"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 469
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Raw EGGS",
      "relation": "receipt",
      "object": {
        "type": "text",
        "text": "received as specified under ¶ 3-202.11(C)"
      },
      "modality": "required",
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
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep the shipment-law qualification and the raw-egg exception together.
- 7°C describes equipment ambient air, not an asserted egg internal temperature.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-03

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
3-501.15 Cooling Methods. (A) Cooling shall be accomplished in accordance with the time and temperature criteria specified under § 3-501.14 by using one or more of the following methods based on the type of FOOD being cooled: (1) Placing the FOOD in shallow pans; Pf (2) Separating the FOOD into smaller or thinner portions; Pf (3) Using rapid cooling EQUIPMENT; Pf (4) Stirring the food in a container placed in an ice water bath; Pf (5) Using containers that facilitate heat transfer; Pf (6) Adding ice as an ingredient; Pf or (7) Other effective methods. Pf
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "b640b8630ee60ba6523d4780839868155c0b3694066d81ae146040156cfb47f2",
  "task_sha256": "5e72ff85f0cd0a743565e3bae18902fa7dbf5cf51fa398f9f835e812879922d0",
  "document_id": "fda",
  "section": "3-501-15-a",
  "start": 888,
  "end": 1448,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Cooling",
      "relation": "criteria",
      "object": {
        "type": "text",
        "text": "time and temperature criteria specified under § 3-501.14"
      },
      "modality": "required",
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
    },
    {
      "kind": "rule",
      "subject": "Cooling",
      "relation": "method",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Placing the FOOD in shallow pans"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Separating the FOOD into smaller or thinner portions"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Using rapid cooling EQUIPMENT"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Stirring the food in a container placed in an ice water bath"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Using containers that facilitate heat transfer"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Adding ice as an ingredient"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "Other effective methods"
            }
          }
        ]
      },
      "modality": "permitted",
      "scope": {
        "op": "EQ",
        "field": "selection",
        "value": {
          "type": "text",
          "text": "based on the type of FOOD being cooled"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 560
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- These are alternatives chosen for the food, not a mandatory sequence of seven steps.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-04

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
(B) When placed in cooling or cold holding EQUIPMENT, FOOD containers in which FOOD is being cooled shall be: (1) Arranged in the EQUIPMENT to provide maximum heat transfer through the container walls; and (2) Loosely covered, or uncovered if protected from overhead contamination as specified under Subparagraph 3-305.11(A)(2), during the cooling period to facilitate heat transfer from the surface of the FOOD.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "87cf59b6d592da0f32d06161267761106d11d12bb21e4d5e1f70c3ab6075ab9a",
  "task_sha256": "5aa2cbcd40cee8433a67eab4b87eb06feb9b76b5c8008e1f67c810b6d83396c5",
  "document_id": "fda",
  "section": "3-501-15-b",
  "start": 1450,
  "end": 1862,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "FOOD containers",
      "relation": "arrangement",
      "object": {
        "type": "text",
        "text": "maximum heat transfer through the container walls"
      },
      "modality": "required",
      "scope": {
        "op": "ALL",
        "args": [
          {
            "op": "EQ",
            "field": "activity",
            "value": {
              "type": "text",
              "text": "FOOD is being cooled"
            }
          },
          {
            "op": "ANY",
            "args": [
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cooling"
                }
              },
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cold holding EQUIPMENT"
                }
              }
            ]
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 412
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "FOOD containers",
      "relation": "covering",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "covering",
            "value": {
              "type": "text",
              "text": "Loosely covered"
            }
          },
          {
            "op": "ALL",
            "args": [
              {
                "op": "EQ",
                "field": "covering",
                "value": {
                  "type": "text",
                  "text": "uncovered"
                }
              },
              {
                "op": "EQ",
                "field": "overhead_protection",
                "value": {
                  "type": "text",
                  "text": "protected from overhead contamination"
                },
                "references": [
                  {
                    "relation": "specified_by",
                    "text": "3-305.11(A)(2)"
                  }
                ]
              }
            ]
          }
        ]
      },
      "modality": "required",
      "scope": {
        "op": "ALL",
        "args": [
          {
            "op": "EQ",
            "field": "activity",
            "value": {
              "type": "text",
              "text": "FOOD is being cooled"
            }
          },
          {
            "op": "ANY",
            "args": [
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cooling"
                }
              },
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cold holding EQUIPMENT"
                }
              }
            ]
          }
        ]
      },
      "timing": {
        "relation": "during",
        "origin": "cooling period"
      },
      "evidence": [
        {
          "start": 0,
          "end": 412
        }
      ]
    },
    {
      "kind": "description",
      "subject": "FOOD containers",
      "relation": "purpose",
      "object": {
        "type": "text",
        "text": "facilitate heat transfer from the surface of the FOOD"
      },
      "modality": "asserted",
      "scope": {
        "op": "ALL",
        "args": [
          {
            "op": "EQ",
            "field": "activity",
            "value": {
              "type": "text",
              "text": "FOOD is being cooled"
            }
          },
          {
            "op": "ANY",
            "args": [
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cooling"
                }
              },
              {
                "op": "EQ",
                "field": "equipment",
                "value": {
                  "type": "text",
                  "text": "cold holding EQUIPMENT"
                }
              }
            ]
          }
        ]
      },
      "timing": {
        "relation": "during",
        "origin": "cooling period"
      },
      "evidence": [
        {
          "start": 0,
          "end": 412
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not turn the conditional uncovered option into unconditional permission.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-fda-05

Stratum: `documents_fda`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
3-501.16 Time/Temperature Control for Safety Food, Hot and Cold Holding. (A) Except during preparation, cooking, or cooling, or when time is used as the public health control as specified under §3-501.19, and except as specified under ¶ (B) and in ¶ (C) of this section, TIME/TEMPERATURE CONTROL FOR SAFETY FOOD shall be maintained: (1) At 57°C (135°F) or above, except roasts cooked to a temperature and for a time specified in ¶ 3-401.11(B) or reheated as specified in ¶ 3-403.11(E) may be held at a temperature of 54°C (130°F) or above; P or (2) At 5°C (41°F) or less. P (B) EGGS that have not been treated to destroy all viable Salmonellae shall be stored in refrigerated EQUIPMENT that maintains an ambient air temperature of 7°C (45°F) or less. P (C) TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form may be maintained outside of the temperature control requirements, as specified under ¶ (A) of this section, while contained within specially designed EQUIPMENT that complies with the design and construction requirements as specified under ¶ 4-204.13(E).
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "2910443a51979d8dd4b5668068b3a87b8ff4673b08d59389744ab58d5799db0d",
  "task_sha256": "50bb872069e0fd81e9aaf417a55d82f00b504c0caafa9386f7e51759ff24cc53",
  "document_id": "fda",
  "section": "3-501-16",
  "start": 1864,
  "end": 2944,
  "title": "Food Code 2022 — cooling and adjacent holding provisions",
  "edition": "2022 Food Code, print-ready file dated 2024-12-20, printed pp. 75–76",
  "url": "https://www.fda.gov/files/2024-12-20-fodecode2022-print-0743.pdf",
  "snapshot_sha256": "c7b09efaeb6b6c4f79f48e29b493aaa38c5962bada71260db371249ca392a622",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD",
      "relation": "holding_temperature",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "ALL",
            "args": [
              {
                "op": "GE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "57°C",
                  "amount": 57.0,
                  "unit": "celsius"
                }
              },
              {
                "op": "GE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "135°F",
                  "amount": 135.0,
                  "unit": "fahrenheit"
                }
              }
            ]
          },
          {
            "op": "ALL",
            "args": [
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "5°C",
                  "amount": 5.0,
                  "unit": "celsius"
                }
              },
              {
                "op": "LE",
                "field": "temperature",
                "value": {
                  "type": "quantity",
                  "text": "41°F",
                  "amount": 41.0,
                  "unit": "fahrenheit"
                }
              }
            ]
          },
          {
            "op": "ALL",
            "args": [
              {
                "op": "EQ",
                "field": "food_type",
                "value": {
                  "type": "text",
                  "text": "roasts"
                }
              },
              {
                "op": "ANY",
                "args": [
                  {
                    "op": "EQ",
                    "field": "preparation",
                    "value": {
                      "type": "text",
                      "text": "cooked to a temperature and for a time specified"
                    },
                    "references": [
                      {
                        "relation": "specified_by",
                        "text": "3-401.11(B)"
                      }
                    ]
                  },
                  {
                    "op": "EQ",
                    "field": "preparation",
                    "value": {
                      "type": "text",
                      "text": "reheated as specified"
                    },
                    "references": [
                      {
                        "relation": "specified_by",
                        "text": "3-403.11(E)"
                      }
                    ]
                  }
                ]
              },
              {
                "op": "ALL",
                "args": [
                  {
                    "op": "GE",
                    "field": "temperature",
                    "value": {
                      "type": "quantity",
                      "text": "54°C",
                      "amount": 54.0,
                      "unit": "celsius"
                    }
                  },
                  {
                    "op": "GE",
                    "field": "temperature",
                    "value": {
                      "type": "quantity",
                      "text": "130°F",
                      "amount": 130.0,
                      "unit": "fahrenheit"
                    }
                  }
                ]
              }
            ]
          }
        ]
      },
      "modality": "required",
      "exceptions": [
        {
          "when": {
            "op": "ANY",
            "args": [
              {
                "op": "EQ",
                "field": "activity",
                "value": {
                  "type": "text",
                  "text": "preparation"
                }
              },
              {
                "op": "EQ",
                "field": "activity",
                "value": {
                  "type": "text",
                  "text": "cooking"
                }
              },
              {
                "op": "EQ",
                "field": "activity",
                "value": {
                  "type": "text",
                  "text": "cooling"
                }
              },
              {
                "op": "EQ",
                "field": "time_control",
                "value": {
                  "type": "text",
                  "text": "time is used as the public health control"
                },
                "references": [
                  {
                    "relation": "specified_by",
                    "text": "3-501.19"
                  }
                ]
              },
              {
                "op": "EQ",
                "field": "food_type",
                "value": {
                  "type": "text",
                  "text": "EGGS that have not been treated to destroy all viable Salmonellae"
                }
              },
              {
                "op": "ALL",
                "args": [
                  {
                    "op": "EQ",
                    "field": "food_type",
                    "value": {
                      "type": "text",
                      "text": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form"
                    }
                  },
                  {
                    "op": "EQ",
                    "field": "equipment",
                    "value": {
                      "type": "text",
                      "text": "specially designed EQUIPMENT that complies with the design and construction requirements"
                    },
                    "references": [
                      {
                        "relation": "specified_by",
                        "text": "4-204.13(E)"
                      }
                    ]
                  }
                ]
              }
            ]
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
    },
    {
      "kind": "rule",
      "subject": "roasts",
      "relation": "holding_temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "GE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "54°C",
              "amount": 54.0,
              "unit": "celsius"
            }
          },
          {
            "op": "GE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "130°F",
              "amount": 130.0,
              "unit": "fahrenheit"
            }
          }
        ]
      },
      "modality": "permitted",
      "requires": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "preparation",
            "value": {
              "type": "text",
              "text": "cooked to a temperature and for a time specified"
            },
            "references": [
              {
                "relation": "specified_by",
                "text": "3-401.11(B)"
              }
            ]
          },
          {
            "op": "EQ",
            "field": "preparation",
            "value": {
              "type": "text",
              "text": "reheated as specified"
            },
            "references": [
              {
                "relation": "specified_by",
                "text": "3-403.11(E)"
              }
            ]
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 1080
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "EGGS that have not been treated to destroy all viable Salmonellae",
      "relation": "placement",
      "object": {
        "type": "text",
        "text": "refrigerated EQUIPMENT"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 1080
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "refrigerated EQUIPMENT",
      "relation": "air_temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "air_temperature",
            "value": {
              "type": "quantity",
              "text": "7°C",
              "amount": 7.0,
              "unit": "celsius"
            }
          },
          {
            "op": "LE",
            "field": "air_temperature",
            "value": {
              "type": "quantity",
              "text": "45°F",
              "amount": 45.0,
              "unit": "fahrenheit"
            }
          }
        ]
      },
      "modality": "required",
      "scope": {
        "op": "EQ",
        "field": "food_type",
        "value": {
          "type": "text",
          "text": "EGGS that have not been treated to destroy all viable Salmonellae"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 1080
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "TIME/TEMPERATURE CONTROL FOR SAFETY FOOD in a homogenous liquid form",
      "relation": "temperature_control",
      "object": {
        "type": "text",
        "text": "outside of the temperature control requirements"
      },
      "modality": "permitted",
      "requires": {
        "op": "EQ",
        "field": "equipment",
        "value": {
          "type": "text",
          "text": "specially designed EQUIPMENT that complies with the design and construction requirements"
        },
        "references": [
          {
            "relation": "specified_by",
            "text": "4-204.13(E)"
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 1080
        }
      ]
    }
  ],
  "unresolved": [
    {
      "evidence": {
        "start": 0,
        "end": 1080
      },
      "reason": "unsupported",
      "detail": "Referenced cooking, reheating and equipment provisions are not present; their detailed requirements or actual satisfaction cannot be established from this excerpt."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Default holding limits have preparation/cooking/cooling/time-control and specified-equipment exceptions.
- The equipment clause is a cross-reference; do not claim the referenced design requirements were extracted from this excerpt.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-00

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
Engineering controls reduce user exposures by removing the hazard from the process or by placing a barrier between the hazard and the user. Properly designed, used, and maintained engineering controls protect users effectively without placing primary responsibility of implementation on the user. For example, acceptable room ventilation should help remove particles and maintain a healthy work environment. Based on assessing three makerspaces at a university, Secondo et al. [2020] recommended a minimum of six air changes per hour (ACH) within the makerspace and/or using a portable HEPA (high efficiency particulate air) filter to lower ultrafine particle concentrations during printer operation. A study by Viitanen et al. [2021] concluded that for regular or long-time use of desktop 3D printers, the general ventilation specification of three ACH was not a sufficient control measure for ultrafine emissions. Some localities may also have specific codes that require mechanical exhaust in addition to room ventilation.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "a15531bb6a6bdf8e60106a93eedfef260fb684ef81342e9fe5d2c679dc6b09dd",
  "task_sha256": "323bea51b5c04b030b6f15e446374a63dba39e0efeb773b2b9bbdbb7830b9a2f",
  "document_id": "niosh",
  "section": "4-4-first",
  "start": 0,
  "end": 1025,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Engineering controls",
      "relation": "reduce",
      "object": {
        "type": "text",
        "text": "user exposures"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 1025
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Engineering controls",
      "relation": "mechanism",
      "object": {
        "type": "text",
        "text": "removing the hazard from the process or by placing a barrier between the hazard and the user"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 1025
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Secondo et al. [2020]",
      "relation": "exposure_control",
      "object": {
        "op": "ANY",
        "args": [
          {
            "op": "GE",
            "field": "air_changes",
            "value": {
              "type": "quantity",
              "text": "six air changes per hour",
              "amount": 6.0,
              "unit": "ach"
            }
          },
          {
            "op": "EQ",
            "field": "filtration",
            "value": {
              "type": "text",
              "text": "using a portable HEPA (high efficiency particulate air) filter"
            }
          }
        ]
      },
      "modality": "recommended",
      "scope": {
        "op": "EQ",
        "field": "study_context",
        "value": {
          "type": "text",
          "text": "assessing three makerspaces at a university"
        }
      },
      "attribution": "Secondo et al. [2020]",
      "evidence": [
        {
          "start": 0,
          "end": 1025
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Viitanen et al. [2021]",
      "relation": "sufficiency",
      "object": {
        "type": "text",
        "text": "three ACH"
      },
      "modality": "asserted",
      "polarity": "negative",
      "scope": {
        "op": "EQ",
        "field": "usage",
        "value": {
          "type": "text",
          "text": "regular or long-time use of desktop 3D printers"
        }
      },
      "attribution": "Viitanen et al. [2021]",
      "evidence": [
        {
          "start": 0,
          "end": 1025
        }
      ]
    }
  ],
  "unresolved": [
    {
      "evidence": {
        "start": 916,
        "end": 1025
      },
      "reason": "unspecified",
      "detail": "Possibility does not identify an applicable local requirement."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The six-ACH recommendation is attributed to a study; it is not a universal binding requirement.
- Preserve and/or alternatives and the insufficiency finding’s regular/long-time-use scope.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-01

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
Engineering controls can also include placing 3D printers inside ventilated enclosures, or installing printers under a fume hood or next to a local exhaust to provide source control. Such a strategy is more efficient than general dilution ventilation. NIOSH engineers have evaluated control of particulate emissions (including ultrafine) at the point of generation using local exhaust ventilation (LEV) and HEPA filtration [Dunn et al. 2020b, Stefaniak et al. 2019a]. Using a filtered enclosing hood placed over a 3D printer resulted in a reduction of 97% to 99% of particle emissions [Hall et al. 2019]. Viitanen et al. [2021] retrofitted an enclosure around a 3D printer and were able to reduce particle emissions by 97%. When a LEV system was attached to the enclosure and the exhausted air was vented outdoor through a HEPA filter, the reduction increased to 99% [Viitanen et al. 2021]. Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses |
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "3fd7153e5f5c54fe56838bca33b28cd3a5ed1629502e26df906474f643e31fb9",
  "task_sha256": "b858ce79cff37ade4f066c03f0777a1998ece7fe8f9c935a75830c989a692dc9",
  "document_id": "niosh",
  "section": "4-4-enclosures",
  "start": 1027,
  "end": 2022,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Engineering controls",
      "relation": "options",
      "object": {
        "type": "text",
        "text": "placing 3D printers inside ventilated enclosures"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Engineering controls",
      "relation": "options",
      "object": {
        "type": "text",
        "text": "installing printers under a fume hood or next to a local exhaust"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    },
    {
      "kind": "description",
      "subject": "filtered enclosing hood placed over a 3D printer",
      "relation": "emission_reduction",
      "object": {
        "type": "text",
        "text": "97% to 99%"
      },
      "modality": "asserted",
      "attribution": "Hall et al. 2019",
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    },
    {
      "kind": "description",
      "subject": "an enclosure",
      "relation": "emission_reduction",
      "object": {
        "type": "text",
        "text": "97%"
      },
      "modality": "asserted",
      "scope": {
        "op": "EQ",
        "field": "equipment",
        "value": {
          "type": "text",
          "text": "around a 3D printer"
        }
      },
      "attribution": "Viitanen et al. [2021]",
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    },
    {
      "kind": "description",
      "subject": "LEV system",
      "relation": "emission_reduction",
      "object": {
        "type": "text",
        "text": "99%"
      },
      "modality": "asserted",
      "requires": {
        "op": "ALL",
        "args": [
          {
            "op": "EQ",
            "field": "equipment",
            "value": {
              "type": "text",
              "text": "attached to the enclosure"
            }
          },
          {
            "op": "EQ",
            "field": "exhaust",
            "value": {
              "type": "text",
              "text": "exhausted air was vented outdoor through a HEPA filter"
            }
          }
        ]
      },
      "attribution": "Viitanen et al. 2021",
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    },
    {
      "kind": "description",
      "subject": "source control",
      "relation": "property",
      "object": {
        "type": "text",
        "text": "more efficient than general dilution ventilation"
      },
      "modality": "asserted",
      "scope": {
        "op": "ANY",
        "args": [
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "placing 3D printers inside ventilated enclosures"
            }
          },
          {
            "op": "EQ",
            "field": "method",
            "value": {
              "type": "text",
              "text": "installing printers under a fume hood or next to a local exhaust"
            }
          }
        ]
      },
      "evidence": [
        {
          "start": 0,
          "end": 995
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep percentages attached to the cited experimental configurations; they are not guaranteed reductions for every printer.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-02

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
“Administrative controls” refer to employer-established work practices and policies to reduce or prevent hazardous exposures. Their effectiveness depends on employer commitment and user acceptance. Regular monitoring and reinforcement are necessary to ensure that policies and procedures are followed consistently. If the risk cannot be avoided, policies should limit personnel exposure to 3D printers, printer emissions, and associated activities. For example, keep printers in a separately ventilated room that users only enter when necessary to retrieve completed parts or do printer maintenance.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "900e91f143571cb1b266185f6390d1b43a6142532ad9ca7a5e28761547dacf83",
  "task_sha256": "a322c7ca04d5bcdb55f3c2febcd06c573928802c6e0f7c78f8363dc60862c375",
  "document_id": "niosh",
  "section": "4-5-intro",
  "start": 2024,
  "end": 2623,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "“Administrative controls”",
      "relation": "refer_to",
      "object": {
        "type": "text",
        "text": "employer-established work practices and policies"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 599
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Their effectiveness",
      "subject_binding": "administrative_controls",
      "subject_attribute": "effectiveness",
      "relation": "depends_on",
      "object": {
        "type": "text",
        "text": "employer commitment and user acceptance"
      },
      "modality": "asserted",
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
    },
    {
      "kind": "description",
      "subject": "Regular monitoring and reinforcement",
      "relation": "necessary_for",
      "object": {
        "type": "text",
        "text": "policies and procedures are followed consistently"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 599
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "policies",
      "relation": "exposure",
      "object": {
        "type": "text",
        "text": "limit personnel exposure to 3D printers, printer emissions, and associated activities"
      },
      "modality": "recommended",
      "requires": {
        "op": "EQ",
        "field": "risk",
        "value": {
          "type": "text",
          "text": "risk cannot be avoided"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 599
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- The separately ventilated room is an example, not a claim that all workplaces have such a room.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-03

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
Cleaning • Cleaning work areas frequently, including between prints or daily. • Using wet wiping for cleaning purposes. • Using a HEPA-filtered vacuum. Do not dry sweep or use compressed air. • • Properly handling filters during removal, replacement, and disposal, as well as checking and replacing seals as needed. Handling and disposing of all waste materials (including cleaning materials and gloves) in compliance with all applicable federal, state, and local regulations.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "fbd7d098d759d93d9d4b50c90d195b0a983d36fbef3b5d7f7091c85fd2303e61",
  "task_sha256": "2eb68f8f1482a7fd05a9031540702a371650c47302e8d387a280651b633cd8a2",
  "document_id": "niosh",
  "section": "4-5-cleaning",
  "start": 2625,
  "end": 3101,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Cleaning",
      "relation": "frequency",
      "object": {
        "type": "text",
        "text": "frequently, including between prints or daily"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Cleaning",
      "relation": "method",
      "object": {
        "type": "text",
        "text": "wet wiping"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Cleaning",
      "relation": "method",
      "object": {
        "type": "text",
        "text": "HEPA-filtered vacuum"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "filters",
      "relation": "handling",
      "object": {
        "type": "text",
        "text": "Properly handling filters during removal, replacement, and disposal"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "all waste materials",
      "relation": "compliance",
      "object": {
        "type": "text",
        "text": "all applicable federal, state, and local regulations"
      },
      "modality": "recommended",
      "scope": {
        "op": "EQ",
        "field": "activity",
        "value": {
          "type": "text",
          "text": "Handling and disposing"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Cleaning",
      "relation": "method",
      "object": {
        "type": "text",
        "text": "dry sweep"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Cleaning",
      "relation": "method",
      "object": {
        "type": "text",
        "text": "compressed air"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "seals",
      "relation": "maintenance",
      "object": {
        "type": "text",
        "text": "checking and replacing seals as needed"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 476
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Do not promote the two expressly prohibited cleaning methods into recommendations.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-04

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
Hot temperatures • Turning off an FFF printer if the nozzle clogs and allowing time to ventilate and cool down before removing the cover.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "79e1735fa26e0c7a2b9c230291343fd1f5090a5da239cd98e73d5d45073cdd87",
  "task_sha256": "30cad999f8afab9c5ea8b2e4eb263f15b23b05c7f1d03df151ad77b829143c2f",
  "document_id": "niosh",
  "section": "4-5-hot",
  "start": 3103,
  "end": 3240,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "FFF printer",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "Turning off"
      },
      "modality": "recommended",
      "scope": {
        "op": "EQ",
        "field": "fault",
        "value": {
          "type": "text",
          "text": "nozzle clogs"
        }
      },
      "evidence": [
        {
          "start": 0,
          "end": 137
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "FFF printer",
      "relation": "sequence",
      "object": {
        "type": "text",
        "text": "allowing time to ventilate and cool down"
      },
      "modality": "recommended",
      "scope": {
        "op": "EQ",
        "field": "fault",
        "value": {
          "type": "text",
          "text": "nozzle clogs"
        }
      },
      "timing": {
        "relation": "before",
        "origin": "removing the cover"
      },
      "evidence": [
        {
          "start": 0,
          "end": 137
        }
      ]
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Keep the clogged-nozzle condition and the ventilate/cool-before-opening order.

**Inclusion / new-label decision:** Pending

**Review notes:**



## ex2-document-niosh-05

Stratum: `documents_niosh`. Label status: `existing-labels-accepted-inclusion-pending`.

Task scope: `all assertions`.

**Source**

```text
4.6 Personal protective equipment PPE is the least effective means for controlling hazardous exposures. Proper use of PPE requires a comprehensive program and a high level of user involvement and commitment. The correct PPE must be chosen for each hazard. Supporting programs such as training, fit testing, changeout schedules, and medical assessment (for respirator usage) may be needed or required by law. PPE should not be the sole method for controlling hazardous exposures. Because PPE is only effective if properly selected, used, and maintained, PPE should be relied upon only until effective engineering and administrative controls are in place.
```

**Provenance**

```json
{
  "kind": "existing-document",
  "source_sha256": "b57c4bec359aa6acae630b4f9a22d3e19acc2b91e2d8b612376325a1087b55c3",
  "task_sha256": "89e7897e36425de59b224465f2f30938e9915d07861abc522a6740a90ce43425",
  "document_id": "niosh",
  "section": "4-6-policy",
  "start": 3242,
  "end": 3895,
  "title": "Approaches to Safe 3D Printing: A Guide for Makerspace Users, Schools, Libraries, and Small Businesses",
  "edition": "NIOSH Publication 2024-103 (November 2023), §§4.4–4.6, printed pp. 11, 18–19",
  "url": "https://www.cdc.gov/niosh/docs/2024-103/pdfs/2024-103.pdf",
  "snapshot_sha256": "b311506ba8bcba562aace9f6ade735c38674d4353960080375dfe8eb76f28426",
  "annotation_sha256": "1e23729fa4a2745f4bc5c577e5d28dad889a5bbe14a4f55edd801d827fa89d44"
}
```

**Required facts / unresolved fragments**

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "PPE",
      "relation": "effectiveness_rank",
      "object": {
        "type": "text",
        "text": "least effective means for controlling hazardous exposures"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 653
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Proper use of PPE",
      "relation": "requires",
      "object": {
        "type": "text",
        "text": "a comprehensive program and a high level of user involvement and commitment"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 653
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "correct PPE",
      "relation": "selection",
      "object": {
        "type": "text",
        "text": "each hazard"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 653
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "PPE",
      "relation": "reliance",
      "object": {
        "type": "text",
        "text": "relied upon only until effective engineering and administrative controls are in place"
      },
      "modality": "recommended",
      "requires": {
        "op": "EQ",
        "field": "usage",
        "value": {
          "type": "text",
          "text": "properly selected, used, and maintained"
        }
      },
      "timing": {
        "relation": "until",
        "origin": "effective engineering and administrative controls are in place"
      },
      "evidence": [
        {
          "start": 0,
          "end": 653
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "PPE",
      "relation": "reliance",
      "object": {
        "op": "NOT",
        "args": [
          {
            "op": "EQ",
            "field": "reliance",
            "value": {
              "type": "text",
              "text": "sole method for controlling hazardous exposures"
            }
          }
        ]
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 653
        }
      ]
    }
  ],
  "unresolved": [
    {
      "evidence": {
        "start": 256,
        "end": 407
      },
      "reason": "unspecified",
      "detail": "Preserve possibility; do not infer which programs are actually legally required."
    }
  ]
}
```

**Meaning checks — manual, not separately scored**

- Preserve may versus must and the prohibition on relying solely on PPE.

**Inclusion / new-label decision:** Pending

**Review notes:**


