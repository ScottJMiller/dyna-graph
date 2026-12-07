"""Validate a frozen, family-split corpus without loading settings or models."""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.models.schemas import AgentMessage, SemanticTriple

DEFAULT_CORPUS = Path(__file__).with_name('corpus.jsonl')
DOCUMENT_CORPUS = DEFAULT_CORPUS.parent / 'documents' / 'corpus.jsonl'


class Contract(BaseModel):
    """Reject unrecognized fields, coercions and nonfinite numbers."""

    model_config = ConfigDict(strict=True, extra='forbid', allow_inf_nan=False)


class Fact(Contract):
    """A labeled assertion; confidence is not part of matching."""

    subject: str
    predicate: str
    object: str

    @model_validator(mode='after')
    def validate_labels(self):
        SemanticTriple(**self.model_dump())
        return self

    def key(self):
        """Use whitespace/case normalization, without fuzzy entity matching."""
        return tuple(' '.join(value.split()).casefold()
                     for value in (self.subject, self.predicate, self.object))


class Span(Contract):
    """Character offsets into the original Unicode string, with an exact quote."""

    start: int = Field(ge=0)
    end: int = Field(gt=0)
    text: str = Field(min_length=1)


class Label(Contract):
    """An explicit interpretation and its source fragment, pending human review."""

    fact: Fact
    equivalents: list[Fact] = Field(default_factory=list)
    span: Span
    rationale: str = Field(min_length=1)

    def keys(self):
        """Return only the explicitly declared equivalent predicate forms."""
        return {fact.key() for fact in [self.fact, *self.equivalents]}


class SourceRef(Contract):
    """Point into a checked-in normalized selection, never into mutable web content."""

    document_id: str = Field(pattern=r'^[a-z0-9-]+$')
    section: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)


class SourceSection(Contract):
    """One selected passage and its Unicode character offsets in the snapshot."""

    id: str = Field(min_length=1)
    start: int = Field(ge=0)
    end: int = Field(gt=0)


class SourceDocument(Contract):
    """Record source identity, rights, normalization and document-level split."""

    id: str = Field(pattern=r'^[a-z0-9-]+$')
    agency: str = Field(min_length=1)
    title: str = Field(min_length=1)
    edition: str = Field(min_length=1)
    url: str = Field(pattern=r'^https://')
    landing_url: str = Field(pattern=r'^https://')
    split: Literal['development', 'heldout']
    retrieved_date: str = Field(pattern=r'^\d{4}-\d{2}-\d{2}$')
    download_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    snapshot_path: str
    snapshot_sha256: str = Field(pattern=r'^[0-9a-f]{64}$')
    normalization: str = Field(min_length=1)
    rights_url: str = Field(pattern=r'^https://')
    rights_basis: str = Field(min_length=1)
    sections: list[SourceSection] = Field(min_length=1, max_length=100)


class SourceCatalogue(Contract):
    """A small, strict registry; source content is local and evaluation stays offline."""

    version: Literal[1]
    documents: list[SourceDocument] = Field(min_length=1, max_length=20)


class Case(Contract):
    """One independently extracted message, not a stateful conversation turn."""

    id: str = Field(pattern=r'^ex2-[a-z0-9-]+-\d{2}$')
    family: str = Field(pattern=r'^[a-z0-9-]+$')
    split: Literal['development', 'heldout']
    category: str = Field(min_length=1)
    origin: Literal['observation', 'agent_output']
    text: str
    required: list[Label] = Field(max_length=16)
    forbidden: list[Label] = Field(max_length=16)
    source: SourceRef | None = None
    meaning_checks: list[str] = Field(default_factory=list, max_length=16)

    @model_validator(mode='after')
    def validate_annotations(self):
        AgentMessage(agent_id='benchmark-source', content=self.text)
        if self.source is not None and self.source.end - self.source.start != len(self.text):
            raise ValueError('source offsets must cover the entire case text')
        if any(not note.strip() for note in self.meaning_checks):
            raise ValueError('meaning review prompts must be nonblank')
        occupied = set()
        for label in [*self.required, *self.forbidden]:
            span = label.span
            if span.end <= span.start or span.end > len(self.text) or self.text[span.start:span.end] != span.text:
                raise ValueError('evidence offsets must select the exact source quote')
            source = ' '.join(span.text.split()).casefold()
            for fact in [label.fact, *label.equivalents]:
                for endpoint in (fact.subject, fact.object):
                    if ' '.join(endpoint.split()).casefold() not in source:
                        raise ValueError('labeled endpoints must appear in the evidence fragment')
            keys = label.keys()
            if len(keys) != 1 + len(label.equivalents) or keys & occupied:
                raise ValueError('duplicate or overlapping required/forbidden labels')
            occupied.update(keys)
        return self


def digest(path):
    """Hash file bytes without changing the file."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_json(text):
    """Reject duplicate JSON keys and nonfinite JSON constants."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f'duplicate JSON key: {key}')
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f'nonfinite JSON value: {value}')

    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid)


def read_json(path):
    """Read one finite, duplicate-free JSON artifact."""
    return parse_json(Path(path).read_text())


def load_cases(path=DEFAULT_CORPUS):
    """Check every annotation and prevent siblings or duplicate texts crossing splits."""
    path = Path(path)
    if path.stat().st_size > 2_000_000:
        raise ValueError('corpus exceeds the size limit')
    cases = []
    for line in path.read_text().splitlines():
        if not line.strip():
            raise ValueError('corpus contains an empty line')
        cases.append(Case.model_validate(parse_json(line)))
    if not cases or len(cases) > 1000:
        raise ValueError('corpus must contain 1–1000 cases')
    ids, texts, families = set(), set(), {}
    for case in cases:
        text = ' '.join(case.text.split()).casefold()
        if case.id in ids or text in texts:
            raise ValueError('duplicate case identity or normalized source text')
        if families.setdefault(case.family, case.split) != case.split:
            raise ValueError('template family crosses the development/heldout boundary')
        ids.add(case.id)
        texts.add(text)
    return tuple(cases)


def load_corpus(path=DEFAULT_CORPUS):
    """Require the checked-in corpus fingerprint and family/split declarations."""
    path = Path(path)
    manifest = read_json(path.with_name('corpus-manifest.json'))
    if type(manifest.get('version')) is not int or manifest['version'] != 1 or manifest.get('corpus_sha256') != digest(path):
        raise ValueError('corpus version or checksum mismatch')
    cases = load_cases(path)
    actual = {}
    for split in ('development', 'heldout'):
        selected = [case for case in cases if case.split == split]
        actual[split] = dict(cases=len(selected), families=sorted({case.family for case in selected}))
    if manifest.get('splits') != actual or manifest.get('cases') != len(cases):
        raise ValueError('corpus split declarations disagree with cases')
    if manifest.get('review_status') != 'draft-awaiting-label-review':
        raise ValueError('unexpected corpus review declaration')
    if manifest.get('track', 'controlled') == 'documents':
        if manifest.get('sources_sha256') != digest(path.with_name('sources.json')):
            raise ValueError('source catalogue checksum mismatch')
        load_document_sources(path, cases)
    elif manifest.get('track', 'controlled') != 'controlled' or any(case.source is not None for case in cases):
        raise ValueError('document cases require the document track and source catalogue')
    return cases, manifest


def load_document_sources(path, cases):
    """Verify local snapshots, source spans and whole-document split isolation."""
    path = Path(path)
    catalogue = SourceCatalogue.model_validate(read_json(path.with_name('sources.json')))
    documents = {}
    sections = {}
    for document in catalogue.documents:
        if document.id in documents or document.snapshot_path != f'sources/{document.id}.txt':
            raise ValueError('duplicate document or unsafe snapshot path')
        documents[document.id] = document
        snapshot = path.parent / document.snapshot_path
        if snapshot.is_symlink() or digest(snapshot) != document.snapshot_sha256:
            raise ValueError('source snapshot checksum mismatch')
        text = snapshot.read_text(encoding='utf-8')
        previous_end = 0
        for section in document.sections:
            key = (document.id, section.id)
            if (key in sections or section.start < previous_end or section.end <= section.start
                    or section.end > len(text)):
                raise ValueError('invalid, overlapping or duplicate source sections')
            sections[key] = (section, text[section.start:section.end])
            previous_end = section.end
    observed = set()
    for case in cases:
        ref = case.source
        if ref is None or ref.document_id not in documents:
            raise ValueError('document case has no registered source')
        document = documents[ref.document_id]
        key = (ref.document_id, ref.section)
        if key not in sections or key in observed:
            raise ValueError('missing or reused source section')
        section, text = sections[key]
        if (case.family != document.id or case.split != document.split
                or ref.start != section.start or ref.end != section.end or case.text != text):
            raise ValueError('source text, offsets or whole-document split mismatch')
        observed.add(key)
    if observed != set(sections) or {case.source.document_id for case in cases} != set(documents):
        raise ValueError('unused source documents or sections')
    return catalogue


def source_artifacts(path, manifest):
    """List the source evidence a document run must copy and fingerprint."""
    if manifest.get('track') != 'documents':
        return {}
    path = Path(path)
    catalogue = SourceCatalogue.model_validate(read_json(path.with_name('sources.json')))
    return {'sources.json': manifest['sources_sha256'],
            **{document.snapshot_path: document.snapshot_sha256 for document in catalogue.documents}}
