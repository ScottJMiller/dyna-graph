"""Controlled, synthetic capability cases; no inference or private settings on import."""
import argparse
import json
from pathlib import Path

from benchmarks.extraction import guided_extraction as guided
from benchmarks.extraction.corpus import digest
from src.extraction.claim_parser import validate_response
from src.models.claims import Candidates

DIRECTORY = Path(__file__).with_name('capability')
VOCABULARY = dict(relations=['made_of', 'action', 'contains', 'temperature'],
    fields=['state', 'status', 'temperature'], units={'celsius': ['C'], 'hours': ['hours', 'hour']},
    number_words={}, bound_fields=[])
FAMILIES = ('workshop', 'laboratory', 'depot', 'observatory', 'field_station', 'archive')
UNITS = ('Wren', 'Lumen', 'Kestrel', 'Juniper', 'Aster', 'Cedar')
ACTORS = ('Dara', 'Eli', 'Noor', 'Ivo', 'Mira', 'Sora')
MATERIALS = ('steel', 'ceramic', 'brass', 'copper', 'glass', 'rubber', 'aluminium', 'carbon')
CALIBRATION_SCHEMA = dict(type='object', properties={'ready': {'const': True}}, required=['ready'], additionalProperties=False)
POLICY = ('\nControlled-battery policy: modal sentences are normative synthetic equipment instructions. Use full source identifiers as subjects. Nonnumeric values use type=text. '
          'A triggering when/if condition belongs in scope. An unless exception disapplies the rule. '
          'Split independent facts; retain numeric constraints as typed values/expressions, not sentence blobs. '
          'Descriptions denying a relation use polarity=negative; prohibited rules use modality=prohibited with positive polarity. '
          'Preserve literal pronoun subjects: subject_binding names a binding role, declared in bindings as '
          '{role,mention,evidence,antecedents:[{mention,evidence}]}, using exact quotes for all evidence. '
          'Ignore other entities only when a task scope is supplied.')


def schema():
    """Keep accepted candidates, with one declared nonnumeric representation for scoring."""
    result = guided.output_schema(VOCABULARY)
    result['$defs']['Value']['properties']['type']['enum'] = ['text', 'quantity']
    return result


def system(case):
    """Expose task scope and public conventions, never annotated answers or fact counts."""
    if case['level'] == 0:
        return 'Return exactly the JSON object {"ready":true}; no additional content.'
    text = guided.instructions(VOCABULARY) + POLICY
    if case['focus']:
        text += '\nTask scope: extract only assertions about ' + case['focus'] + ', including all their qualifications.'
    return text


def text(value):
    return dict(type='text', text=value)


def quantity(amount, unit):
    alias = 'C' if unit == 'celsius' else 'hours'
    return dict(type='quantity', text=f'{amount} {alias}', amount=float(amount), unit=unit)


def atom(field, value, op='EQ'):
    return dict(op=op, field=field, value=value)


def claim(subject, relation, value, *, kind='description', modality='asserted', **optional):
    return dict(kind=kind, subject=subject, relation=relation, object=value, modality=modality, **optional)


def build():
    """Author six distinct phrasing families; parameter variants within a family correlate."""
    cases = []
    def add(family, level, axis, value, source, claims, *, focus=None, ordered=False):
        split = 'development' if family < 3 else 'confirmation'
        for item in claims:
            item['evidence'] = [dict(start=0, end=len(source))]
        expected = {'ready': True} if level == 0 else Candidates.model_validate(dict(claims=claims, unresolved=[])).model_dump(mode='json')
        cases.append(dict(id=f'cap-{split}-{FAMILIES[family]}-{axis}-{value}', split=split,
            family=FAMILIES[family], level=level, axis=axis, value=value, ordered=ordered,
            focus=focus, source=source, expected=expected))
    for f in range(6):
        u, a = 'Unit ' + UNITS[f], 'Operator ' + ACTORS[f]
        add(f, 0, 'calibration', 'fixed_json', 'Return the fixed calibration response.', [])
        forms = ('{u} is made of {m}.', '{m} is the material of {u}.', '{u} consists of {m}.',
                 'The material used for {u} is {m}.', '{u} has {m} as its material.', '{u} was built from {m}.')
        for count in (1, 2, 4, 8):
            sentences, claims = [], []
            for index in range(count):
                subject, material = f'{u}-{index + 1}', MATERIALS[(index + f) % len(MATERIALS)]
                sentences.append(forms[f].format(u=subject, m=material))
                claims.append(claim(subject, 'made_of', text(material)))
            add(f, 1 if count == 1 else 2, 'fact_count', count, ' '.join(sentences), claims, ordered=True)
        modals = {
            'required': ('must', 'is required to', 'shall', 'has to', 'is obliged to', 'is instructed to'),
            'permitted': ('may', 'is permitted to', 'is allowed to', 'has permission to', 'is authorized to', 'has authorization to'),
            'prohibited': ('must not', 'shall not', 'is not allowed to', 'is not permitted to', 'may not', 'is forbidden to'),
            'recommended': ('should', 'is advised to', 'is recommended to', 'ought to', 'is encouraged to', 'is urged to')}
        for modality, words in modals.items():
            action = 'inspect ' + u
            add(f, 3, 'modality', modality, f'{a} {words[f]} {action}.',
                [claim(a, 'action', text(action), kind='rule', modality=modality)])
        negative = (f'{u} does not contain lead.', f'Lead is not present in {u}.', f'{u} contains no lead.',
                    f'No lead is contained in {u}.', f'{u} has no lead in it.', f'Lead is absent from {u}.')[f]
        add(f, 3, 'modality', 'negative_description', negative,
            [claim(u, 'contains', text('lead' if f not in (1, 5) else 'Lead'), polarity='negative')])
        limit = 40 + f
        literal = (f'{u} must have a temperature of {limit} C.', f'{u} shall be maintained at {limit} C.',
                   f'{u} is required to stay at {limit} C.', f'{u} must remain at exactly {limit} C.',
                   f'{u} has to be kept at {limit} C.', f'{u} is required to have a temperature of {limit} C.')[f]
        add(f, 4, 'numeric_structure', 'literal', literal,
            [claim(u, 'temperature', quantity(limit, 'celsius'), kind='rule', modality='required')])
        upper = (f'{u} must remain at or below {limit} C.', f'{u} shall be kept at no more than {limit} C.',
                 f'{u} is required to stay at {limit} C or lower.', f'{u} must remain no warmer than {limit} C.',
                 f'{u} has to be maintained at or below {limit} C.', f'{u} shall remain at most {limit} C.')[f]
        add(f, 4, 'numeric_structure', 'upper_bound', upper,
            [claim(u, 'temperature', atom('temperature', quantity(limit, 'celsius'), 'LE'), kind='rule', modality='required')])
        clauses = [f'at or below {temp} C within {hours} hours from inspection' for temp, hours in [(limit, 2), (limit - 10, 5)]]
        source = (
            f'{u} must be ' + ' and '.join(clauses) + '.',
            f'{u} shall be ' + ' and '.join(clauses) + '.',
            f'From inspection, {u} must be at or below {limit} C within 2 hours and at or below {limit-10} C within 5 hours.',
            f'Inspection starts both deadlines: within 2 hours, {u} must be at or below {limit} C; within 5 hours, {u} must be at or below {limit-10} C.',
            f'{u} is required to meet two limits measured from inspection: no more than {limit} C within 2 hours and no more than {limit-10} C within 5 hours.',
            f'Measured from inspection, the temperature of {u} shall be at most {limit} C within 2 hours and at most {limit-10} C within 5 hours.')[f]
        args = [dict(**atom('temperature', quantity(temp, 'celsius'), 'LE'),
                     timing=dict(relation='within', origin='inspection', limit=quantity(hours, 'hours')))
                for temp, hours in [(limit, 2), (limit - 10, 5)]]
        add(f, 4, 'numeric_structure', 'shared_deadline', source,
            [claim(u, 'temperature', dict(op='ALL', args=args), kind='rule', modality='required')])
        action = 'inspect ' + u
        for operator, name in [('EQ', 'condition'), ('ALL', 'all'), ('ANY', 'any')]:
            condition = 'the state is active'
            expression = atom('state', text('active'))
            if operator != 'EQ':
                condition += (' and ' if operator == 'ALL' else ' or ') + 'the status is ready'
                expression = dict(op=operator, args=[expression, atom('status', text('ready'))])
            source = (f'When {condition}, {a} must {action}.', f'{a} must {action} if {condition}.',
                f'If {condition}, {a} shall {action}.', f'The duty for {a} to {action} applies when {condition}.',
                f'Provided {condition}, {a} is required to {action}.', f'{a} is obliged to {action} whenever {condition}.')[f]
            add(f, 5, 'logic', name, source, [claim(a, 'action', text(action), kind='rule', modality='required', scope=expression)])
        source = (f'{a} must {action} unless the status is suspended.',
            f'{a} must {action} except when the status is suspended.',
            f'Unless the status is suspended, {a} shall {action}.',
            f'{a} is required to {action}; this duty does not apply when the status is suspended.',
            f'Except if the status is suspended, {a} is required to {action}.',
            f'Duty: {a} shall {action}, except where the status is suspended.')[f]
        add(f, 5, 'logic', 'exception', source, [claim(a, 'action', text(action), kind='rule', modality='required',
            exceptions=[dict(when=atom('status', text('suspended')), effect='disapply')])])
        mention = 'they' if f in (1,5) else 'them' if f==3 else 'They'
        log_action = 'logging the result' if f==3 else 'log the result'
        source = (f'{a} must {action}. They must log the result.', f'{a} must {action} and they must log the result.',
            f'{a} is required to {action}. They shall log the result.',
            f'{a} shall {action}; logging the result is also required of them.',
            f'{a} is obliged to {action}. They are also required to log the result.',
            f'{a} must {action}, and they are obliged to log the result.')[f]
        pronoun = source.index(mention)
        binding = dict(role='operator', mention=mention, evidence=dict(start=pronoun, end=pronoun + len(mention)),
                       antecedents=[dict(mention=a, evidence=dict(start=0, end=len(a)))])
        add(f, 6, 'reference', 'pronoun', source, [claim(a, 'action', text(action), kind='rule', modality='required'),
            claim(mention, 'action', text(log_action), kind='rule', modality='required', subject_binding='operator', bindings=[binding])])
        source = (f'{a} must {action} as specified by Section K.',
            f'{a} is required to {action} following the requirements in Section K.',
            f'{a} shall {action} under the procedure in Section K.', f'Section K specifies how {a} must {action}.',
            f'{a} shall {action} in accordance with Section K.', f'{a} must {action}. Section K specifies the procedure.')[f]
        add(f, 6, 'reference', 'section', source, [claim(a, 'action', text(action), kind='rule', modality='required',
            references=[dict(relation='specified_by', text='Section K')])])
        source = (f'Before startup, {a} must {action} and log the result.',
            f'{a} must {action} and log the result before startup.',
            f'{a} must both {action} and log the result before startup.',
            f'Prior to startup, {a} is required to {action} and log the result.',
            f'{a} shall {action} before startup; {a} shall log the result before startup.',
            f'{a} must do both before startup: {action}; log the result.')[f]
        add(f, 6, 'reference', 'shared_timing', source,
            [claim(a, 'action', text(value), kind='rule', modality='required', timing=dict(relation='before', origin='startup'))
             for value in [action, 'log the result']])
        for size in (0, 128, 512, 1024):
            noise = ''
            line = f'Other {UNITS[f]} equipment is made of plastic. '
            while len(noise) + len(line) <= size:
                noise += line
            noise = noise.ljust(size)
            core = (f'When the state is active, {u} must remain at or below {limit} C.',
                f'{u} shall remain at no more than {limit} C if the state is active.',
                f'If the state is active, {u} is required to stay at {limit} C or lower.',
                f'Provided the state is active, {u} must remain no warmer than {limit} C.',
                f'{u} has to be maintained at or below {limit} C whenever the state is active.',
                f'When the state is active, {u} shall remain at most {limit} C.')[f]
            core += f' {u} ' + ('must not','shall not','is not allowed to','is not permitted to','may not','is forbidden to')[f] + ' be opened.'
            source = noise + ('\n' if noise else '') + core
            add(f, 7, 'background_chars', size, source, [
                claim(u, 'temperature', atom('temperature', quantity(limit, 'celsius'), 'LE'), kind='rule', modality='required', scope=atom('state', text('active'))),
                claim(u, 'action', text('be opened'), kind='rule', modality='prohibited')], focus=u, ordered=True)
    return cases


def validate(cases):
    """Check complete labels mechanically; semantic acceptance still requires review."""
    ids, sources = set(), set()
    for case in cases:
        if case['id'] in ids or (case['level'] != 0 and case['source'] in sources):
            raise ValueError('duplicate case identity or extraction source')
        ids.add(case['id']); sources.add(case['source'])
        if case['split'] not in ('development', 'confirmation') or len(case['source']) > 2000:
            raise ValueError('invalid split or source bound')
        if case['level']:
            result = validate_response(json.dumps(case['expected']), case['source'], VOCABULARY)
            if result.issues:
                raise ValueError('gold labels contain mapping issues')
            guided.request_prompt(case['source'], system(case))
    return cases


def load(directory=DIRECTORY):
    """Reject stale corpus/vocabulary manifests before planning or scoring."""
    directory = Path(directory)
    manifest = json.loads((directory / 'manifest.json').read_text())
    if digest(directory / 'corpus.jsonl') != manifest['corpus_sha256'] or digest(directory / 'vocabulary.json') != manifest['vocabulary_sha256']:
        raise ValueError('capability corpus identity differs')
    cases = [json.loads(line) for line in (directory / 'corpus.jsonl').read_text().splitlines()]
    if cases != build() or json.loads((directory / 'vocabulary.json').read_text()) != VOCABULARY:
        raise ValueError('generated cases or vocabulary changed without regeneration/review')
    return validate(cases), manifest


def write(directory):
    """Explicitly generate draft data and review sheets; never mark annotations accepted."""
    directory = Path(directory);directory.mkdir(parents=True, exist_ok=True)
    if any((directory / name).exists() for name in ['corpus.jsonl','manifest.json','development-review.md','confirmation-review.md']):
        raise ValueError('generation needs fresh data destinations; preserve existing human review')
    cases = validate(build())
    (directory / 'corpus.jsonl').write_text(''.join(json.dumps(c, ensure_ascii=False) + '\n' for c in cases))
    (directory / 'vocabulary.json').write_text(json.dumps(VOCABULARY, indent=2) + '\n')
    manifest = dict(protocol='capability-corpus-v1', review_status='draft-awaiting-review', cases=len(cases),
        splits={split: sum(c['split'] == split for c in cases) for split in ['development', 'confirmation']},
        corpus_sha256=digest(directory / 'corpus.jsonl'), vocabulary_sha256=digest(directory / 'vocabulary.json'))
    (directory / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    for split in manifest['splits']:
        lines = [f'# Capability corpus: {split} review', '', 'Status: Draft, awaiting semantic review.', '',
            'Check facts, decomposition, modality, conditions, time origins, references, pronoun bindings and task scope. Mechanical validation is not semantic acceptance. Confirmation families are not used for development inference.', '']
        for c in cases:
            if c['split'] != split: continue
            lines += [f'## {c["id"]}', '', f'Level {c["level"]}; axis `{c["axis"]}`; value `{c["value"]}`; focus `{c["focus"]}`.', '',
                      '> ' + c['source'].replace('\n', '\n> '), '', 'Expected (offsets refer to the exact corpus string):', '',
                      '```json', json.dumps(c['expected'] if c['level']==0 else Candidates.model_validate(c['expected']).model_dump(mode='json',exclude_defaults=True), indent=2, ensure_ascii=False), '```', '', 'Decision: Unreviewed', '']
        (directory / f'{split}-review.md').write_text('\n'.join(lines))
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path)
    args = parser.parse_args(argv)
    if args.write: manifest = write(args.write)
    else: _, manifest = load()
    print('CAPABILITY CORPUS OK:', manifest['cases'], manifest['splits'])


if __name__ == '__main__': main()
