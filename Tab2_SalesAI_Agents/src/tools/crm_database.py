"""
CRM Database — Dual-Backend Persistence Layer (Supabase PostgreSQL + SQLite WAL)
================================================================================
Supports cloud PostgreSQL (Supabase via DATABASE_URL) with automatic fallback
to local thread-safe SQLite WAL when DATABASE_URL is unset or during isolated tests.
"""

import sqlite3
import json
import os
import re
import time
import threading
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'salesai.db')
DEFAULT_DB_PATH = DB_PATH

_last_initialized_target = None
_db_initialized = False

_SERIAL_ID_TABLES = (
    "research_results",
    "qualification_results",
    "emails",
    "activities",
    "meetings",
    "objections",
    "hitl_approvals",
    "rate_limit_events",
)

_PG_POOL_LOCK = threading.RLock()
_PG_POOLS: Dict[str, Any] = {}

_PG_STATE_LOCK = threading.RLock()
_pg_circuit_open_until = 0.0
_pg_last_error = ""
_pg_recovery_active = False


def _sanitize_db_error(exc: Exception) -> str:
    """Strip any URL credentials from database exception messages."""
    msg = str(exc or "").strip()
    msg = re.sub(r"postgres(?:ql)?://[^@\s]+@", "postgresql://***@", msg, flags=re.IGNORECASE)
    return msg.splitlines()[0][:240] if msg else type(exc).__name__


def _get_pg_cooldown_sec() -> float:
    try:
        return max(1.0, float(os.getenv("PG_RETRY_COOLDOWN_SEC", "15")))
    except ValueError:
        return 15.0


def _reset_pg_pool(dsn: str) -> None:
    """Close and evict a cached PostgreSQL pool after connection failure or forced probe."""
    with _PG_POOL_LOCK:
        pool_obj = _PG_POOLS.pop(dsn, None)
    if pool_obj is not None:
        try:
            pool_obj.closeall()
        except Exception:
            pass


def _mark_pg_failure(dsn: str, exc: Exception) -> None:
    global _pg_circuit_open_until, _pg_last_error, _pg_recovery_active
    with _PG_STATE_LOCK:
        _pg_circuit_open_until = time.time() + _get_pg_cooldown_sec()
        _pg_last_error = _sanitize_db_error(exc)
        _pg_recovery_active = True
    _reset_pg_pool(dsn)


def sync_sqlite_fallback_to_postgres() -> Dict[str, int]:
    """Reconcile leads and opt-outs buffered in local SQLite WAL back into PostgreSQL once healthy."""
    stats = {"synced_leads": 0, "synced_unsubscribes": 0}
    if not is_postgres_active() or not os.path.exists(DB_PATH):
        return stats
    with _PG_STATE_LOCK:
        if _pg_recovery_active:
            return stats
    dsn = _get_postgres_url()
    sqlite_conn = None
    pg_conn = None
    try:
        sqlite_conn = _sqlite_wal_connect()
        pg_conn = _PgConnectionAdapter(dsn)
        try:
            sq_leads = sqlite_conn.execute("SELECT * FROM leads").fetchall()
        except Exception:
            sq_leads = []
        for row in sq_leads:
            rec = dict(row)
            lid = rec.get("lead_id")
            if not lid:
                continue
            exists = pg_conn.execute("SELECT 1 FROM leads WHERE lead_id=?", (lid,)).fetchone()
            if not exists:
                pg_conn.execute(
                    """
                    INSERT INTO leads (
                        lead_id, full_name, role, email, phone, company, industry, website, budget,
                        source, notes, pipeline_stage, lead_temperature, composite_score,
                        deal_probability, estimated_deal_size, assigned_to, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        lid, rec.get("full_name", ""), rec.get("role", ""), rec.get("email", ""),
                        rec.get("phone", ""), rec.get("company", ""), rec.get("industry", ""),
                        rec.get("website", ""), rec.get("budget", ""), rec.get("source", ""),
                        rec.get("notes", ""), rec.get("pipeline_stage", "New Lead"),
                        rec.get("lead_temperature", "Cold"), rec.get("composite_score", 0),
                        rec.get("deal_probability", 0), rec.get("estimated_deal_size", ""),
                        rec.get("assigned_to", "Unassigned"), rec.get("created_at", datetime.now().isoformat()),
                        rec.get("updated_at", datetime.now().isoformat()),
                    ),
                )
                stats["synced_leads"] += 1
        try:
            sq_unsubs = sqlite_conn.execute("SELECT email, reason, created_at FROM unsubscribed_emails").fetchall()
        except Exception:
            sq_unsubs = []
        for u in sq_unsubs:
            u_dict = dict(u)
            em = (u_dict.get("email") or "").strip().lower()
            if not em:
                continue
            exists = pg_conn.execute("SELECT 1 FROM unsubscribed_emails WHERE email=?", (em,)).fetchone()
            if not exists:
                pg_conn.execute(
                    "INSERT INTO unsubscribed_emails (email, reason, created_at) VALUES (?, ?, ?)",
                    (em, u_dict.get("reason", "sqlite_sync"), u_dict.get("created_at", datetime.now().isoformat())),
                )
                stats["synced_unsubscribes"] += 1
        if stats["synced_leads"] or stats["synced_unsubscribes"]:
            pg_conn.commit()
    except Exception:
        try:
            if pg_conn is not None:
                pg_conn.rollback()
        except Exception:
            pass
    finally:
        if sqlite_conn is not None:
            try:
                sqlite_conn.close()
            except Exception:
                pass
        if pg_conn is not None:
            try:
                pg_conn.close()
            except Exception:
                pass
    return stats


def _mark_pg_healthy() -> None:
    global _pg_circuit_open_until, _pg_last_error, _pg_recovery_active
    with _PG_STATE_LOCK:
        was_recovering = _pg_recovery_active
        _pg_circuit_open_until = 0.0
        _pg_last_error = ""
        _pg_recovery_active = False
    if was_recovering:
        try:
            sync_sqlite_fallback_to_postgres()
        except Exception:
            pass


def _sqlite_wal_connect():
    conn = sqlite3.connect(DB_PATH, timeout=60.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=60000")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=-64000")
    return conn


def _get_pg_pool(dsn: str):
    """Return a shared psycopg2.pool.ThreadedConnectionPool keyed by DSN."""
    from psycopg2 import pool as pg_pool  # type: ignore
    with _PG_POOL_LOCK:
        existing = _PG_POOLS.get(dsn)
        if existing is None or getattr(existing, "closed", False):
            max_conn = max(2, int(os.getenv("PG_POOL_MAX", "10")))
            existing = pg_pool.ThreadedConnectionPool(
                minconn=1,
                maxconn=max_conn,
                dsn=dsn,
                connect_timeout=10,
            )
            _PG_POOLS[dsn] = existing
        return existing


def _split_sql_statements(script: str) -> List[str]:
    """Split SQL script on top-level semicolons outside string literals and SQL comments."""
    statements: List[str] = []
    buf: List[str] = []
    in_sq = False
    in_dq = False
    in_line_comment = False
    in_block_comment = False
    i = 0
    n = len(script)
    while i < n:
        ch = script[i]
        nxt = script[i + 1] if i + 1 < n else ""
        if in_line_comment:
            buf.append(ch)
            if ch == "\n":
                in_line_comment = False
        elif in_block_comment:
            buf.append(ch)
            if ch == "*" and nxt == "/":
                buf.append(nxt)
                in_block_comment = False
                i += 1
        elif in_sq:
            buf.append(ch)
            if ch == "'":
                if nxt == "'":
                    buf.append(nxt)
                    i += 1
                else:
                    in_sq = False
        elif in_dq:
            buf.append(ch)
            if ch == '"':
                if nxt == '"':
                    buf.append(nxt)
                    i += 1
                else:
                    in_dq = False
        else:
            if ch == "-" and nxt == "-":
                buf.append(ch)
                buf.append(nxt)
                in_line_comment = True
                i += 1
            elif ch == "/" and nxt == "*":
                buf.append(ch)
                buf.append(nxt)
                in_block_comment = True
                i += 1
            elif ch == "'":
                buf.append(ch)
                in_sq = True
            elif ch == '"':
                buf.append(ch)
                in_dq = True
            elif ch == ";":
                stmt = "".join(buf).strip()
                if stmt:
                    statements.append(stmt)
                buf = []
            else:
                buf.append(ch)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        statements.append(tail)
    return statements


def _get_postgres_url() -> str:
    return (os.getenv("DATABASE_URL") or os.getenv("SUPABASE_DB_URL") or "").strip()


def is_postgres_active() -> bool:
    """Return True when cloud PostgreSQL/Supabase is configured and DB_PATH is not overridden for tests."""
    url = _get_postgres_url()
    return (
        url.startswith(("postgres://", "postgresql://"))
        and os.path.abspath(DB_PATH) == os.path.abspath(DEFAULT_DB_PATH)
    )


def get_db_backend_info() -> Dict[str, Any]:
    """Return non-sensitive metadata describing the active CRM database backend and SRE health."""
    if is_postgres_active():
        raw_url = _get_postgres_url()
        host_part = raw_url.split("@", 1)[-1].split("/", 1)[0] if "@" in raw_url else "supabase-postgres"
        with _PG_STATE_LOCK:
            recovering = _pg_recovery_active
            last_err = _pg_last_error
            open_until = _pg_circuit_open_until
        if recovering:
            return {
                "backend": "SQLite WAL (Postgres Recovering)",
                "mode": "sqlite_fallback",
                "status": "reconnecting",
                "is_postgres": False,
                "configured_postgres": True,
                "target": host_part,
                "retry_in_sec": max(0, int(round(open_until - time.time()))),
                "pg_error": last_err,
            }
        return {
            "backend": "Supabase PostgreSQL",
            "mode": "postgres",
            "status": "connected",
            "is_postgres": True,
            "configured_postgres": True,
            "target": host_part,
            "retry_in_sec": 0,
            "pg_error": "",
        }
    return {
        "backend": "SQLite WAL",
        "mode": "sqlite",
        "status": "local",
        "is_postgres": False,
        "configured_postgres": False,
        "target": os.path.basename(DB_PATH),
        "retry_in_sec": 0,
        "pg_error": "",
    }


class _DualRow:
    """Row object compatible with sqlite3.Row: supports row['col'], row[0], dict(row), and len(row)."""

    def __init__(self, columns: List[str], values: tuple):
        self._cols = list(columns)
        self._vals = tuple(values)
        self._map = dict(zip(self._cols, self._vals))

    def keys(self) -> List[str]:
        return list(self._cols)

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._vals[key]
        return self._map[key]

    def __len__(self) -> int:
        return len(self._vals)

    def __iter__(self):
        return iter(self._vals)


def _translate_sqlite_to_postgres(sql: str) -> tuple[str, bool]:
    """Translate SQLite '?' parameterized SQL and INSERT OR IGNORE to PostgreSQL syntax."""
    translated = re.sub(
        r"INSERT\s+OR\s+IGNORE\s+INTO\s+leads\s*\(",
        "INSERT INTO leads (",
        sql.strip(),
        flags=re.IGNORECASE,
    )
    had_insert_or_ignore = translated != sql.strip()
    # Replace '?' placeholders outside single-quoted string literals (honoring escaped '')
    parts = []
    in_quote = False
    i = 0
    while i < len(translated):
        ch = translated[i]
        nxt = translated[i + 1] if i + 1 < len(translated) else ""
        if ch == "'":
            parts.append(ch)
            if in_quote and nxt == "'":
                parts.append(nxt)
                i += 1
            else:
                in_quote = not in_quote
        elif ch == "?" and not in_quote:
            parts.append("%s")
        else:
            parts.append(ch)
        i += 1
    pg_sql = "".join(parts)
    if had_insert_or_ignore and "ON CONFLICT" not in pg_sql.upper():
        pg_sql = pg_sql.rstrip(";") + " ON CONFLICT (lead_id) DO NOTHING"

    wants_returning_id = False
    if pg_sql.lstrip().upper().startswith("INSERT INTO ") and "RETURNING" not in pg_sql.upper():
        for tbl in _SERIAL_ID_TABLES:
            if re.match(rf"^\s*INSERT\s+INTO\s+{tbl}\b", pg_sql, flags=re.IGNORECASE):
                pg_sql = pg_sql.rstrip(";") + " RETURNING id"
                wants_returning_id = True
                break
    return pg_sql, wants_returning_id


class _PgCursorAdapter:
    """Thin cursor wrapper giving psycopg2 cursor sqlite3-compatible API."""

    def __init__(self, raw_cursor):
        self._cur = raw_cursor
        self.lastrowid = None

    def _wrap_row(self, row):
        if row is None:
            return None
        cols = [desc[0] for desc in (self._cur.description or [])]
        return _DualRow(cols, row)

    def execute(self, sql: str, params=()):
        pg_sql, wants_id = _translate_sqlite_to_postgres(sql)
        self._cur.execute(pg_sql, tuple(params) if params else ())
        if wants_id:
            ret = self._cur.fetchone()
            self.lastrowid = ret[0] if ret else None
        return self

    def executescript(self, script: str):
        for stmt in _split_sql_statements(script):
            self._cur.execute(stmt)
        return self

    def fetchone(self):
        return self._wrap_row(self._cur.fetchone())

    def fetchall(self):
        rows = self._cur.fetchall()
        cols = [desc[0] for desc in (self._cur.description or [])]
        return [_DualRow(cols, r) for r in rows]

    def __iter__(self):
        return iter(self.fetchall())


class _PgConnectionAdapter:
    """Pooled connection wrapper giving psycopg2 ThreadedConnectionPool sqlite3-compatible API."""

    def __init__(self, dsn: str):
        self._pool = _get_pg_pool(dsn)
        self._conn = self._pool.getconn()
        self._closed = False

    def cursor(self) -> _PgCursorAdapter:
        return _PgCursorAdapter(self._conn.cursor())

    def execute(self, sql: str, params=()) -> _PgCursorAdapter:
        cur = self.cursor()
        return cur.execute(sql, params)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        if self._closed or self._conn is None:
            return
        self._closed = True
        try:
            from psycopg2.extensions import TRANSACTION_STATUS_IDLE  # type: ignore
            if not getattr(self._conn, "closed", 1) and self._conn.status != TRANSACTION_STATUS_IDLE:
                self._conn.rollback()
        except Exception:
            pass
        try:
            self._pool.putconn(self._conn, close=bool(getattr(self._conn, "closed", 0)))
        except Exception:
            try:
                self._conn.close()
            except Exception:
                pass


def get_connection(allow_fallback: bool = True):
    """Acquire a thread-safe database connection with SRE circuit breaker & SQLite WAL graceful fallback."""
    if is_postgres_active():
        dsn = _get_postgres_url()
        with _PG_STATE_LOCK:
            circuit_open = time.time() < _pg_circuit_open_until
        if not circuit_open:
            try:
                adapter = _PgConnectionAdapter(dsn)
                _mark_pg_healthy()
                return adapter
            except Exception as exc:
                _mark_pg_failure(dsn, exc)
                if not allow_fallback:
                    raise
        elif not allow_fallback:
            raise RuntimeError(f"Primary PostgreSQL circuit breaker open: {_pg_last_error or 'unreachable'}")
        return _sqlite_wal_connect()
    return _sqlite_wal_connect()


def probe_primary_postgres(force: bool = False) -> Dict[str, Any]:
    """Probe primary PostgreSQL database (bypassing cooldown when force=True) and re-sync schema if back."""
    global _pg_circuit_open_until
    if not is_postgres_active():
        return get_db_backend_info()
    dsn = _get_postgres_url()
    if force:
        with _PG_STATE_LOCK:
            _pg_circuit_open_until = 0.0
        _reset_pg_pool(dsn)
    with _PG_STATE_LOCK:
        skip_probe = (not force) and (time.time() < _pg_circuit_open_until)
    if skip_probe:
        return get_db_backend_info()
    try:
        conn = _PgConnectionAdapter(dsn)
        try:
            conn.execute("SELECT 1").fetchone()
        finally:
            conn.close()
        _mark_pg_healthy()
        init_database(force=True)
    except Exception as exc:
        _mark_pg_failure(dsn, exc)
    return get_db_backend_info()


@contextmanager
def db_session():
    """Context manager for thread-isolated DB sessions with automatic commit/rollback."""
    init_database()
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database(force: bool = False):
    """Initialize all tables if they don't exist (executed once per active backend target)."""
    global _db_initialized, _last_initialized_target
    using_pg_config = is_postgres_active()
    conn = get_connection()
    conn_is_pg = isinstance(conn, _PgConnectionAdapter)
    curr_target = f"pg:{_get_postgres_url()}" if conn_is_pg else f"sqlite:{os.path.abspath(DB_PATH)}"
    if not force and _db_initialized and _last_initialized_target == curr_target:
        conn.close()
        return
    try:
        c = conn.cursor()
        pk_auto = "SERIAL PRIMARY KEY" if conn_is_pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
        c.executescript(f"""
        CREATE TABLE IF NOT EXISTS leads (
            lead_id         TEXT PRIMARY KEY,
            full_name       TEXT,
            role            TEXT,
            email           TEXT,
            phone           TEXT,
            company         TEXT,
            industry        TEXT,
            website         TEXT,
            budget          TEXT,
            source          TEXT,
            notes           TEXT,
            pipeline_stage  TEXT DEFAULT 'New Lead',
            lead_temperature TEXT DEFAULT 'Cold',
            composite_score INTEGER DEFAULT 0,
            deal_probability INTEGER DEFAULT 0,
            estimated_deal_size TEXT,
            assigned_to     TEXT DEFAULT 'Unassigned',
            created_at      TEXT,
            updated_at      TEXT
        );

        CREATE TABLE IF NOT EXISTS research_results (
            id              {pk_auto},
            lead_id         TEXT,
            intelligence    TEXT,
            researched_at   TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS qualification_results (
            id              {pk_auto},
            lead_id         TEXT,
            bant_scores     TEXT,
            qualification   TEXT,
            qualified_at    TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS emails (
            id              {pk_auto},
            lead_id         TEXT,
            email_type      TEXT,
            subject_a       TEXT,
            subject_b       TEXT,
            body_html       TEXT,
            plain_text      TEXT,
            linkedin_msg    TEXT,
            cta             TEXT,
            reply_rate_est  TEXT,
            sent            INTEGER DEFAULT 0,
            sent_at         TEXT,
            opened          INTEGER DEFAULT 0,
            replied         INTEGER DEFAULT 0,
            written_at      TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS activities (
            id              {pk_auto},
            lead_id         TEXT,
            activity_type   TEXT,
            description     TEXT,
            outcome         TEXT,
            performed_by    TEXT DEFAULT 'SalesAI',
            created_at      TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS meetings (
            id              {pk_auto},
            lead_id         TEXT,
            title           TEXT,
            scheduled_at    TEXT,
            duration_minutes INTEGER DEFAULT 30,
            meeting_link    TEXT,
            status          TEXT DEFAULT 'Scheduled',
            notes           TEXT,
            created_at      TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS objections (
            id              {pk_auto},
            lead_id         TEXT,
            objection_text  TEXT,
            objection_type  TEXT,
            rebuttal_used   TEXT,
            outcome         TEXT,
            logged_at       TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS hitl_approvals (
            id                  {pk_auto},
            approval_token      TEXT UNIQUE,
            lead_id             TEXT,
            item_type           TEXT,
            title               TEXT,
            lead_name           TEXT,
            lead_company        TEXT,
            lead_email          TEXT,
            deal_amount         TEXT,
            ai_draft            TEXT,
            risk_level          TEXT DEFAULT 'Medium',
            ai_confidence_score INTEGER DEFAULT 85,
            status              TEXT DEFAULT 'Pending',
            human_feedback      TEXT,
            reviewed_by         TEXT,
            requested_at        TEXT,
            decided_at          TEXT,
            FOREIGN KEY(lead_id) REFERENCES leads(lead_id)
        );

        CREATE TABLE IF NOT EXISTS rate_limit_events (
            id          {pk_auto},
            scope       TEXT NOT NULL,
            client_key  TEXT NOT NULL,
            created_at  REAL NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_rate_limit_scope_key_ts
            ON rate_limit_events(scope, client_key, created_at);

        CREATE TABLE IF NOT EXISTS unsubscribed_emails (
            email       TEXT PRIMARY KEY,
            reason      TEXT DEFAULT 'user_unsubscribe',
            created_at  TEXT
        );
        """)
        conn.commit()
        _db_initialized = True
        _last_initialized_target = curr_target
    finally:
        conn.close()


def consume_rate_limit(scope: str, client_key: str, limit: int, window_seconds: int) -> Tuple[bool, int, int]:
    """
    Persistent SQLite/PostgreSQL sliding-window rate limiter safe across multiple worker processes.
    Returns (allowed, remaining, retry_after_seconds).
    """
    init_database()
    now = time.time()
    cutoff = now - max(1, int(window_seconds))
    safe_scope = (scope or "default").strip()[:64]
    safe_key = (client_key or "anonymous").strip()[:128]
    max_hits = max(1, int(limit))

    conn = get_connection()
    try:
        cur = conn.cursor()
        if not isinstance(conn, _PgConnectionAdapter):
            cur.execute("BEGIN IMMEDIATE")
        cur.execute(
            "DELETE FROM rate_limit_events WHERE scope = ? AND client_key = ? AND created_at < ?",
            (safe_scope, safe_key, cutoff),
        )
        rows = cur.execute(
            "SELECT created_at FROM rate_limit_events WHERE scope = ? AND client_key = ? ORDER BY created_at ASC",
            (safe_scope, safe_key),
        ).fetchall()
        if len(rows) >= max_hits:
            oldest = float(rows[0][0])
            retry_after = max(1, int((oldest + window_seconds) - now))
            conn.commit()
            return False, 0, retry_after
        cur.execute(
            "INSERT INTO rate_limit_events (scope, client_key, created_at) VALUES (?, ?, ?)",
            (safe_scope, safe_key, now),
        )
        conn.commit()
        remaining = max(0, max_hits - (len(rows) + 1))
        return True, remaining, 0
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        conn.close()


# ── Lead CRUD ─────────────────────────────────────────────────

def generate_lead_id() -> str:
    """Generate a collision-resistant lead identifier."""
    import secrets
    return f"LEAD-{datetime.now().strftime('%Y%m%d%H%M%S%f')[:18]}-{secrets.token_hex(2).upper()}"


def upsert_lead(lead_data: dict) -> str:
    """Insert or update a lead. Returns lead_id."""
    init_database()
    lead_id = lead_data.get("lead_id")
    now = datetime.now().isoformat()

    conn = get_connection()
    c = conn.cursor()

    email_val = (lead_data.get("email") or "").strip()
    if not lead_id and email_val:
        existing_by_email = c.execute(
            "SELECT lead_id FROM leads WHERE LOWER(email) = LOWER(?)", (email_val,)
        ).fetchone()
        if existing_by_email:
            lead_id = existing_by_email[0]

    if not lead_id:
        lead_id = generate_lead_id()

    existing = c.execute("SELECT * FROM leads WHERE lead_id=?", (lead_id,)).fetchone()
    if existing:
        existing_dict = dict(existing)

        def _merge_str(key: str, default: Optional[str] = None, fallback_key: Optional[str] = None) -> Optional[str]:
            val = lead_data.get(key)
            if (val is None or val == "") and fallback_key:
                val = lead_data.get(fallback_key)
            if val is not None and val != "":
                return val
            prev = existing_dict.get(key)
            return prev if prev not in (None, "") else default

        def _merge_int(key: str, default: int = 0) -> int:
            val = lead_data.get(key)
            if val is not None and val != "":
                try:
                    return int(val)
                except (TypeError, ValueError):
                    pass
            prev = existing_dict.get(key)
            return int(prev) if prev is not None else default

        c.execute("""
            UPDATE leads SET
                full_name=?, role=?, email=?, phone=?, company=?, industry=?,
                website=?, budget=?, source=?, notes=?, pipeline_stage=?,
                lead_temperature=?, composite_score=?, deal_probability=?,
                estimated_deal_size=?, assigned_to=?, updated_at=?
            WHERE lead_id=?
        """, (
            _merge_str("full_name"),
            _merge_str("role"),
            _merge_str("email"),
            _merge_str("phone"),
            _merge_str("company"),
            _merge_str("industry"),
            _merge_str("website"),
            _merge_str("budget"),
            _merge_str("source"),
            _merge_str("notes"),
            _merge_str("pipeline_stage", default="New Lead", fallback_key="stage"),
            _merge_str("lead_temperature", default="Cold"),
            _merge_int("composite_score", default=0),
            _merge_int("deal_probability", default=0),
            _merge_str("estimated_deal_size"),
            _merge_str("assigned_to", default="Unassigned"),
            now,
            lead_id,
        ))
    else:
        c.execute("""
            INSERT INTO leads (lead_id, full_name, role, email, phone, company, industry,
                website, budget, source, notes, pipeline_stage, lead_temperature,
                composite_score, deal_probability, estimated_deal_size, assigned_to,
                created_at, updated_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            lead_id, lead_data.get("full_name"), lead_data.get("role"),
            lead_data.get("email"), lead_data.get("phone"), lead_data.get("company"),
            lead_data.get("industry"), lead_data.get("website"), lead_data.get("budget"),
            lead_data.get("source"), lead_data.get("notes"),
            lead_data.get("pipeline_stage") or lead_data.get("stage") or "New Lead",
            lead_data.get("lead_temperature") or "Cold",
            lead_data.get("composite_score", 0), lead_data.get("deal_probability", 0),
            lead_data.get("estimated_deal_size"), lead_data.get("assigned_to") or "Unassigned",
            now, now
        ))
    conn.commit()
    conn.close()
    return lead_id


def update_lead_stage(lead_id: str, stage: str, temperature: str = None, score: int = None) -> bool:
    init_database()
    conn = get_connection()
    c = conn.cursor()
    updates = ["pipeline_stage=?", "updated_at=?"]
    values = [stage, datetime.now().isoformat()]
    if temperature:
        updates.append("lead_temperature=?"); values.append(temperature)
    if score is not None:
        updates.append("composite_score=?"); values.append(score)
    values.append(lead_id)
    c.execute(f"UPDATE leads SET {', '.join(updates)} WHERE lead_id=?", values)
    conn.commit()
    conn.close()
    return True


def get_recent_activities(limit: int = 50) -> List[Dict]:
    """Return most recent CRM & pipeline audit activity rows."""
    init_database()
    conn = get_connection()
    safe_limit = max(1, min(int(limit), 500))
    rows = conn.execute(
        "SELECT * FROM activities ORDER BY id DESC LIMIT ?",
        (safe_limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def record_unsubscribe(email: str, reason: str = "user_unsubscribe") -> bool:
    """Persist an email address on the permanent Do-Not-Contact opt-out list."""
    clean = (email or "").strip().lower()
    if not clean or "@" not in clean:
        return False
    init_database()
    conn = get_connection()
    try:
        exists = conn.execute(
            "SELECT 1 FROM unsubscribed_emails WHERE email=?", (clean,)
        ).fetchone()
        if not exists:
            conn.execute(
                "INSERT INTO unsubscribed_emails (email, reason, created_at) VALUES (?, ?, ?)",
                (clean, (reason or "user_unsubscribe")[:200], datetime.now().isoformat()),
            )
            conn.commit()
        return True
    finally:
        conn.close()


def is_email_unsubscribed(email: str) -> bool:
    """Check whether an email address has opted out of outreach."""
    clean = (email or "").strip().lower()
    if not clean:
        return False
    init_database()
    conn = get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM unsubscribed_emails WHERE email=?", (clean,)
        ).fetchone()
        return bool(row)
    except Exception:
        return False
    finally:
        conn.close()


def get_unsubscribed_emails() -> set[str]:
    """Return the set of lowercased opted-out email addresses."""
    init_database()
    conn = get_connection()
    try:
        rows = conn.execute("SELECT email FROM unsubscribed_emails").fetchall()
        return {str(dict(r)["email"]).strip().lower() for r in rows if dict(r).get("email")}
    except Exception:
        return set()
    finally:
        conn.close()


def get_lead(lead_id: str) -> Optional[Dict]:
    init_database()
    conn = get_connection()
    row = conn.execute("SELECT * FROM leads WHERE lead_id=?", (lead_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_all_leads(stage: str = None, temperature: str = None, limit: int = 100) -> List[Dict]:
    init_database()
    conn = get_connection()
    query = "SELECT * FROM leads"
    filters, vals = [], []
    if stage:
        filters.append("pipeline_stage=?"); vals.append(stage)
    if temperature:
        filters.append("lead_temperature=?"); vals.append(temperature)
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += " ORDER BY created_at DESC LIMIT ?"
    safe_limit = max(1, min(int(limit), 1000))
    vals.append(safe_limit)
    rows = conn.execute(query, vals).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def estimate_deal_amount(value) -> Optional[float]:
    """Read a numeric deal estimate from a CRM field; return None when absent."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().lower().replace(",", "")
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*(k|m|thousand|million)?", text)
    if len(matches) == 2 and re.search(r"\d\s*[-–]\s*\d", text):
        first, second = matches
        if not first[1] and second[1]:
            matches[0] = (first[0], second[1])
    amounts = []
    for number, suffix in matches:
        multiplier = 1_000 if suffix in ("k", "thousand") else 1_000_000 if suffix in ("m", "million") else 1
        amounts.append(float(number) * multiplier)
    amounts = [amount for amount in amounts if amount > 0]
    return sum(amounts) / len(amounts) if amounts else None


def get_pipeline_stats() -> Dict:
    init_database()
    conn = get_connection()
    by_stage = {}
    for row in conn.execute("SELECT pipeline_stage, COUNT(*) as cnt FROM leads GROUP BY pipeline_stage"):
        by_stage[row["pipeline_stage"]] = row["cnt"]
    by_temp = {}
    for row in conn.execute("SELECT lead_temperature, COUNT(*) as cnt FROM leads GROUP BY lead_temperature"):
        by_temp[row["lead_temperature"]] = row["cnt"]
    total = conn.execute("SELECT COUNT(*) as cnt FROM leads").fetchone()["cnt"]
    avg_score = conn.execute("SELECT AVG(composite_score) as avg FROM leads").fetchone()["avg"] or 0
    conn.close()
    return {
        "total_leads": total,
        "by_stage": by_stage,
        "by_temperature": by_temp,
        "avg_score": round(avg_score, 1),
        "hot_leads": by_temp.get("Hot", 0),
        "warm_leads": by_temp.get("Warm", 0),
        "cold_leads": by_temp.get("Cold", 0)
    }


# ── Research Storage ───────────────────────────────────────────

def save_research(lead_id: str, intelligence: dict):
    init_database()
    conn = get_connection()
    conn.execute("""
        INSERT INTO research_results (lead_id, intelligence, researched_at)
        VALUES (?, ?, ?)
    """, (lead_id, json.dumps(intelligence), datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_research(lead_id: str) -> Optional[Dict]:
    init_database()
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM research_results WHERE lead_id=? ORDER BY researched_at DESC LIMIT 1",
        (lead_id,)
    ).fetchone()
    conn.close()
    if row:
        d = dict(row)
        d["intelligence"] = json.loads(d["intelligence"])
        return d
    return None


# ── Qualification Storage ──────────────────────────────────────

def save_qualification(lead_id: str, qualification: dict):
    init_database()
    conn = get_connection()
    conn.execute("""
        INSERT INTO qualification_results (lead_id, bant_scores, qualification, qualified_at)
        VALUES (?, ?, ?, ?)
    """, (
        lead_id,
        json.dumps(qualification.get("bant_scores", {})),
        json.dumps(qualification),
        datetime.now().isoformat()
    ))
    conn.commit()
    conn.close()


# ── Email Storage ──────────────────────────────────────────────

def save_email(lead_id: str, email_type: str, email_data: dict) -> int:
    init_database()
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO emails (lead_id, email_type, subject_a, subject_b, body_html,
            plain_text, linkedin_msg, cta, reply_rate_est, written_at)
        VALUES (?,?,?,?,?,?,?,?,?,?)
    """, (
        lead_id, email_type,
        email_data.get("subject_line_a"), email_data.get("subject_line_b"),
        email_data.get("email_body"), email_data.get("plain_text_version"),
        email_data.get("linkedin_message"), email_data.get("cta"),
        email_data.get("estimated_reply_rate"),
        datetime.now().isoformat()
    ))
    email_id = c.lastrowid
    conn.commit()
    conn.close()
    return email_id


def get_emails_for_lead(lead_id: str) -> List[Dict]:
    init_database()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM emails WHERE lead_id=? ORDER BY written_at DESC", (lead_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def mark_email_sent(email_id: int):
    init_database()
    conn = get_connection()
    conn.execute(
        "UPDATE emails SET sent=1, sent_at=? WHERE id=?",
        (datetime.now().isoformat(), email_id)
    )
    conn.commit()
    conn.close()


# ── Activity Log ──────────────────────────────────────────────

def log_activity(lead_id: str, activity_type: str, description: str, outcome: str = "", performer: str = "SalesAI"):
    init_database()
    conn = get_connection()
    conn.execute("""
        INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
        VALUES (?,?,?,?,?,?)
    """, (lead_id, activity_type, description, outcome, performer, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_activities(lead_id: str) -> List[Dict]:
    init_database()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM activities WHERE lead_id=? ORDER BY created_at DESC", (lead_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Meeting Storage ────────────────────────────────────────────

def save_meeting(lead_id: str, meeting_data: dict) -> int:
    init_database()
    conn = get_connection()
    c = conn.cursor()
    c.execute("""
        INSERT INTO meetings (lead_id, title, scheduled_at, duration_minutes,
            meeting_link, status, notes, created_at)
        VALUES (?,?,?,?,?,?,?,?)
    """, (
        lead_id,
        meeting_data.get("title", "Discovery Call"),
        meeting_data.get("scheduled_at"),
        meeting_data.get("duration_minutes", 30),
        meeting_data.get("meeting_link", ""),
        meeting_data.get("status", "Scheduled"),
        meeting_data.get("notes", ""),
        datetime.now().isoformat()
    ))
    mid = c.lastrowid
    conn.commit()
    conn.close()
    return mid


def get_meetings(lead_id: str) -> List[Dict]:
    init_database()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM meetings WHERE lead_id=? ORDER BY scheduled_at", (lead_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Objection Log ──────────────────────────────────────────────

def log_objection(lead_id: Optional[str], objection_text: str, obj_type: str, rebuttal: str, outcome: str = ""):
    init_database()
    conn = get_connection()
    safe_lead_id = (lead_id or "").strip() or None
    if safe_lead_id is not None:
        exists = conn.execute("SELECT 1 FROM leads WHERE lead_id=?", (safe_lead_id,)).fetchone()
        if not exists:
            safe_lead_id = None
    conn.execute("""
        INSERT INTO objections (lead_id, objection_text, objection_type, rebuttal_used, outcome, logged_at)
        VALUES (?,?,?,?,?,?)
    """, (safe_lead_id, objection_text, obj_type, rebuttal, outcome, datetime.now().isoformat()))
    conn.commit()
    conn.close()


# ── Human-in-the-Loop (HITL) Supervisory Approvals ─────────────

def create_approval_request(
    item_type: str,
    title: str,
    ai_draft: str,
    lead_id: Optional[str] = None,
    lead_name: str = "",
    lead_company: str = "",
    lead_email: str = "",
    deal_amount: str = "$45,000",
    risk_level: str = "Medium",
    ai_confidence_score: int = 88,
    approval_token: Optional[str] = None
) -> dict:
    """Enqueue a new AI-generated asset into the Human-in-the-Loop approval queue."""
    init_database()
    conn = get_connection()
    c = conn.cursor()
    
    import secrets
    if not approval_token:
        approval_token = f"HITL-AUTH-{secrets.token_hex(8).upper()}"
        
    now = datetime.now().isoformat()
    row_id = None

    # Defensive guarantee: Ensure parent lead exists in `leads` table so foreign key constraint is satisfied
    if lead_id:
        existing_lead = c.execute("SELECT 1 FROM leads WHERE lead_id=?", (lead_id,)).fetchone()
        if not existing_lead:
            c.execute("""
                INSERT OR IGNORE INTO leads (
                    lead_id, full_name, email, company, estimated_deal_size, pipeline_stage, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, 'New Lead', ?, ?)
            """, (
                lead_id,
                lead_name or "Enterprise Prospect",
                lead_email or "",
                lead_company or "Enterprise Account",
                deal_amount or "$45,000",
                now,
                now
            ))
            conn.commit()

    for attempt in range(5):
        try:
            c.execute("""
                INSERT INTO hitl_approvals (
                    approval_token, lead_id, item_type, title, lead_name, lead_company, lead_email,
                    deal_amount, ai_draft, risk_level, ai_confidence_score, status, requested_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
            """, (
                approval_token, lead_id, item_type, title, lead_name, lead_company, lead_email,
                deal_amount, ai_draft, risk_level, ai_confidence_score, now
            ))
            row_id = c.lastrowid
            conn.commit()
            break
        except Exception as e:
            err_lower = str(e).lower()
            is_unique_dup = (
                isinstance(e, sqlite3.IntegrityError)
                or "integrityerror" in type(e).__name__.lower()
                or "unique" in err_lower
                or "duplicate key" in err_lower
            )
            if is_unique_dup and attempt < 4:
                conn.rollback()
                approval_token = f"HITL-AUTH-{secrets.token_hex(8).upper()}"
                continue
            conn.close()
            raise
    
    # Also log into activities audit log
    if lead_id:
        c.execute("""
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, 'hitl_approval_requested', ?, 'pending', 'SalesAI HITL Gate', ?)
        """, (lead_id, f"HITL Queued: {title} (Token: {approval_token})", now))
        conn.commit()
        
    conn.close()
    return {
        "id": row_id,
        "approval_token": approval_token,
        "status": "Pending",
        "title": title,
        "lead_name": lead_name,
        "lead_company": lead_company,
        "deal_amount": deal_amount,
        "requested_at": now
    }


def get_pending_approvals() -> List[Dict]:
    """Retrieve all pending approval requests awaiting human manager review."""
    init_database()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM hitl_approvals WHERE status='Pending' ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_approval_by_token(token: str) -> Optional[Dict]:
    """Look up an approval request by its unique verification token."""
    init_database()
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM hitl_approvals WHERE approval_token=?", (token,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_approval_by_id(approval_id: int) -> Optional[Dict]:
    """Look up an approval request by its integer database ID."""
    init_database()
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM hitl_approvals WHERE id=?", (approval_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_approval_history() -> List[Dict]:
    """Retrieve full audit log of all human supervisory decisions."""
    init_database()
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM hitl_approvals ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def process_approval_decision(
    token_or_id: str,
    decision: str,
    feedback: str = "",
    reviewed_by: str = "Vinay Bhardwaj (Sales Operations Director)",
    edited_text: Optional[str] = None
) -> dict:
    """
    Execute a human supervisory decision (Approve, Reject, or Edit).
    Updates database, dispatches real SMTP email if approved, and records audit trail.
    """
    init_database()
    conn = get_connection()
    c = conn.cursor()
    
    # Find record
    if str(token_or_id).isdigit():
        row = c.execute("SELECT * FROM hitl_approvals WHERE id=?", (int(token_or_id),)).fetchone()
    else:
        row = c.execute("SELECT * FROM hitl_approvals WHERE approval_token=?", (str(token_or_id),)).fetchone()
        
    if not row:
        conn.close()
        return {"success": False, "error": f"Approval request '{token_or_id}' not found."}
        
    rec = dict(row)
    
    # Strictly enforce state machine idempotency: only Pending items can be decided
    if rec["status"] != "Pending":
        conn.close()
        return {
            "success": False,
            "error": f"Invalid state transition: Approval request '{token_or_id}' has already been processed (Current Status: {rec['status']}).",
            "current_status": rec["status"]
        }
        
    if feedback and len(feedback) > 10000:
        conn.close()
        return {"success": False, "error": "Feedback exceeds maximum allowed length of 10,000 characters."}
        
    now = datetime.now().isoformat()
    action = decision.strip().lower()
    
    new_status = "Approved"
    final_draft = edited_text if (action == "edit" and edited_text) else rec["ai_draft"]
    if action == "reject":
        new_status = "Rejected"
    elif action == "edit":
        new_status = "Approved (Human Edited)"
        
    c.execute("""
        UPDATE hitl_approvals
        SET status = ?, human_feedback = ?, reviewed_by = ?, ai_draft = ?, decided_at = ?
        WHERE id = ?
    """, (new_status, feedback, reviewed_by, final_draft, now, rec["id"]))
    conn.commit()
    
    # Dispatch outbound email BEFORE advancing CRM pipeline stage so failed sends don't mark lead Contacted
    dispatch_result = None
    dispatch_ok = True
    if "Approved" in new_status and rec.get("lead_email"):
        target_email = str(rec["lead_email"]).strip()
        if is_email_unsubscribed(target_email):
            dispatch_result = {
                "success": False,
                "blocked": True,
                "status": "BLOCKED_UNSUBSCRIBED",
                "error": f"Blocked: {target_email} is on the Unsubscribed / Do-Not-Contact list.",
            }
            dispatch_ok = False
        else:
            try:
                from tools.email_sender import send_email
                subject = f"{rec['title']}"
                import html
                safe_draft_html = html.escape(final_draft)
                html_content = f"<h3>SalesFlow AI — Verified Commercial Document</h3>\n<pre>{safe_draft_html}</pre>"
                dispatch_result = send_email(
                    to_email=target_email,
                    subject=subject,
                    html_body=html_content,
                    plain_text=final_draft,
                )
                dispatch_ok = bool(dispatch_result and dispatch_result.get("success"))
            except Exception as e:
                dispatch_result = {"success": False, "status": "DISPATCH_FALLBACK", "error": str(e)}
                dispatch_ok = False

    # Audit log & stage update reflect real dispatch outcome
    lead_id = rec.get("lead_id")
    if lead_id:
        activity_type = "hitl_approved" if "Approved" in new_status else "hitl_rejected"
        c.execute("""
            INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            lead_id,
            activity_type,
            f"Human Decision [{new_status}]: {rec['title']} — Feedback: {feedback or 'Standard Approval'}",
            new_status.lower(),
            reviewed_by,
            now
        ))

        if "Approved" in new_status:
            if dispatch_ok:
                target_stage = "Proposal Sent" if rec["item_type"] == "proposal" else "Contacted"
                c.execute("""
                    UPDATE leads
                    SET pipeline_stage = ?, updated_at = ?
                    WHERE lead_id = ?
                """, (target_stage, now, lead_id))
            else:
                err_txt = (dispatch_result or {}).get("error", "Email dispatch failed")
                c.execute("""
                    INSERT INTO activities (lead_id, activity_type, description, outcome, performed_by, created_at)
                    VALUES (?, 'email_dispatch_failed', ?, 'failed', ?, ?)
                """, (lead_id, f"Dispatch failed on HITL approval: {err_txt}", reviewed_by, now))

        conn.commit()

    conn.close()
    return {
        "success": True,
        "id": rec["id"],
        "token": rec["approval_token"],
        "decision": new_status,
        "reviewed_by": reviewed_by,
        "feedback": feedback,
        "dispatched": bool("Approved" in new_status and dispatch_result and dispatch_ok),
        "dispatch_details": dispatch_result,
        "decided_at": now
    }


def seed_default_hitl_queue():
    """Seeds rich, realistic pending human approval requests if the queue is empty."""
    init_database()
    pending = get_pending_approvals()
    if len(pending) >= 2:
        return
        
    default_items = [
        {
            "item_type": "proposal",
            "title": "Commercial Enterprise Agreement — TechVision Solutions ($45,000 ARR)",
            "lead_name": "Priya Sharma",
            "lead_company": "TechVision Solutions",
            "lead_email": "priya.sharma@techvision.io",
            "deal_amount": "$45,000",
            "risk_level": "Medium",
            "ai_confidence_score": 93,
            "approval_token": "HITL-AUTH-7A2B9C",
            "ai_draft": """# Commercial Enterprise Proposal
**Prepared For:** TechVision Solutions
**Primary Stakeholder:** Priya Sharma, VP of Technology
**Contract Value:** $45,000 / year (Billed Annually)
**Term:** 12 Months with 99.9% Production SLA

### 1. Executive Summary
TechVision Solutions requires end-to-end inbound pipeline acceleration to automate manual lead triage. SalesFlow AI provides 6 autonomous orchestration pipelines integrated with PostgreSQL CRM persistence.

### 2. Solution Scope
- Full 58-Node Autonomous Workflow Suite (Lead Capture, BANT Scoring, Rep Routing, Cadence, HITL Gates)
- Multi-Agent SDR Swarm powered by OpenAI Agents SDK & Gemini 2.5
- Real-time Relational Telemetry & RevOps Velocity Dashboard

### 3. Pricing & Terms
- Base Platform Fee: $35,000 / year
- 25 Enterprise Agent Seats: $10,000 / year
- Payment Terms: Net 30, Annual Prepay

*Human Supervisor Review Required: Verify 99.9% custom SLA indemnity clause before dispatch.*"""
        },
        {
            "item_type": "cold_email",
            "title": "High-Touch Executive Touchpoint #1 — Starlight Networks",
            "lead_name": "Marcus Vance",
            "lead_company": "Starlight Networks",
            "lead_email": "marcus@starlight.io",
            "deal_amount": "$75,000",
            "risk_level": "Low",
            "ai_confidence_score": 96,
            "approval_token": "HITL-AUTH-3E4F1A",
            "ai_draft": """Subject: Marcus, quick question on Starlight Networks' SDR ramp

Hi Marcus,

Noticed Starlight Networks recently expanded your engineering footprint to support your B2B SaaS platform. Most CTOs we partner with find that as inbound inquiries scale past 200/mo, account executives spend 35% of their week on manual CRM entry rather than closing deals.

We recently helped an infrastructure peer automate inbound qualification with deterministic n8n workflows and agentic routing, boosting sales velocity by 3.8x.

Would you have 10 minutes this Thursday at 2:00 PM EST for a brief technical architecture walkthrough?

Best regards,
Vinay Bhardwaj
Account Executive | SalesFlow AI
Phone: +1-555-0199"""
        },
        {
            "item_type": "pricing_discount",
            "title": "Volume Discount Authorization (22% off ARR) — CyberShield Security",
            "lead_name": "Elena Rostova",
            "lead_company": "CyberShield Security",
            "lead_email": "elena@cybershield.com",
            "deal_amount": "$117,000",
            "risk_level": "High",
            "ai_confidence_score": 82,
            "approval_token": "HITL-AUTH-9D8C2E",
            "ai_draft": """### Discount Authorization Request
**Account:** CyberShield Security (Lead ID: LEAD-2026-002)
**Authorized Representative:** Sarah Jenkins (Enterprise AE)
**Requested Discount:** 22% (Standard ceiling is 15%)
**Original ARR:** $150,000 | **Discounted ARR:** $117,000

**Business Justification:**
- Prospect committed in writing to a 3-Year Master Service Agreement ($351,000 Total Contract Value).
- CyberShield will serve as a tier-1 public reference customer for our SOC2 Type II compliance module.
- 100% upfront annual cash payment via wire transfer.

*Human Manager Sign-off required: CFO / Sales Director authorization mandatory for discounts > 15%.*"""
        }
    ]
    
    for item in default_items:
        create_approval_request(**item)


# Ensure schema exists without crashing startup if cloud DB is temporarily waking up
try:
    init_database()
except Exception:
    pass
