"""Validate bounded candidates, preserve raw evidence and bind reference owners.

Vocabulary matching and grounding are mechanical checks, not semantic truth,
admission, reference-target resolution or a general compliance reasoner.
"""

from collections import Counter
from dataclasses import dataclass
import copy
import hashlib
import json
import re

from src.models.claims import Candidates, Claim, Expression, Value

MAX_RESPONSE_CHARS = 65536
MAX_JSON_DEPTH = 48
MAX_EXPRESSION_DEPTH = 8
MAX_EXPRESSION_NODES = 128


class ClaimValidationError(ValueError):
    """A candidate response has invalid syntax, shape, evidence or resource usage."""


@dataclass(frozen=True)
class Validation:
    """Keep every syntactic candidate; unmapped terms stay explicit and untrusted."""

    candidates: Candidates
    issues: tuple[dict, ...]
    records: tuple[dict, ...]


def read_json(text):
    """Reject duplicate keys, nonfinite numbers and deep/oversized JSON before modeling."""
    if not isinstance(text, str) or len(text) > MAX_RESPONSE_CHARS:
        raise ClaimValidationError('response size limit exceeded')
    depth, quoted, escaped = 0, False, False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == '\\':
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in '[{':
            depth += 1
            if depth > MAX_JSON_DEPTH:
                raise ClaimValidationError('JSON nesting limit exceeded')
        elif char in ']}':
            depth -= 1
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ClaimValidationError('duplicate JSON key')
            result[key] = value
        return result
    def nonfinite(_value):
        raise ClaimValidationError('nonfinite JSON constant')
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)
    except (ValueError, RecursionError) as exc:
        raise ClaimValidationError(str(exc)) from None


def normalized(text):
    """Normalize only case and whitespace; do not infer semantic equivalence."""
    return ' '.join(text.split()).casefold()


def canonical(value):
    """Ignore local IDs/evidence offsets and reorder commutative groups only.

    Nested references remain on their exact owner. No flattening, negation
    rewrites, unit conversions, duplicate removal or fuzzy paraphrase matching.
    """
    if hasattr(value, 'model_dump'):
        value = value.model_dump(mode='json')
    if isinstance(value, dict):
        if 'bindings' in value and 'subject' in value and 'relation' in value:
            # Binding names are local identifiers; compare referents and links,
            # not whether different models chose the same snake_case spelling.
            value = copy.deepcopy(value)
            ordered = sorted(value['bindings'], key=lambda item: key_for(canonical(
                {key: part for key, part in item.items() if key != 'role'})))
            names = {item['role']: f'b{i + 1}' for i, item in enumerate(ordered)}
            def rename(item):
                if isinstance(item, dict):
                    for key, part in item.items():
                        if key in ('role', 'binding', 'subject_binding') and isinstance(part, str):
                            item[key] = names.get(part, part)
                        else:
                            rename(part)
                elif isinstance(item, list):
                    for part in item:
                        rename(part)
            value['bindings'] = ordered
            rename(value)
        result = {key: canonical(item) for key, item in value.items()
                  if key not in ('evidence', 'node_id')}
        if result.get('op') in ('all', 'any'):
            result['args'] = sorted(result['args'], key=key_for)
        if 'antecedents' in result:
            result['antecedents'] = sorted(result['antecedents'], key=key_for)
        if 'references' in result:
            result['references'] = sorted(result['references'], key=key_for)
        return result
    if isinstance(value, list):
        return [canonical(item) for item in value]
    return normalized(value) if isinstance(value, str) else value


def key_for(value):
    """Return deterministic structural identity, not a proof of semantic equivalence."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


def fingerprint(claim):
    """Distinguish conditions, modality, reference attachment and time origins."""
    return hashlib.sha256(key_for(canonical(claim)).encode()).hexdigest()


def validate_response(text, source, vocabulary, *, source_context=None):
    """Ground candidates in their own evidence and enrich verified reference mentions.

    source_context is supplied by the caller, never read from model JSON. It may
    identify a document/version; target passages always remain unresolved here.
    """
    if not isinstance(source, str) or not source.strip() or len(source) > 2000:
        raise ClaimValidationError('source must contain 1–2000 characters')
    candidates = Candidates.model_validate(read_json(text))
    issues, records = [], []
    for index, claim in enumerate(candidates.claims):
        fragments = []
        for span in claim.evidence:
            if span.end > len(source):
                raise ClaimValidationError('claim evidence is outside source')
            fragments.append(source[span.start:span.end])
        evidence = normalized(' '.join(fragments))
        def grounded(mention):
            if not any(re.search(r'(?<!\w)' + re.escape(normalized(mention)) + r'(?!\w)', normalized(fragment)) for fragment in fragments):
                raise ClaimValidationError('claim content is absent from its evidence')
        grounded(claim.subject)
        if claim.subject_attribute is not None:
            grounded(claim.subject_attribute)
            if normalized(claim.subject_attribute) not in normalized(claim.subject):
                raise ClaimValidationError('subject attribute is not part of the source subject')
        for value in (claim.attribution, *claim.applicability.model_dump().values()):
            if value is not None:
                grounded(value)
        for binding in claim.bindings:
            if binding.evidence.end > len(source) or normalized(binding.mention) not in normalized(source[binding.evidence.start:binding.evidence.end]):
                raise ClaimValidationError('role binding evidence does not support its mention')
            grounded(binding.mention)
            for antecedent in binding.antecedents:
                span = antecedent.evidence
                if (span.end > len(source)
                        or normalized(source[span.start:span.end]) != normalized(antecedent.mention)
                        or not any(owner.start <= span.start and span.end <= owner.end for owner in claim.evidence)):
                    raise ClaimValidationError('antecedent must quote an exact span inside claim evidence')
                grounded(antecedent.mention)
        binding_map = {item.role: item for item in claim.bindings}
        def coreference(name):
            if name not in binding_map or not binding_map[name].antecedents:
                raise ClaimValidationError('coreference needs a declared role and quoted antecedents')
        if claim.subject_binding is not None:
            coreference(claim.subject_binding)
        record = claim.model_dump(mode='json')
        sequence = 0
        nodes = 0
        def visit(value, depth=0):
            nonlocal sequence, nodes
            if isinstance(value, dict):
                if 'op' in value and 'args' in value:
                    nodes += 1
                    if depth > MAX_EXPRESSION_DEPTH or nodes > MAX_EXPRESSION_NODES:
                        raise ClaimValidationError('expression resource limit exceeded')
                    sequence += 1
                    value['node_id'] = f'c{index + 1}n{sequence}'
                    binding = value.get('binding')
                    if binding is not None and binding not in {item.role for item in claim.bindings}:
                        raise ClaimValidationError('expression refers to an unbound role')
                    field = value['field']
                    if field in vocabulary.get('bound_fields', []) and binding is None:
                        issues.append(dict(claim=index, kind='unbound_field', term=field))
                    if field is not None and field not in vocabulary['fields']:
                        issues.append(dict(claim=index, kind='unmapped_field', term=field))
                    for child in value['args']:
                        visit(child, depth + 1)
                if value.get('type') in ('text', 'entity', 'quantity'):
                    grounded(value['text'])
                    if value.get('binding') is not None:
                        coreference(value['binding'])
                    if value.get('reference') is not None:
                        grounded(value['reference'])
                    if value['type'] == 'quantity':
                        unit = value['unit']
                        if unit not in vocabulary['units']:
                            issues.append(dict(claim=index, kind='unmapped_unit', term=unit))
                        else:
                            lexeme = normalized(value['text'])
                            for word, number in vocabulary['number_words'].items():
                                lexeme = re.sub(r'\b' + re.escape(word) + r'\b', str(number), lexeme)
                            lexeme = re.sub(r'(?<=\d),(?=\d)', '', lexeme)
                            pattern = r'(?<![\w.])(-?\d+(?:\.\d+)?)[\s-]*(?:' + '|'.join(
                                re.escape(normalized(alias)) for alias in vocabulary['units'][unit]) + r')(?!\w)'
                            supported = [float(match.group(1)) for match in re.finditer(pattern, lexeme)]
                            if value['amount'] not in supported:
                                raise ClaimValidationError('quantity amount/unit pair is not supported by its source lexeme')
                if 'origin' in value and 'limit' in value:
                    grounded(value['origin'])
                for ref in value.get('references', []):
                    grounded(ref['text'])
                    prefixes = () if source_context is None else source_context.get('local_reference_prefixes', ())
                    same_document = any(ref['text'].startswith(prefix) for prefix in prefixes)
                    ref['target'] = dict(document_id=source_context.get('document_id') if same_document else None,
                                         edition=source_context.get('edition') if same_document else None,
                                         section=ref['text'], passage_id=None)
                    ref['resolution'] = 'unresolved'
                for key, item in list(value.items()):
                    if key not in ('args', 'references', 'target', 'node_id'):
                        visit(item, depth)
            elif isinstance(value, list):
                for item in value:
                    visit(item, depth)
        visit(record)
        if claim.relation not in vocabulary['relations']:
            issues.append(dict(claim=index, kind='unmapped_relation', term=claim.relation))
        records.append(dict(candidate=record, validation='unresolved' if any(issue['claim'] == index for issue in issues) else 'validated',
                            evidence=[dict(start=span.start, end=span.end, quote=source[span.start:span.end]) for span in claim.evidence]))
    for item in candidates.unresolved:
        if item.evidence.end > len(source):
            raise ClaimValidationError('unresolved evidence is outside source')
    return Validation(candidates, tuple(issues), tuple(records))


def structural_scores(expected, predicted):
    """Report complete-claim identity plus diagnostic component agreement.

    Grounding must be checked separately. Components can agree while attachment
    across claims is wrong; whole-claim fidelity is the decisive metric.
    """
    def counts(items, component=None):
        result = Counter()
        for claim in items:
            value = canonical(claim)
            key = value if component is None else dict(subject=value['subject'], relation=value['relation'], component=value[component])
            result[key_for(key)] += 1
        return result
    def compare(gold, actual):
        tp = sum((gold & actual).values())
        fp, fn = sum(actual.values()) - tp, sum(gold.values()) - tp
        return dict(tp=tp, fp=fp, fn=fn,
                    precision=None if tp + fp == 0 else tp / (tp + fp),
                    recall=None if tp + fn == 0 else tp / (tp + fn),
                    f1=None if 2 * tp + fp + fn == 0 else 2 * tp / (2 * tp + fp + fn))
    result = compare(counts(expected), counts(predicted))
    result['components'] = {name: compare(counts(expected, name), counts(predicted, name))
                            for name in ('subject_binding', 'subject_attribute', 'object', 'kind', 'modality', 'polarity', 'scope', 'requires', 'exceptions',
                                         'timing', 'attribution', 'applicability', 'bindings', 'references')}
    result['exact'] = result['fp'] == 0 and result['fn'] == 0
    return result
