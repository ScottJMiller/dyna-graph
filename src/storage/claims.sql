CREATE TABLE q_meta(version INTEGER PRIMARY KEY CHECK(version=1)) STRICT;
INSERT INTO q_meta VALUES(1);
CREATE TABLE q_sources(id TEXT PRIMARY KEY, metadata TEXT NOT NULL CHECK(json_valid(metadata)),
    content TEXT NOT NULL, content_sha256 TEXT NOT NULL) STRICT;
CREATE TABLE q_passages(id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES q_sources(id),
    start INTEGER NOT NULL CHECK(start>=0), end INTEGER NOT NULL CHECK(end>start), section TEXT NOT NULL,
    UNIQUE(source_id,start,end,section)) STRICT;
CREATE INDEX q_passage_sections ON q_passages(source_id,section);
CREATE TABLE q_events(id TEXT PRIMARY KEY, passage_id TEXT NOT NULL REFERENCES q_passages(id),
    request_hash TEXT NOT NULL, identity TEXT NOT NULL CHECK(json_valid(identity)),
    state TEXT NOT NULL CHECK(state IN ('RUNNING','EXTRACTED','COMMITTED','FAILED','CANCELLED')),
    owner TEXT, outcome TEXT CHECK(outcome IS NULL OR json_valid(outcome)), error TEXT,
    created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now'))) STRICT;
CREATE TABLE q_attempts(event_id TEXT NOT NULL REFERENCES q_events(id), sequence INTEGER NOT NULL,
    payload TEXT NOT NULL CHECK(json_valid(payload)), PRIMARY KEY(event_id,sequence)) STRICT;
CREATE TABLE q_transitions(event_id TEXT NOT NULL REFERENCES q_events(id), sequence INTEGER NOT NULL,
    state TEXT NOT NULL, detail TEXT NOT NULL, PRIMARY KEY(event_id,sequence)) STRICT;
CREATE TABLE q_claims(id TEXT PRIMARY KEY, payload TEXT NOT NULL CHECK(json_valid(payload)),
    normalization_version INTEGER NOT NULL CHECK(normalization_version=1)) STRICT;
CREATE TABLE q_decisions(event_id TEXT NOT NULL REFERENCES q_events(id), ordinal INTEGER NOT NULL,
    candidate TEXT CHECK(candidate IS NULL OR json_valid(candidate)),
    status TEXT NOT NULL CHECK(status IN ('accepted','rejected','unresolved')),
    reason TEXT NOT NULL, claim_id TEXT REFERENCES q_claims(id), PRIMARY KEY(event_id,ordinal)) STRICT;
CREATE TABLE q_evidence(claim_id TEXT NOT NULL REFERENCES q_claims(id),
    passage_id TEXT NOT NULL REFERENCES q_passages(id), start INTEGER NOT NULL CHECK(start>=0),
    end INTEGER NOT NULL CHECK(end>start), quote TEXT NOT NULL,
    event_id TEXT NOT NULL REFERENCES q_events(id), PRIMARY KEY(claim_id,passage_id,start,end)) STRICT;
CREATE TABLE q_workflow_drafts(run_id TEXT NOT NULL REFERENCES workflow_runs(id),step INTEGER NOT NULL,
    input_hash TEXT NOT NULL, payload TEXT NOT NULL CHECK(json_valid(payload)), PRIMARY KEY(run_id,step)) STRICT;
CREATE TABLE q_conflicts(left_id TEXT NOT NULL REFERENCES q_claims(id),
    right_id TEXT NOT NULL REFERENCES q_claims(id), reason TEXT NOT NULL,
    PRIMARY KEY(left_id,right_id), CHECK(left_id<right_id)) STRICT;
CREATE INDEX q_claim_lookup ON q_claims(json_extract(payload,'$.statement.subject'), json_extract(payload,'$.statement.relation'));
