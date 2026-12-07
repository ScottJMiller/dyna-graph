"""Opt-in, additive qualified storage; never migrate saved experiment databases.

The caller owns Database. Namespaced tables have their own schema version and
share its transactions with workflow checkpoints. No legacy triples are changed.
"""

from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3

from src.storage.database import Database


def encode(value):
    """Serialize deterministic, finite local audit records."""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def digest(value):
    """Hash a versioned structural record, not semantic equivalence."""
    return hashlib.sha256(encode(value).encode()).hexdigest()


class ClaimStore:
    """Borrow an empty or already qualified workspace; initialization is explicit."""

    def __init__(self, database):
        """Explicitly initialize the qualified namespace or verify its schema version."""
        self.database = database
        with database.transaction() as connection:
            exists = connection.execute("SELECT 1 FROM sqlite_master WHERE name='q_meta'").fetchone()
            if exists:
                rows = connection.execute('SELECT version FROM q_meta').fetchall()
                if len(rows) != 1 or rows[0][0] != 1:
                    raise ValueError('unsupported qualified schema')
            else:
                for table in ('entities', 'triples', 'workflow_runs'):
                    if connection.execute(f'SELECT 1 FROM {table} LIMIT 1').fetchone():
                        raise ValueError('qualified ingestion requires a fresh workspace; do not upgrade evidence')
                schema = Path(__file__).with_name('claims.sql').read_text()
                for statement in schema.split(';'):
                    if statement.strip():
                        connection.execute(statement)

    @classmethod
    def open(cls, path):
        """Open fresh/already qualified storage after a read-only preflight.

        The returned store owns this newly created Database: call aclose() on
        store.database after async use, or close() after synchronous use.
        Existing unqualified files are rejected before Database can migrate them.
        """
        path = Path(path).expanduser().resolve()
        if path.exists():
            with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as check:
                if check.execute('PRAGMA user_version').fetchone()[0] != 3:
                    raise ValueError('not a current qualified workspace')
                if not check.execute("SELECT 1 FROM sqlite_master WHERE name='q_meta'").fetchone():
                    raise ValueError('existing unqualified database; use a fresh path')
                if check.execute('SELECT version FROM q_meta').fetchall() != [(1,)]:
                    raise ValueError('unsupported qualified schema')
        database = Database(path)
        try:
            return cls(database)
        except BaseException:
            database.close()
            raise

    def audit(self, event_id):
        """Inspect saved candidates, attempts and decisions; this is not semantic recall."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT * FROM q_events WHERE id=?', (event_id,)).fetchone()
            if row is None:
                return None
            result = dict(row)
            result['attempts'] = [json.loads(r[0]) for r in connection.execute(
                'SELECT payload FROM q_attempts WHERE event_id=? ORDER BY sequence', (event_id,))]
            result['transitions'] = [dict(r) for r in connection.execute(
                'SELECT * FROM q_transitions WHERE event_id=? ORDER BY sequence', (event_id,))]
            result['decisions'] = [dict(r) for r in connection.execute(
                'SELECT * FROM q_decisions WHERE event_id=? ORDER BY ordinal', (event_id,))]
            return result

    def claim(self, claim_id):
        """Read one whole structural claim and every support with exact source offsets."""
        with self.database.connection() as connection:
            row = connection.execute('SELECT payload FROM q_claims WHERE id=?', (claim_id,)).fetchone()
            if row is None:
                raise KeyError(claim_id)
            supports = [dict(r) for r in connection.execute(
                'SELECT e.*,p.source_id,p.start AS passage_start,p.end AS passage_end,p.section,'
                's.metadata FROM q_evidence e JOIN q_passages p ON p.id=e.passage_id '
                'JOIN q_sources s ON s.id=p.source_id WHERE e.claim_id=? ORDER BY p.id,e.start,e.end', (claim_id,))]
            assertions = [dict(r) for r in connection.execute(
                'SELECT event_id,ordinal,candidate,reason FROM q_decisions WHERE claim_id=? ORDER BY event_id,ordinal', (claim_id,))]
            for assertion in assertions:
                assertion['candidate'] = json.loads(assertion['candidate'])
            conflicts = [dict(r) for r in connection.execute(
                'SELECT * FROM q_conflicts WHERE left_id=? OR right_id=? ORDER BY left_id,right_id', (claim_id, claim_id))]
            return dict(id=claim_id, claim=json.loads(row[0]), supports=supports, assertions=assertions, conflicts=conflicts)

    def record_claim(self, connection, claim_id, logical):
        """Insert an assertion without reactivating a retired memory identity."""
        connection.execute('INSERT OR IGNORE INTO q_claims VALUES(?,?,1)', (claim_id, encode(logical)))
        if connection.execute("SELECT 1 FROM sqlite_master WHERE name='q_memory_meta'").fetchone():
            turn = connection.execute('SELECT turn FROM q_memory_meta').fetchone()[0]
            connection.execute("INSERT OR IGNORE INTO q_memory(claim_id,status,created_turn,last_access_turn) VALUES(?,'ACTIVE',?,?)", (claim_id, turn, turn))

    def index_claim(self, connection, claim_id):
        """Refresh optional qualified FTS with statement and linked source/context terms."""
        if not connection.execute("SELECT 1 FROM sqlite_master WHERE name='q_memory_meta'").fetchone():
            return
        row = connection.execute('SELECT payload FROM q_claims WHERE id=?', (claim_id,)).fetchone()
        if row is None:
            raise KeyError(claim_id)
        logical = json.loads(row[0])
        sources = [dict(r) for r in connection.execute('SELECT DISTINCT s.metadata,p.section,e.quote FROM q_evidence e '
            'JOIN q_passages p ON p.id=e.passage_id JOIN q_sources s ON s.id=p.source_id WHERE e.claim_id=?', (claim_id,))]
        connection.execute('DELETE FROM q_claim_search WHERE claim_id=?', (claim_id,))
        connection.execute('INSERT INTO q_claim_search(claim_id,subject,relation,statement,source) VALUES(?,?,?,?,?)',
            (claim_id, logical['statement']['subject'], logical['statement']['relation'], encode(logical), encode(sources)))
