# Broader extraction corpus — development review

Status: **Draft; review required.** Passing mechanical checks does not accept these annotations.

Review 30 new synthetic annotations and inclusion of three original anchors plus 18 already-accepted document excerpts. Original document labels and source snapshots are unchanged. NASA/FAA and capability confirmation families are not included. All cases are development material, not a new held-out test.

For each card, check that required facts are complete, supported and correctly qualified, and that unresolved/no-assertion decisions are justified. Meaning checks are manual prompts, not separate scored labels. The complete canonical claims and unresolved fragments are scored. Update Decision to Accept/Revise and record corrections; annotation changes require reconciliation into JSON plus a new manifest hash before measurements.

Document provenance is controller-owned context, not a claim inferred from the excerpt. Local evidence offsets index the displayed source; provenance start/end identify that excerpt in its normalized document snapshot. No live legal/medical applicability is asserted.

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
  "source_sha256": "0fa4acbddca3d5de1dd013a6ac8cd670071d2a84ad092e5c0512a9aacd96020e"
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
  "source_sha256": "8f227c7c071f3f1e7734f4ee09052a41f8f275f2c9d30ed646b633dd7c03f83f"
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
  "source_sha256": "bdce4ad8dd478992847da3d86ec678ee43eebf48aee692581338aea87cfbc9a2"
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
  "source_sha256": "8baad795cabe9d8e68c0bfd64f62c80cf5239f6befe78e4852f84fb918dd2bc6"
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
  "source_sha256": "87c3649dbba0fc5243eea935508b806c564cb1ce6eff44726601c1edf2c85587"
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
  "source_sha256": "f02527d5a3907f1c5bb25dc9176d759277568f0739501d6d0a1791aca31e41dd"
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
  "source_sha256": "fbcb7f64d4c7aff92f56d2f52abfa119b3f67efe1daa6e9daba6e3b7c52d7219"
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
  "source_sha256": "38de38af5457d8f311f58f52809d8c9859f796f679a2205facaa8cee33aa9549"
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
  "source_sha256": "0afd85d4081c7d96f606926cccc354e6689cfdeabce06c18e763d8dc2871c16d"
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
  "source_sha256": "42b9466662509b2765b6461513addcbcc68884c63436fcd9c24add830110c6f9"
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
  "source_sha256": "f6b0e98d423d248469c7b868164c2b0090d2f38c99a89640c52531739a9a76ed"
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
  "source_sha256": "c4bdcee5ad920256014437f05e4d523dca95e230e063030e79bf4ce62bf834e7"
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
  "source_sha256": "9d4b2901ff726930fb6a281ec5ccfeb2a0a52ff445218f19b9b1433efc12a9b5"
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
  "source_sha256": "0e566958e6a06f9a62ed55e60cdc321a9b8f270e3b04a4c0cfbb730f67a5b7f2"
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
  "source_sha256": "6e40ac4faaaad2b8028f3989863754e7cbd427e7f613423dad3bd7c00180401d"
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
  "source_sha256": "322f01b8a0672ee1d3a184176449bacd4607586c345c86fe37f1f53da50b1876"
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
  "source_sha256": "bd45d7890b03510d3a10ac5454eec37930be732088477fe0bd28a061325f8611"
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
  "source_sha256": "1d84d5dc68cfde37b7518632743256532973369d513d9d1051c1d49a28b1a5a1"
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
  "source_sha256": "04c494720864da11a8268ce8e378c189d1b6452bf607a1caee8038c31511c87e"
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
  "source_sha256": "6df0c352ac57eab32b96df5b1acec38c8460170dca6f6875581ad5d911d33d28"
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
  "source_sha256": "00755c40ea3f3b8136ececf4d9c4400d546daa7dff4fc10fe60baebc8e062da7"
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
  "source_sha256": "6b98214ee06df910a60f51056fbec6083ee34bb47cad411d6f936ddd17a0674a"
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
  "source_sha256": "2204dde5807816d2ac1fdab46fd67e11baf968e4d61e5ee8f52556521ea0d562"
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
  "source_sha256": "e9253a510adc464538fde02b39f86c08270ce5ae39b436a9620b3776624a2424"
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
  "source_sha256": "19861401cb18c56757a5df1045392d916d9adefe5c1eea0d86b8f7bb8f7f98ff"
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
  "source_sha256": "a8d024b5449d924f37763d862efd4af2869d3c03b12a1332199c3c3fe97a49d6"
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
  "source_sha256": "a6326bc84c9a705ff6e9de9af922b9c6d67ede955e030860e26e091f00594b2d"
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
  "source_sha256": "1318edad099fcfc79ca63af51995840f83e410805b9cce981c6425ac9b27818e"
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

## gen-dev-unsupported-after-supported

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
  "source_sha256": "0b4f2f0a8cb94ff225aaa161b1864e0db6a2105ca56093db166d0e3781d21219"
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

**Inclusion / new-label decision:** Pending

**Review notes:**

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
  "source_sha256": "8f227c7c071f3f1e7734f4ee09052a41f8f275f2c9d30ed646b633dd7c03f83f"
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
  "source_sha256": "6dd95c00e0631714d7eb245f6820fa83c2316a7555fa39045a8c49eb615b649a"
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
  "source_sha256": "d2f685db46b20b16036f0ce5008613a6e22f22aee77cd8c13c3de64cec8b6c2f"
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
  "source_sha256": "ce02d9f5290a5b7c762a722b731dcf8f023a3e9f42428ed29dfc52427f411070"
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
