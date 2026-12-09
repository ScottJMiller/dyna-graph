"""Lossless compact claim records with three strict serialization adapters.

Wire IDs are local references, never graph identities. Reassembly does not infer
missing qualifiers, repair names, or relax the existing canonical validator.
"""
import json
import math
import re

from benchmarks.extraction.guided_extraction import resolve_evidence
from src.extraction.claim_parser import ClaimValidationError, read_json, validate_response
from src.models.claims import Candidates

PROTOCOL = 'compact-records-v1'
YAML_VERSION = '6.0.4'
MAX_RECORDS = 256
MAX_EXPANDED_NODES = 4096
MAX_BYTES = 65536
FORMATS = ('json', 'yaml', 'lines', 'json_schema')
FIELDS = {
    'CLAIM': ('id', 'kind', 'subject', 'relation', 'object', 'modality', 'polarity'),
    'TEXT': ('id', 'text'), 'ENTITY': ('id', 'text'),
    'QUANTITY': ('id', 'text', 'amount', 'unit'),
    'ATOM': ('id', 'op', 'field', 'value'), 'GROUP': ('id', 'op', 'args'),
    'LINK': ('owner', 'slot', 'target'), 'EXCEPTION': ('owner', 'when'),
    'TIMING': ('owner', 'relation', 'origin', 'limit'),
    'EVIDENCE': ('owner', 'quote'), 'REFERENCE': ('owner', 'relation', 'text'),
    'BINDING': ('id', 'owner', 'mention'), 'ANTECEDENT': ('id', 'owner', 'mention'),
    'ATTRIBUTION': ('owner', 'text'), 'APPLICABILITY': ('owner', 'field', 'text'),
    'SUBJECT_ATTRIBUTE': ('owner', 'text'), 'MEASUREMENT_REFERENCE': ('owner', 'text'),
    'UNRESOLVED': ('id', 'reason', 'detail'),
}
ID = re.compile(r'^[a-z][a-z0-9_]{0,31}$')


def yaml_runtime():
    """Load only the optional benchmark dependency, with its reviewed version."""
    try:
        import yaml
    except ImportError as exc:
        raise RuntimeError('install benchmarks/extraction/requirements-formats.txt') from exc
    if yaml.__version__ != YAML_VERSION:
        raise RuntimeError('YAML runtime differs from the pinned benchmark dependency')
    return yaml


def records(value):
    """Validate the common wire structure, including duplicate-free scalar fields."""
    if not isinstance(value, dict) or set(value) != {'records'} or type(value['records']) is not list:
        raise ClaimValidationError('output must contain only records: a list of record objects')
    if len(value['records']) > MAX_RECORDS:
        raise ClaimValidationError('record count exceeded')
    result = []
    for row in value['records']:
        if not isinstance(row, dict) or type(row.get('type')) is not str or row.get('type') not in FIELDS:
            raise ClaimValidationError('unknown record type')
        if set(row) != {'type', *FIELDS[row['type']]}:
            raise ClaimValidationError('record fields differ from its declared type')
        row = dict(row)
        if row['type'] == 'QUANTITY' and type(row['amount']) in (int, float):
            row['amount'] = str(row['amount'])
        if any(type(v) is not str or len(v) > 2000 or '\x00' in v or any(0xD800 <= ord(c) <= 0xDFFF for c in v) for v in row.values()):
            raise ClaimValidationError('record values must be bounded Unicode strings')
        result.append(row)
    return result


def escape(value):
    """Keep every delimited record on one physical line without changing literals."""
    return value.replace('\\', '\\\\').replace('|', '\\|').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')


def split_line(line):
    """Decode only the five documented escapes; never guess missing delimiters."""
    fields, value, index = [], [], 0
    mapping = {'\\': '\\', '|': '|', 'n': '\n', 'r': '\r', 't': '\t'}
    while index < len(line):
        char = line[index]
        if char == '|':
            fields.append(''.join(value)); value = []
        elif char == '\\':
            index += 1
            if index >= len(line) or line[index] not in mapping:
                raise ClaimValidationError('unknown or unfinished line escape')
            value.append(mapping[line[index]])
        else:
            value.append(char)
        index += 1
    return fields + [''.join(value)]


def parse(text, wire_format):
    """Parse exact formats with no fences, aliases, implicit typing or repair."""
    if wire_format not in FORMATS:
        raise ValueError('unknown response format')
    if not isinstance(text, str) or len(text.encode('utf-8', errors='surrogatepass')) > MAX_BYTES or '\x00' in text:
        raise ClaimValidationError('wire response size/character limit exceeded')
    if wire_format in ('json', 'json_schema'):
        return records(read_json(text))
    if wire_format == 'lines':
        if text.strip() == 'EMPTY':
            return []
        text = text.replace('\r\n', '\n')
        rows = []
        for line in text.removesuffix('\n').split('\n'):
            if not line:
                raise ClaimValidationError('empty delimited row')
            if '\t' in line or '\r' in line:
                raise ClaimValidationError('escape literal tabs and carriage returns in delimited fields')
            parts = split_line(line)
            if parts[0] not in FIELDS or len(parts) != len(FIELDS[parts[0]]) + 1:
                raise ClaimValidationError('delimited record type/field count differs')
            rows.append(dict(type=parts[0], **dict(zip(FIELDS[parts[0]], parts[1:]))))
        if not rows:
            raise ClaimValidationError('use EMPTY for an explicit empty response')
        return records({'records': rows})
    yaml = yaml_runtime()
    try:
        depth = documents = count = 0
        for event in yaml.parse(text, Loader=yaml.BaseLoader):
            count += 1
            if count > MAX_RECORDS * 24 + 20 or isinstance(event, yaml.AliasEvent) or getattr(event, 'anchor', None) or getattr(event, 'tag', None):
                raise ClaimValidationError('YAML aliases/tags/anchors or event limit')
            if isinstance(event, yaml.DocumentStartEvent):
                documents += 1
                if documents > 1 or event.version or event.tags:
                    raise ClaimValidationError('one YAML document without directives required')
            if isinstance(event, (yaml.SequenceStartEvent, yaml.MappingStartEvent)):
                depth += 1
                if depth > 3:
                    raise ClaimValidationError('YAML nesting exceeds record layout')
            elif isinstance(event, (yaml.SequenceEndEvent, yaml.MappingEndEvent)):
                depth -= 1
        node = yaml.compose(text, Loader=yaml.BaseLoader)
        def convert(item):
            if isinstance(item, yaml.ScalarNode):
                return item.value
            if isinstance(item, yaml.SequenceNode):
                return [convert(v) for v in item.value]
            if not isinstance(item, yaml.MappingNode):
                raise ClaimValidationError('YAML record layout required')
            result = {}
            for key, value in item.value:
                key = convert(key)
                if not isinstance(key, str) or key in result:
                    raise ClaimValidationError('duplicate or non-scalar YAML key')
                result[key] = convert(value)
            return result
        return records(convert(node))
    except yaml.YAMLError as exc:
        raise ClaimValidationError('invalid YAML syntax') from exc


def render(rows, wire_format):
    """Serialize the identical record payload; examples/tests never supply model answers."""
    rows = records({'records': rows})
    if wire_format in ('json', 'json_schema'):
        return json.dumps({'records': rows}, ensure_ascii=False, separators=(',', ':'))
    if wire_format == 'lines':
        return '\n'.join('|'.join(escape(v) for v in [row['type'], *(row[k] for k in FIELDS[row['type']])]) for row in rows) if rows else 'EMPTY'
    if wire_format != 'yaml':
        raise ValueError('unknown response format')
    return yaml_runtime().safe_dump({'records': rows}, allow_unicode=True, sort_keys=False)


def schema(vocabulary):
    """A nonrecursive record grammar; only the JSON-schema diagnostic uses this natively."""
    alternatives = []
    for tag, fields in FIELDS.items():
        properties = {key: {'type': 'string', 'maxLength': 2000} for key in fields}
        properties['type'] = {'const': tag}
        for key in ('id', 'owner'):
            if key in properties:
                properties[key] = {'type': 'string', 'pattern': ID.pattern}
        if tag == 'CLAIM':
            for key, values in [('kind', ['description', 'observation', 'rule']), ('relation', vocabulary['relations']),
                                ('modality', ['asserted', 'required', 'permitted', 'prohibited', 'recommended']), ('polarity', ['positive', 'negative'])]:
                properties[key] = {'type': 'string', 'enum': values}
        if tag == 'ATOM':
            properties['field'] = {'type': 'string', 'enum': vocabulary['fields']}
            properties['op'] = {'type': 'string', 'enum': ['EQ', 'NE', 'LE', 'GE']}
        if tag == 'GROUP':
            properties['op'] = {'type': 'string', 'enum': ['ALL', 'ANY', 'NOT']}
        if tag == 'QUANTITY':
            properties['unit'] = {'type': 'string', 'enum': list(vocabulary['units'])}
            properties['amount'] = {'anyOf': [{'type': 'string', 'maxLength': 64}, {'type': 'number'}]}
        alternatives.append(dict(type='object', properties=properties, required=['type', *fields], additionalProperties=False))
    return dict(type='object', properties={'records': dict(type='array', maxItems=MAX_RECORDS, items={'anyOf': alternatives})},
                required=['records'], additionalProperties=False)


def decode(rows, source, vocabulary, *, source_context=None):
    """Resolve local links, preserve every owned modifier, then use canonical validation."""
    rows = records({'records': rows})
    definitions, modifiers, used, visiting = {}, {}, set(), set()
    expanded = 0
    for index, row in enumerate(rows):
        key = row.get('id')
        if key is not None:
            if not ID.fullmatch(key) or key in definitions:
                raise ClaimValidationError('invalid or duplicate local record ID')
            definitions[key] = (index, row)
        else:
            owner = row['owner']
            if not ID.fullmatch(owner):
                raise ClaimValidationError('invalid owner ID')
            modifiers.setdefault(owner, []).append((index, row))

    def build(key, allowed, depth=0):
        nonlocal expanded
        expanded += 1
        if expanded > MAX_EXPANDED_NODES:
            raise ClaimValidationError('expanded node budget exceeded')
        if key not in definitions or key in visiting or depth > 32:
            raise ClaimValidationError('dangling/cyclic/deep record reference')
        index, row = definitions[key]
        tag = row['type']
        if tag not in allowed:
            raise ClaimValidationError('referenced record has the wrong type')
        used.add(index); visiting.add(key)
        if tag == 'CLAIM':
            result = dict(kind=row['kind'], subject=row['subject'], relation=row['relation'],
                object=build(row['object'], {'TEXT', 'ENTITY', 'QUANTITY', 'ATOM', 'GROUP'}, depth + 1),
                modality=row['modality'], polarity=row['polarity'], evidence=[])
        elif tag in ('TEXT', 'ENTITY', 'QUANTITY'):
            result = dict(type=tag.lower(), text=row['text'])
            if tag == 'QUANTITY':
                try:
                    amount = float(row['amount'])
                except ValueError as exc:
                    raise ClaimValidationError('quantity amount must be numeric') from exc
                if not math.isfinite(amount):
                    raise ClaimValidationError('quantity amount must be finite')
                result.update(amount=amount, unit=row['unit'])
        elif tag == 'ATOM':
            result = dict(op=row['op'], field=row['field'], value=build(row['value'], {'TEXT', 'ENTITY', 'QUANTITY'}, depth + 1))
        elif tag == 'GROUP':
            result = dict(op=row['op'], args=[build(v, {'ATOM', 'GROUP'}, depth + 1) for v in row['args'].split(',')])
        elif tag == 'BINDING':
            result = dict(role=key, mention=row['mention'], evidence=None, antecedents=[])
        elif tag == 'ANTECEDENT':
            result = dict(mention=row['mention'], evidence=None)
        else:
            result = dict(reason=row['reason'], detail=row['detail'], evidence=None)
        for child_key, (_, child) in definitions.items():
            if child.get('owner') != key:
                continue
            expected = 'BINDING' if tag == 'CLAIM' else 'ANTECEDENT' if tag == 'BINDING' else None
            if child['type'] != expected:
                raise ClaimValidationError('invalid owned record type')
            result.setdefault('bindings' if tag == 'CLAIM' else 'antecedents', []).append(build(child_key, {expected}, depth + 1))
        assigned = set()
        for mod_index, mod in modifiers.get(key, []):
            used.add(mod_index); mt = mod['type']
            slot = mod.get('slot') if mt == 'LINK' else mt
            repeatable = mt in ('EVIDENCE', 'REFERENCE', 'EXCEPTION') or mt == 'APPLICABILITY'
            marker = (slot, mod.get('field')) if mt == 'APPLICABILITY' else slot
            if marker in assigned and not repeatable:
                raise ClaimValidationError('duplicate singleton modifier')
            if mt == 'APPLICABILITY' and marker in assigned:
                raise ClaimValidationError('duplicate applicability field')
            assigned.add(marker)
            if mt == 'EVIDENCE' and tag in ('CLAIM', 'BINDING', 'ANTECEDENT', 'UNRESOLVED'):
                value = {'quote': mod['quote']}
                if tag == 'CLAIM': result['evidence'].append(value)
                elif result['evidence'] is None: result['evidence'] = value
                else: raise ClaimValidationError('multiple singleton evidence records')
            elif mt == 'LINK':
                if slot in ('scope', 'requires') and tag == 'CLAIM':
                    result[slot] = build(mod['target'], {'ATOM', 'GROUP'}, depth + 1)
                elif slot in ('subject_binding', 'binding') and (tag == 'CLAIM' and slot == 'subject_binding' or tag in ('TEXT', 'ENTITY', 'ATOM') and slot == 'binding'):
                    build(mod['target'], {'BINDING'}, depth + 1)
                    result[slot] = mod['target']
                else: raise ClaimValidationError('invalid link owner/slot')
            elif mt == 'EXCEPTION' and tag == 'CLAIM':
                result.setdefault('exceptions', []).append(dict(when=build(mod['when'], {'ATOM', 'GROUP'}, depth + 1), effect='disapply'))
            elif mt == 'TIMING' and tag in ('CLAIM', 'ATOM', 'GROUP'):
                result['timing'] = dict(relation=mod['relation'], origin=mod['origin'])
                if mod['limit']: result['timing']['limit'] = build(mod['limit'], {'QUANTITY'}, depth + 1)
            elif mt == 'REFERENCE' and tag in ('CLAIM', 'ATOM', 'GROUP'):
                result.setdefault('references', []).append(dict(relation=mod['relation'], text=mod['text']))
            elif mt == 'ATTRIBUTION' and tag == 'CLAIM': result['attribution'] = mod['text']
            elif mt == 'SUBJECT_ATTRIBUTE' and tag == 'CLAIM': result['subject_attribute'] = mod['text']
            elif mt == 'APPLICABILITY' and tag == 'CLAIM' and mod['field'] in ('jurisdiction', 'valid_from', 'valid_until'):
                result.setdefault('applicability', {})[mod['field']] = mod['text']
            elif mt == 'MEASUREMENT_REFERENCE' and tag == 'QUANTITY': result['reference'] = mod['text']
            else: raise ClaimValidationError('modifier does not belong to this owner')
        visiting.remove(key)
        return result

    payload = dict(claims=[build(k, {'CLAIM'}) for k, (_, r) in definitions.items() if r['type'] == 'CLAIM'],
        unresolved=[build(k, {'UNRESOLVED'}) for k, (_, r) in definitions.items() if r['type'] == 'UNRESOLVED'])
    if used != set(range(len(rows))):
        raise ClaimValidationError('unattached records or unknown owners')
    normalized, mappings = resolve_evidence(payload, source)
    validation = validate_response(json.dumps(normalized, ensure_ascii=False), source, vocabulary, source_context=source_context)
    return validation, mappings


def encode(candidates, source):
    """Encode reviewed labels only for mechanical roundtrips, never model requests."""
    value = Candidates.model_validate(candidates).model_dump(mode='json', exclude_defaults=True)
    rows, counter = [], 0
    def identifier():
        nonlocal counter
        counter += 1
        return 'n' + str(counter)
    def add(tag, **fields):
        rows.append(dict(type=tag, **fields))
    def evidence(owner, span):
        start, end = span['start'], span['end']
        if not 0 <= start < end <= len(source):
            raise ClaimValidationError('encoder evidence is outside source')
        quote = source[start:end]
        while source.find(quote) != start or source.find(quote, start + 1) >= 0:
            start, end = max(0, start - 1), min(len(source), end + 1)
            quote = source[start:end]
        add('EVIDENCE', owner=owner, quote=quote)
    def node(item, bindings):
        key = identifier()
        if 'type' in item:
            tag = item['type'].upper()
            fields = dict(id=key, text=item['text'])
            if tag == 'QUANTITY': fields.update(amount=str(item['amount']), unit=item['unit'])
            add(tag, **fields)
            if item.get('reference'): add('MEASUREMENT_REFERENCE', owner=key, text=item['reference'])
        else:
            if item['op'] in ('ALL', 'ANY', 'NOT'):
                add('GROUP', id=key, op=item['op'], args=','.join(node(c, bindings) for c in item['args']))
            else: add('ATOM', id=key, op=item['op'], field=item['field'], value=node(item['value'], bindings))
            owned(key, item, bindings)
        if item.get('binding'): add('LINK', owner=key, slot='binding', target=bindings[item['binding']])
        return key
    def owned(owner, item, bindings):
        if item.get('timing'):
            t = item['timing']
            add('TIMING', owner=owner, relation=t['relation'], origin=t['origin'], limit=node(t['limit'], bindings) if t.get('limit') else '')
        for ref in item.get('references', []): add('REFERENCE', owner=owner, **ref)
    for claim in value['claims']:
        key = identifier()
        bindings = {b['role']: identifier() for b in claim.get('bindings', [])}
        add('CLAIM', id=key, kind=claim['kind'], subject=claim['subject'], relation=claim['relation'],
            object=node(claim['object'], bindings), modality=claim['modality'], polarity=claim.get('polarity', 'positive'))
        for b in claim.get('bindings', []):
            bid = bindings[b['role']]
            add('BINDING', id=bid, owner=key, mention=b['mention']); evidence(bid, b['evidence'])
            for antecedent in b.get('antecedents', []):
                aid = identifier(); add('ANTECEDENT', id=aid, owner=bid, mention=antecedent['mention']); evidence(aid, antecedent['evidence'])
        if claim.get('subject_binding'): add('LINK', owner=key, slot='subject_binding', target=bindings[claim['subject_binding']])
        if claim.get('subject_attribute'): add('SUBJECT_ATTRIBUTE', owner=key, text=claim['subject_attribute'])
        for slot in ('scope', 'requires'):
            if claim.get(slot): add('LINK', owner=key, slot=slot, target=node(claim[slot], bindings))
        for exception in claim.get('exceptions', []): add('EXCEPTION', owner=key, when=node(exception['when'], bindings))
        owned(key, claim, bindings)
        if claim.get('attribution'): add('ATTRIBUTION', owner=key, text=claim['attribution'])
        for field, text in claim.get('applicability', {}).items():
            if text is not None: add('APPLICABILITY', owner=key, field=field, text=text)
        for span in claim['evidence']: evidence(key, span)
    for item in value.get('unresolved', []):
        key = identifier(); add('UNRESOLVED', id=key, reason=item['reason'], detail=item['detail']); evidence(key, item['evidence'])
    return records({'records': rows})
