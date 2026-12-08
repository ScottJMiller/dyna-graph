# Capability corpus: development review

Status: Draft, awaiting semantic review.

Check facts, decomposition, modality, conditions, time origins, references, pronoun bindings and task scope. Mechanical validation is not semantic acceptance. Confirmation families are not used for development inference.

## cap-development-workshop-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-development-workshop-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> Unit Wren-1 is made of steel.

Expected (offsets refer to the exact corpus string):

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

Decision: Unreviewed

## cap-development-workshop-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> Unit Wren-1 is made of steel. Unit Wren-2 is made of ceramic.

Expected (offsets refer to the exact corpus string):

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

Decision: Unreviewed

## cap-development-workshop-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> Unit Wren-1 is made of steel. Unit Wren-2 is made of ceramic. Unit Wren-3 is made of brass. Unit Wren-4 is made of copper.

Expected (offsets refer to the exact corpus string):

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
          "end": 122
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
          "end": 122
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 122
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 122
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> Unit Wren-1 is made of steel. Unit Wren-2 is made of ceramic. Unit Wren-3 is made of brass. Unit Wren-4 is made of copper. Unit Wren-5 is made of glass. Unit Wren-6 is made of rubber. Unit Wren-7 is made of aluminium. Unit Wren-8 is made of carbon.

Expected (offsets refer to the exact corpus string):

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
          "end": 248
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
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Wren-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 248
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Dara must inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 37
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Dara may inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "permitted",
      "evidence": [
        {
          "start": 0,
          "end": 36
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Dara must not inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 41
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Dara should inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 39
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> Unit Wren does not contain lead.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Wren",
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
          "end": 32
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Wren must have a temperature of 40 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Wren",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "40 C",
        "amount": 40.0,
        "unit": "celsius"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 42
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Wren must remain at or below 40 C.

Expected (offsets refer to the exact corpus string):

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
      "evidence": [
        {
          "start": 0,
          "end": 39
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> Unit Wren must be at or below 40 C within 2 hours from inspection and at or below 30 C within 5 hours from inspection.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Wren",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "40 C",
              "amount": 40.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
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
              "text": "30 C",
              "amount": 30.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
              "limit": {
                "type": "quantity",
                "text": "5 hours",
                "amount": 5.0,
                "unit": "hours"
              }
            }
          }
        ]
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 118
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> When the state is active, Operator Dara must inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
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
          "end": 63
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> When the state is active and the status is ready, Operator Dara must inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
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
          "end": 87
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> When the state is active or the status is ready, Operator Dara must inspect Unit Wren.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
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
          "end": 86
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Operator Dara must inspect Unit Wren unless the status is suspended.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "required",
      "exceptions": [
        {
          "when": {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "suspended"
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

Decision: Unreviewed

## cap-development-workshop-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Dara must inspect Unit Wren. They must log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 63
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
            "start": 38,
            "end": 42
          },
          "antecedents": [
            {
              "mention": "Operator Dara",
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
          "end": 63
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Operator Dara must inspect Unit Wren as specified by Section K.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "required",
      "references": [
        {
          "relation": "specified_by",
          "text": "Section K"
        }
      ],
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

Decision: Unreviewed

## cap-development-workshop-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Before startup, Operator Dara must inspect Unit Wren and log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Wren"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 72
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Dara",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "log the result"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 72
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Wren`.

> When the state is active, Unit Wren must remain at or below 40 C. Unit Wren must not be opened.

Expected (offsets refer to the exact corpus string):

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

Decision: Unreviewed

## cap-development-workshop-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Wren`.

> Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic.      
> When the state is active, Unit Wren must remain at or below 40 C. Unit Wren must not be opened.

Expected (offsets refer to the exact corpus string):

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
          "end": 224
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
          "end": 224
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Wren`.

> Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic.                     
> When the state is active, Unit Wren must remain at or below 40 C. Unit Wren must not be opened.

Expected (offsets refer to the exact corpus string):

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
          "end": 608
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
          "end": 608
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-workshop-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Wren`.

> Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic. Other Wren equipment is made of plastic.                                         
> When the state is active, Unit Wren must remain at or below 40 C. Unit Wren must not be opened.

Expected (offsets refer to the exact corpus string):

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
          "end": 1120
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
          "end": 1120
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-development-laboratory-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> ceramic is the material of Unit Lumen-1.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Lumen-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 40
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> ceramic is the material of Unit Lumen-1. brass is the material of Unit Lumen-2.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Lumen-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 79
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 79
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> ceramic is the material of Unit Lumen-1. brass is the material of Unit Lumen-2. copper is the material of Unit Lumen-3. glass is the material of Unit Lumen-4.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Lumen-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 158
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 158
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 158
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 158
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> ceramic is the material of Unit Lumen-1. brass is the material of Unit Lumen-2. copper is the material of Unit Lumen-3. glass is the material of Unit Lumen-4. rubber is the material of Unit Lumen-5. aluminium is the material of Unit Lumen-6. carbon is the material of Unit Lumen-7. steel is the material of Unit Lumen-8.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Lumen-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Lumen-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 320
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Eli is required to inspect Unit Lumen.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 47
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Eli is permitted to inspect Unit Lumen.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "permitted",
      "evidence": [
        {
          "start": 0,
          "end": 48
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Eli shall not inspect Unit Lumen.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 42
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Eli is advised to inspect Unit Lumen.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 46
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> Lead is not present in Unit Lumen.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Lumen",
      "relation": "contains",
      "object": {
        "type": "text",
        "text": "Lead"
      },
      "modality": "asserted",
      "polarity": "negative",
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

Decision: Unreviewed

## cap-development-laboratory-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Lumen shall be maintained at 41 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "41 C",
        "amount": 41.0,
        "unit": "celsius"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 39
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Lumen shall be kept at no more than 41 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "41 C",
          "amount": 41.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 46
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> Unit Lumen shall be at or below 41 C within 2 hours from inspection and at or below 31 C within 5 hours from inspection.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "41 C",
              "amount": 41.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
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
              "text": "31 C",
              "amount": 31.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
              "limit": {
                "type": "quantity",
                "text": "5 hours",
                "amount": 5.0,
                "unit": "hours"
              }
            }
          }
        ]
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 120
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> Operator Eli must inspect Unit Lumen if the state is active.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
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
          "end": 60
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> Operator Eli must inspect Unit Lumen if the state is active and the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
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
          "end": 84
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> Operator Eli must inspect Unit Lumen if the state is active or the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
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
          "end": 83
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Operator Eli must inspect Unit Lumen except when the status is suspended.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "required",
      "exceptions": [
        {
          "when": {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "suspended"
            }
          },
          "effect": "disapply"
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 73
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Eli must inspect Unit Lumen and they must log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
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
      "subject": "they",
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
          "mention": "they",
          "evidence": {
            "start": 41,
            "end": 45
          },
          "antecedents": [
            {
              "mention": "Operator Eli",
              "evidence": {
                "start": 0,
                "end": 12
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

Decision: Unreviewed

## cap-development-laboratory-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Operator Eli is required to inspect Unit Lumen following the requirements in Section K.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "required",
      "references": [
        {
          "relation": "specified_by",
          "text": "Section K"
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 87
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Operator Eli must inspect Unit Lumen and log the result before startup.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Lumen"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 71
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Eli",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "log the result"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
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

Decision: Unreviewed

## cap-development-laboratory-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Lumen`.

> Unit Lumen shall remain at no more than 41 C if the state is active. Unit Lumen shall not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "41 C",
          "amount": 41.0,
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
          "end": 100
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 100
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Lumen`.

> Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic.   
> Unit Lumen shall remain at no more than 41 C if the state is active. Unit Lumen shall not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "41 C",
          "amount": 41.0,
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
          "end": 229
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 229
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Lumen`.

> Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic.         
> Unit Lumen shall remain at no more than 41 C if the state is active. Unit Lumen shall not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "41 C",
          "amount": 41.0,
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
          "end": 613
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 613
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-laboratory-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Lumen`.

> Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic. Other Lumen equipment is made of plastic.                 
> Unit Lumen shall remain at no more than 41 C if the state is active. Unit Lumen shall not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "41 C",
          "amount": 41.0,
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
          "end": 1125
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Lumen",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 1125
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-development-depot-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> Unit Kestrel-1 consists of brass.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Kestrel-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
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

Decision: Unreviewed

## cap-development-depot-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> Unit Kestrel-1 consists of brass. Unit Kestrel-2 consists of copper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Kestrel-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 68
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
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

Decision: Unreviewed

## cap-development-depot-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> Unit Kestrel-1 consists of brass. Unit Kestrel-2 consists of copper. Unit Kestrel-3 consists of glass. Unit Kestrel-4 consists of rubber.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Kestrel-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 137
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 137
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 137
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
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

Decision: Unreviewed

## cap-development-depot-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> Unit Kestrel-1 consists of brass. Unit Kestrel-2 consists of copper. Unit Kestrel-3 consists of glass. Unit Kestrel-4 consists of rubber. Unit Kestrel-5 consists of aluminium. Unit Kestrel-6 consists of carbon. Unit Kestrel-7 consists of steel. Unit Kestrel-8 consists of ceramic.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Kestrel-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Kestrel-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 280
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Noor shall inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 41
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Noor is allowed to inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "permitted",
      "evidence": [
        {
          "start": 0,
          "end": 49
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Noor is not allowed to inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 53
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Noor is recommended to inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 53
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> Unit Kestrel contains no lead.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Kestrel",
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
          "end": 30
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Kestrel is required to stay at 42 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "42 C",
        "amount": 42.0,
        "unit": "celsius"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 41
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Kestrel is required to stay at 42 C or lower.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "42 C",
          "amount": 42.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 50
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> From inspection, Unit Kestrel must be at or below 42 C within 2 hours and at or below 32 C within 5 hours.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "42 C",
              "amount": 42.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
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
              "text": "32 C",
              "amount": 32.0,
              "unit": "celsius"
            },
            "timing": {
              "relation": "within",
              "origin": "inspection",
              "limit": {
                "type": "quantity",
                "text": "5 hours",
                "amount": 5.0,
                "unit": "hours"
              }
            }
          }
        ]
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 106
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> If the state is active, Operator Noor shall inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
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
          "end": 65
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> If the state is active and the status is ready, Operator Noor shall inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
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
          "end": 89
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> If the state is active or the status is ready, Operator Noor shall inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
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
          "end": 88
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Unless the status is suspended, Operator Noor shall inspect Unit Kestrel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "required",
      "exceptions": [
        {
          "when": {
            "op": "EQ",
            "field": "status",
            "value": {
              "type": "text",
              "text": "suspended"
            }
          },
          "effect": "disapply"
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 73
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Noor is required to inspect Unit Kestrel. They shall log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 77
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
            "start": 51,
            "end": 55
          },
          "antecedents": [
            {
              "mention": "Operator Noor",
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
          "end": 77
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Operator Noor shall inspect Unit Kestrel under the procedure in Section K.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "required",
      "references": [
        {
          "relation": "specified_by",
          "text": "Section K"
        }
      ],
      "evidence": [
        {
          "start": 0,
          "end": 74
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Operator Noor must both inspect Unit Kestrel and log the result before startup.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Kestrel"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 79
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Noor",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "log the result"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 79
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Kestrel`.

> If the state is active, Unit Kestrel is required to stay at 42 C or lower. Unit Kestrel is not allowed to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "42 C",
          "amount": 42.0,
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
          "end": 116
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 116
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Kestrel`.

> Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic.                                         
> If the state is active, Unit Kestrel is required to stay at 42 C or lower. Unit Kestrel is not allowed to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "42 C",
          "amount": 42.0,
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
          "end": 245
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 245
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Kestrel`.

> Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic.                             
> If the state is active, Unit Kestrel is required to stay at 42 C or lower. Unit Kestrel is not allowed to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "42 C",
          "amount": 42.0,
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
          "end": 629
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 629
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-development-depot-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Kestrel`.

> Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic. Other Kestrel equipment is made of plastic.             
> If the state is active, Unit Kestrel is required to stay at 42 C or lower. Unit Kestrel is not allowed to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "42 C",
          "amount": 42.0,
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
          "end": 1141
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Kestrel",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 1141
        }
      ]
    }
  ]
}
```

Decision: Unreviewed
