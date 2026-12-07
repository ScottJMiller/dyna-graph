"""Bounded qualified-claim candidates, independent of models, nodes and storage.

These contracts describe source assertions. Validating them neither admits them
into memory nor establishes their truth or applicability to an actual situation.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
    """Reject coercions, unknown fields and nonfinite quantities."""

    model_config = ConfigDict(strict=True, extra='forbid', allow_inf_nan=False)


class Span(Contract):
    """Zero-based Unicode offsets in the supplied message, never PDF bytes."""

    start: int = Field(ge=0)
    end: int = Field(gt=0)

    @model_validator(mode='after')
    def ordered(self):
        if self.end <= self.start:
            raise ValueError('evidence span must be nonempty')
        return self


class Value(Contract):
    """A literal mention or an explicitly sourced numeric quantity."""

    type: Literal['entity', 'text', 'quantity']
    text: str = Field(min_length=1, max_length=512)
    amount: float | None = None
    unit: str | None = Field(default=None, max_length=64)
    reference: str | None = Field(default=None, max_length=256)
    binding: str | None = Field(default=None, pattern=r'^[a-z][a-z0-9_]{0,63}$')

    @model_validator(mode='after')
    def shape(self):
        if not self.text.strip():
            raise ValueError('value text must be nonblank')
        if self.type == 'quantity':
            if self.binding is not None:
                raise ValueError('quantity values cannot use entity/coreference bindings')
            if self.amount is None or not self.unit or not self.unit.strip():
                raise ValueError('quantity needs amount, unit and source text')
        elif self.amount is not None or self.unit is not None or self.reference is not None:
            raise ValueError('only quantities have numeric attributes')
        return self


class Reference(Contract):
    """Source-written reference attached to its owner; no model-generated targets."""

    relation: Literal['specified_by', 'refers_to']
    text: str = Field(min_length=1, max_length=128)


class Timing(Contract):
    """A deadline or sequence with its explicit, source-written reference event."""

    relation: Literal['within', 'before', 'after', 'until', 'during']
    origin: str = Field(min_length=1, max_length=256)
    limit: Value | None = None

    @model_validator(mode='after')
    def deadline(self):
        if self.relation == 'within' and (self.limit is None or self.limit.type != 'quantity'):
            raise ValueError('within needs a numeric deadline and an origin')
        if self.relation != 'within' and self.limit is not None:
            raise ValueError('only within takes a deadline quantity')
        return self


class Expression(Contract):
    """An ordered comparison or explicit bounded ALL/ANY/NOT expression."""

    op: Literal['ALL', 'ANY', 'NOT', 'EQ', 'NE', 'LE', 'GE']
    field: str | None = Field(default=None, max_length=64)
    binding: str | None = Field(default=None, pattern=r'^[a-z][a-z0-9_]{0,63}$')
    value: Value | None = None
    args: list['Expression'] = Field(default_factory=list, max_length=16)
    references: list[Reference] = Field(default_factory=list, max_length=8)
    timing: Timing | None = None

    @model_validator(mode='after')
    def shape(self):
        if self.op in ('ALL', 'ANY', 'NOT'):
            if self.field is not None or self.binding is not None or self.value is not None or not self.args:
                raise ValueError('groups need children and cannot have atom fields')
            if self.op == 'NOT' and len(self.args) != 1:
                raise ValueError('NOT needs exactly one child')
        elif not self.field or self.value is None or self.args:
            raise ValueError('atoms need field/value and cannot have children')
        elif self.op in ('LE', 'GE') and self.value.type != 'quantity':
            raise ValueError('ordered comparisons need typed quantities')
        return self


class ExceptionRule(Contract):
    """A disapplication condition is not an authorization of another action."""

    when: Expression
    effect: Literal['disapply']


class Applicability(Contract):
    """Source-written applicability; absent information remains unknown."""

    jurisdiction: str | None = Field(default=None, max_length=256)
    valid_from: str | None = Field(default=None, max_length=128)
    valid_until: str | None = Field(default=None, max_length=128)


class Antecedent(Contract):
    """An exact source quote supporting an explicitly proposed coreference link."""

    mention: str = Field(min_length=1, max_length=512)
    evidence: Span

    @model_validator(mode='after')
    def nonblank(self):
        if not self.mention.strip():
            raise ValueError('antecedent mention must be nonblank')
        return self


class RoleBinding(Contract):
    """Give an abstract local role its source-written mention and evidence."""

    role: str = Field(pattern=r'^[a-z][a-z0-9_]{0,63}$')
    mention: str = Field(min_length=1, max_length=256)
    evidence: Span
    antecedents: list[Antecedent] = Field(default_factory=list, max_length=8)


class Claim(Contract):
    """One qualified candidate; source identity and admission are assigned elsewhere."""

    kind: Literal['description', 'observation', 'rule']
    subject: str = Field(min_length=1, max_length=256)
    subject_binding: str | None = Field(default=None, pattern=r'^[a-z][a-z0-9_]{0,63}$')
    subject_attribute: str | None = Field(default=None, min_length=1, max_length=128)
    relation: str = Field(pattern=r'^[a-z][a-z0-9_]{0,63}$')
    object: Value | Expression
    modality: Literal['asserted', 'required', 'permitted', 'prohibited', 'recommended']
    polarity: Literal['positive', 'negative'] = 'positive'
    scope: Expression | None = None
    requires: Expression | None = None
    exceptions: list[ExceptionRule] = Field(default_factory=list, max_length=8)
    timing: Timing | None = None
    attribution: str | None = Field(default=None, max_length=256)
    applicability: Applicability = Field(default_factory=Applicability)
    bindings: list[RoleBinding] = Field(default_factory=list, max_length=8)
    references: list[Reference] = Field(default_factory=list, max_length=8)
    evidence: list[Span] = Field(min_length=1, max_length=8)

    @model_validator(mode='after')
    def modality_matches_kind(self):
        if not self.subject.strip():
            raise ValueError('subject must be nonblank')
        if self.subject_attribute is not None and not self.subject_attribute.strip():
            raise ValueError('subject attribute must be nonblank')
        if any(not binding.mention.strip() for binding in self.bindings):
            raise ValueError('binding mention must be nonblank')
        if self.subject_attribute is not None and self.subject_binding is None:
            raise ValueError('subject attribute needs an explicit subject binding')
        if self.kind == 'rule':
            if self.modality == 'asserted' or self.polarity != 'positive':
                raise ValueError('rules use modality rather than double-negated polarity')
        elif self.modality != 'asserted':
            raise ValueError('descriptions/observations use asserted modality')
        if len({binding.role for binding in self.bindings}) != len(self.bindings):
            raise ValueError('role names must be unique within the claim')
        return self


class Unresolved(Contract):
    """Retain a source fragment that cannot be represented without unsupported guesses."""

    evidence: Span
    reason: Literal['ambiguous', 'unsupported', 'unmapped', 'unspecified']
    detail: str = Field(min_length=1, max_length=256)


class Candidates(Contract):
    """A complete response with explicit unresolved fragments, not silent deletion."""

    claims: list[Claim] = Field(max_length=16)
    unresolved: list[Unresolved] = Field(default_factory=list, max_length=16)
