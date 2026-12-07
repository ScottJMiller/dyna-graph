CREATE TABLE q_memory_meta(version INTEGER PRIMARY KEY CHECK(version=1),turn INTEGER NOT NULL CHECK(turn>=0),
    prune_after_turn INTEGER NOT NULL DEFAULT 0,prune_after_id TEXT NOT NULL DEFAULT '') STRICT;
INSERT INTO q_memory_meta(version,turn) VALUES(1,0);
CREATE TABLE q_memory(claim_id TEXT PRIMARY KEY REFERENCES q_claims(id),
    status TEXT NOT NULL CHECK(status IN ('ACTIVE','PRUNED','SUPERSEDED','INVALIDATED')),
    created_turn INTEGER NOT NULL CHECK(created_turn>=0), last_access_turn INTEGER NOT NULL CHECK(last_access_turn>=0),
    access_count INTEGER NOT NULL DEFAULT 0 CHECK(access_count>=0), pinned INTEGER NOT NULL DEFAULT 0 CHECK(pinned IN (0,1))) STRICT;
CREATE INDEX q_memory_status ON q_memory(status,last_access_turn,claim_id);
CREATE TABLE q_memory_events(sequence INTEGER PRIMARY KEY AUTOINCREMENT,id TEXT UNIQUE NOT NULL,
    request TEXT NOT NULL CHECK(json_valid(request)),result TEXT NOT NULL CHECK(json_valid(result)),
    created_at TEXT NOT NULL DEFAULT(strftime('%Y-%m-%dT%H:%M:%fZ','now'))) STRICT;
CREATE TABLE q_replacements(old_id TEXT NOT NULL REFERENCES q_claims(id),new_id TEXT NOT NULL REFERENCES q_claims(id),
    event_id TEXT NOT NULL REFERENCES q_memory_events(id) DEFERRABLE INITIALLY DEFERRED,PRIMARY KEY(old_id,new_id),CHECK(old_id<>new_id)) STRICT;
CREATE TABLE q_bundles(id TEXT PRIMARY KEY,reason TEXT NOT NULL) STRICT;
CREATE TABLE q_bundle_members(bundle_id TEXT NOT NULL REFERENCES q_bundles(id),claim_id TEXT UNIQUE NOT NULL REFERENCES q_claims(id),
    PRIMARY KEY(bundle_id,claim_id)) STRICT;
CREATE VIRTUAL TABLE q_claim_search USING fts5(claim_id UNINDEXED,subject,relation,statement,source,tokenize='unicode61');
