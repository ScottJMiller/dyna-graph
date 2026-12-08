# Capability corpus: confirmation review

Status: Draft, awaiting semantic review.

Check facts, decomposition, modality, conditions, time origins, references, pronoun bindings and task scope. Mechanical validation is not semantic acceptance. Confirmation families are not used for development inference.

## cap-confirmation-observatory-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-confirmation-observatory-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> The material used for Unit Juniper-1 is copper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Juniper-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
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

## cap-confirmation-observatory-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> The material used for Unit Juniper-1 is copper. The material used for Unit Juniper-2 is glass.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Juniper-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 94
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 94
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> The material used for Unit Juniper-1 is copper. The material used for Unit Juniper-2 is glass. The material used for Unit Juniper-3 is rubber. The material used for Unit Juniper-4 is aluminium.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Juniper-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 193
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 193
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 193
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 193
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> The material used for Unit Juniper-1 is copper. The material used for Unit Juniper-2 is glass. The material used for Unit Juniper-3 is rubber. The material used for Unit Juniper-4 is aluminium. The material used for Unit Juniper-5 is carbon. The material used for Unit Juniper-6 is steel. The material used for Unit Juniper-7 is ceramic. The material used for Unit Juniper-8 is brass.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Juniper-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Juniper-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 384
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Ivo has to inspect Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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

## cap-confirmation-observatory-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Ivo has permission to inspect Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
      },
      "modality": "permitted",
      "evidence": [
        {
          "start": 0,
          "end": 52
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Ivo is not permitted to inspect Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 54
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Ivo ought to inspect Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
      },
      "modality": "recommended",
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

Decision: Unreviewed

## cap-confirmation-observatory-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> No lead is contained in Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Juniper",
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
          "end": 37
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Juniper must remain at exactly 43 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "43 C",
        "amount": 43.0,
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

## cap-confirmation-observatory-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Juniper must remain no warmer than 43 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "43 C",
          "amount": 43.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 45
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> Inspection starts both deadlines: within 2 hours, Unit Juniper must be at or below 43 C; within 5 hours, Unit Juniper must be at or below 33 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "43 C",
              "amount": 43.0,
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
              "text": "33 C",
              "amount": 33.0,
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
          "end": 143
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> The duty for Operator Ivo to inspect Unit Juniper applies when the state is active.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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
          "end": 83
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> The duty for Operator Ivo to inspect Unit Juniper applies when the state is active and the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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
          "end": 107
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> The duty for Operator Ivo to inspect Unit Juniper applies when the state is active or the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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
          "end": 106
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Operator Ivo is required to inspect Unit Juniper; this duty does not apply when the status is suspended.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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
          "end": 104
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Ivo shall inspect Unit Juniper; logging the result is also required of them.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 85
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "them",
      "subject_binding": "operator",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "logging the result"
      },
      "modality": "required",
      "bindings": [
        {
          "role": "operator",
          "mention": "them",
          "evidence": {
            "start": 80,
            "end": 84
          },
          "antecedents": [
            {
              "mention": "Operator Ivo",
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
          "end": 85
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Section K specifies how Operator Ivo must inspect Unit Juniper.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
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

## cap-confirmation-observatory-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Prior to startup, Operator Ivo is required to inspect Unit Juniper and log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Ivo",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Juniper"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 86
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Ivo",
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
          "end": 86
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Juniper`.

> Provided the state is active, Unit Juniper must remain no warmer than 43 C. Unit Juniper is not permitted to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "43 C",
          "amount": 43.0,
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
          "end": 119
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 119
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Juniper`.

> Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic.                                         
> Provided the state is active, Unit Juniper must remain no warmer than 43 C. Unit Juniper is not permitted to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "43 C",
          "amount": 43.0,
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
          "end": 248
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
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

## cap-confirmation-observatory-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Juniper`.

> Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic.                             
> Provided the state is active, Unit Juniper must remain no warmer than 43 C. Unit Juniper is not permitted to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "43 C",
          "amount": 43.0,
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
          "end": 632
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 632
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-observatory-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Juniper`.

> Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic. Other Juniper equipment is made of plastic.             
> Provided the state is active, Unit Juniper must remain no warmer than 43 C. Unit Juniper is not permitted to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "43 C",
          "amount": 43.0,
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
          "end": 1144
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Juniper",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 1144
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-confirmation-field_station-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> Unit Aster-1 has glass as its material.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Aster-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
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

## cap-confirmation-field_station-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> Unit Aster-1 has glass as its material. Unit Aster-2 has rubber as its material.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Aster-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 80
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 80
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> Unit Aster-1 has glass as its material. Unit Aster-2 has rubber as its material. Unit Aster-3 has aluminium as its material. Unit Aster-4 has carbon as its material.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Aster-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 165
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 165
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 165
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 165
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> Unit Aster-1 has glass as its material. Unit Aster-2 has rubber as its material. Unit Aster-3 has aluminium as its material. Unit Aster-4 has carbon as its material. Unit Aster-5 has steel as its material. Unit Aster-6 has ceramic as its material. Unit Aster-7 has brass as its material. Unit Aster-8 has copper as its material.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Aster-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Aster-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 328
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Mira is obliged to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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

## cap-confirmation-field_station-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Mira is authorized to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
      },
      "modality": "permitted",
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

## cap-confirmation-field_station-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Mira may not inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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

## cap-confirmation-field_station-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Mira is encouraged to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
      },
      "modality": "recommended",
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

## cap-confirmation-field_station-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> Unit Aster has no lead in it.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Aster",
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
          "end": 29
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Aster has to be kept at 44 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "44 C",
        "amount": 44.0,
        "unit": "celsius"
      },
      "modality": "required",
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

## cap-confirmation-field_station-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Aster has to be maintained at or below 44 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "44 C",
          "amount": 44.0,
          "unit": "celsius"
        }
      },
      "modality": "required",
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

## cap-confirmation-field_station-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> Unit Aster is required to meet two limits measured from inspection: no more than 44 C within 2 hours and no more than 34 C within 5 hours.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "44 C",
              "amount": 44.0,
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
              "text": "34 C",
              "amount": 34.0,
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
          "end": 138
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> Provided the state is active, Operator Mira is required to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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
          "end": 78
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> Provided the state is active and the status is ready, Operator Mira is required to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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
          "end": 102
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> Provided the state is active or the status is ready, Operator Mira is required to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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
          "end": 101
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Except if the status is suspended, Operator Mira is required to inspect Unit Aster.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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
          "end": 83
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Mira is obliged to inspect Unit Aster. They are also required to log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 89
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
            "start": 48,
            "end": 52
          },
          "antecedents": [
            {
              "mention": "Operator Mira",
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
          "end": 89
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Operator Mira shall inspect Unit Aster in accordance with Section K.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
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
          "end": 68
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Operator Mira shall inspect Unit Aster before startup; Operator Mira shall log the result before startup.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Mira",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Aster"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 105
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Mira",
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
          "end": 105
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Aster`.

> Unit Aster has to be maintained at or below 44 C whenever the state is active. Unit Aster may not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "44 C",
          "amount": 44.0,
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
          "end": 108
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 108
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Aster`.

> Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic.   
> Unit Aster has to be maintained at or below 44 C whenever the state is active. Unit Aster may not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "44 C",
          "amount": 44.0,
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
          "end": 237
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 237
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Aster`.

> Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic.         
> Unit Aster has to be maintained at or below 44 C whenever the state is active. Unit Aster may not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "44 C",
          "amount": 44.0,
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
          "end": 621
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 621
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-field_station-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Aster`.

> Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic. Other Aster equipment is made of plastic.                 
> Unit Aster has to be maintained at or below 44 C whenever the state is active. Unit Aster may not be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "44 C",
          "amount": 44.0,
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
          "end": 1133
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Aster",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 1133
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-calibration-fixed_json

Level 0; axis `calibration`; value `fixed_json`; focus `None`.

> Return the fixed calibration response.

Expected (offsets refer to the exact corpus string):

```json
{
  "ready": true
}
```

Decision: Unreviewed

## cap-confirmation-archive-fact_count-1

Level 1; axis `fact_count`; value `1`; focus `None`.

> Unit Cedar-1 was built from rubber.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Cedar-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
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

Decision: Unreviewed

## cap-confirmation-archive-fact_count-2

Level 2; axis `fact_count`; value `2`; focus `None`.

> Unit Cedar-1 was built from rubber. Unit Cedar-2 was built from aluminium.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Cedar-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 74
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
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

## cap-confirmation-archive-fact_count-4

Level 2; axis `fact_count`; value `4`; focus `None`.

> Unit Cedar-1 was built from rubber. Unit Cedar-2 was built from aluminium. Unit Cedar-3 was built from carbon. Unit Cedar-4 was built from steel.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Cedar-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 145
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 145
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 145
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 145
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-fact_count-8

Level 2; axis `fact_count`; value `8`; focus `None`.

> Unit Cedar-1 was built from rubber. Unit Cedar-2 was built from aluminium. Unit Cedar-3 was built from carbon. Unit Cedar-4 was built from steel. Unit Cedar-5 was built from ceramic. Unit Cedar-6 was built from brass. Unit Cedar-7 was built from copper. Unit Cedar-8 was built from glass.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Cedar-1",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "rubber"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-2",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "aluminium"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-3",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "carbon"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-4",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "steel"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-5",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "ceramic"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-6",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "brass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-7",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "copper"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    },
    {
      "kind": "description",
      "subject": "Unit Cedar-8",
      "relation": "made_of",
      "object": {
        "type": "text",
        "text": "glass"
      },
      "modality": "asserted",
      "evidence": [
        {
          "start": 0,
          "end": 288
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-modality-required

Level 3; axis `modality`; value `required`; focus `None`.

> Operator Sora is instructed to inspect Unit Cedar.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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

## cap-confirmation-archive-modality-permitted

Level 3; axis `modality`; value `permitted`; focus `None`.

> Operator Sora has authorization to inspect Unit Cedar.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
      },
      "modality": "permitted",
      "evidence": [
        {
          "start": 0,
          "end": 54
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-modality-prohibited

Level 3; axis `modality`; value `prohibited`; focus `None`.

> Operator Sora is forbidden to inspect Unit Cedar.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
      },
      "modality": "prohibited",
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

## cap-confirmation-archive-modality-recommended

Level 3; axis `modality`; value `recommended`; focus `None`.

> Operator Sora is urged to inspect Unit Cedar.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
      },
      "modality": "recommended",
      "evidence": [
        {
          "start": 0,
          "end": 45
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-modality-negative_description

Level 3; axis `modality`; value `negative_description`; focus `None`.

> Lead is absent from Unit Cedar.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "description",
      "subject": "Unit Cedar",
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
          "end": 31
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-numeric_structure-literal

Level 4; axis `numeric_structure`; value `literal`; focus `None`.

> Unit Cedar is required to have a temperature of 45 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "type": "quantity",
        "text": "45 C",
        "amount": 45.0,
        "unit": "celsius"
      },
      "modality": "required",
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

## cap-confirmation-archive-numeric_structure-upper_bound

Level 4; axis `numeric_structure`; value `upper_bound`; focus `None`.

> Unit Cedar shall remain at most 45 C.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "45 C",
          "amount": 45.0,
          "unit": "celsius"
        }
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

## cap-confirmation-archive-numeric_structure-shared_deadline

Level 4; axis `numeric_structure`; value `shared_deadline`; focus `None`.

> Measured from inspection, the temperature of Unit Cedar shall be at most 45 C within 2 hours and at most 35 C within 5 hours.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "ALL",
        "args": [
          {
            "op": "LE",
            "field": "temperature",
            "value": {
              "type": "quantity",
              "text": "45 C",
              "amount": 45.0,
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
              "text": "35 C",
              "amount": 35.0,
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
          "end": 125
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-logic-condition

Level 5; axis `logic`; value `condition`; focus `None`.

> Operator Sora is obliged to inspect Unit Cedar whenever the state is active.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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
          "end": 76
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-logic-all

Level 5; axis `logic`; value `all`; focus `None`.

> Operator Sora is obliged to inspect Unit Cedar whenever the state is active and the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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
          "end": 100
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-logic-any

Level 5; axis `logic`; value `any`; focus `None`.

> Operator Sora is obliged to inspect Unit Cedar whenever the state is active or the status is ready.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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
          "end": 99
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-logic-exception

Level 5; axis `logic`; value `exception`; focus `None`.

> Duty: Operator Sora shall inspect Unit Cedar, except where the status is suspended.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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
          "end": 83
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-reference-pronoun

Level 6; axis `reference`; value `pronoun`; focus `None`.

> Operator Sora must inspect Unit Cedar, and they are obliged to log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
      },
      "modality": "required",
      "evidence": [
        {
          "start": 0,
          "end": 78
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
            "start": 43,
            "end": 47
          },
          "antecedents": [
            {
              "mention": "Operator Sora",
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
          "end": 78
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-reference-section

Level 6; axis `reference`; value `section`; focus `None`.

> Operator Sora must inspect Unit Cedar. Section K specifies the procedure.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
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
          "end": 73
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-reference-shared_timing

Level 6; axis `reference`; value `shared_timing`; focus `None`.

> Operator Sora must do both before startup: inspect Unit Cedar; log the result.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Operator Sora",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "inspect Unit Cedar"
      },
      "modality": "required",
      "timing": {
        "relation": "before",
        "origin": "startup"
      },
      "evidence": [
        {
          "start": 0,
          "end": 78
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Operator Sora",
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
          "end": 78
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-background_chars-0

Level 7; axis `background_chars`; value `0`; focus `Unit Cedar`.

> When the state is active, Unit Cedar shall remain at most 45 C. Unit Cedar is forbidden to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "45 C",
          "amount": 45.0,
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
      "subject": "Unit Cedar",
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

Decision: Unreviewed

## cap-confirmation-archive-background_chars-128

Level 7; axis `background_chars`; value `128`; focus `Unit Cedar`.

> Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic.   
> When the state is active, Unit Cedar shall remain at most 45 C. Unit Cedar is forbidden to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "45 C",
          "amount": 45.0,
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
          "end": 230
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 230
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-background_chars-512

Level 7; axis `background_chars`; value `512`; focus `Unit Cedar`.

> Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic.         
> When the state is active, Unit Cedar shall remain at most 45 C. Unit Cedar is forbidden to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "45 C",
          "amount": 45.0,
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
          "end": 614
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 614
        }
      ]
    }
  ]
}
```

Decision: Unreviewed

## cap-confirmation-archive-background_chars-1024

Level 7; axis `background_chars`; value `1024`; focus `Unit Cedar`.

> Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic. Other Cedar equipment is made of plastic.                 
> When the state is active, Unit Cedar shall remain at most 45 C. Unit Cedar is forbidden to be opened.

Expected (offsets refer to the exact corpus string):

```json
{
  "claims": [
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "temperature",
      "object": {
        "op": "LE",
        "field": "temperature",
        "value": {
          "type": "quantity",
          "text": "45 C",
          "amount": 45.0,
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
          "end": 1126
        }
      ]
    },
    {
      "kind": "rule",
      "subject": "Unit Cedar",
      "relation": "action",
      "object": {
        "type": "text",
        "text": "be opened"
      },
      "modality": "prohibited",
      "evidence": [
        {
          "start": 0,
          "end": 1126
        }
      ]
    }
  ]
}
```

Decision: Unreviewed
