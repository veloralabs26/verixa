"""SQLite (via aiosqlite) persistence: append-only audit log + ingestion status."""
from __future__ import annotations

import json
import time
from typing import Any, Optional

import aiosqlite

from app.config import SQLITE_PATH

_SCHEMA = """
CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    workspace_id TEXT NOT NULL,
    ts REAL NOT NULL,
    event_type TEXT NOT NULL,
    actor TEXT NOT NULL,
    detail TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ingest_status (
    workspace_id TEXT NOT NULL,
    document_id TEXT NOT NULL,
    stage TEXT NOT NULL,
    status TEXT NOT NULL,
    detail TEXT,
    updated_at REAL NOT NULL,
    PRIMARY KEY (workspace_id, document_id, stage)
);
"""

_db: Optional[aiosqlite.Connection] = None


async def init_db() -> None:
    global _db
    _db = await aiosqlite.connect(SQLITE_PATH)
    await _db.executescript(_SCHEMA)
    await _db.commit()


async def close_db() -> None:
    global _db
    if _db is not None:
        await _db.close()
        _db = None


def _conn() -> aiosqlite.Connection:
    if _db is None:
        raise RuntimeError("DB not initialised. Call init_db() at startup.")
    return _db


async def audit_event(workspace_id: str, event_type: str, actor: str, detail: dict[str, Any]) -> None:
    conn = _conn()
    await conn.execute(
        "INSERT INTO audit_log (workspace_id, ts, event_type, actor, detail) VALUES (?, ?, ?, ?, ?)",
        (workspace_id, time.time(), event_type, actor, json.dumps(detail)),
    )
    await conn.commit()


async def get_audit_log(workspace_id: str, limit: int = 500) -> list[dict[str, Any]]:
    conn = _conn()
    cursor = await conn.execute(
        "SELECT id, workspace_id, ts, event_type, actor, detail FROM audit_log "
        "WHERE workspace_id = ? ORDER BY id ASC LIMIT ?",
        (workspace_id, limit),
    )
    rows = await cursor.fetchall()
    return [
        {
            "id": r[0],
            "workspace_id": r[1],
            "ts": r[2],
            "event_type": r[3],
            "actor": r[4],
            "detail": json.loads(r[5]),
        }
        for r in rows
    ]


async def set_ingest_stage(workspace_id: str, document_id: str, stage: str, status: str, detail: str = "") -> None:
    conn = _conn()
    await conn.execute(
        "INSERT INTO ingest_status (workspace_id, document_id, stage, status, detail, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(workspace_id, document_id, stage) DO UPDATE SET status=excluded.status, "
        "detail=excluded.detail, updated_at=excluded.updated_at",
        (workspace_id, document_id, stage, status, detail, time.time()),
    )
    await conn.commit()


async def get_ingest_status(workspace_id: str, document_id: str) -> list[dict[str, Any]]:
    conn = _conn()
    cursor = await conn.execute(
        "SELECT stage, status, detail, updated_at FROM ingest_status "
        "WHERE workspace_id = ? AND document_id = ? ORDER BY updated_at ASC",
        (workspace_id, document_id),
    )
    rows = await cursor.fetchall()
    return [{"stage": r[0], "status": r[1], "detail": r[2], "updated_at": r[3]} for r in rows]


async def get_all_ingest_status(workspace_id: str) -> dict[str, list[dict[str, Any]]]:
    conn = _conn()
    cursor = await conn.execute(
        "SELECT document_id, stage, status, detail, updated_at FROM ingest_status WHERE workspace_id = ?",
        (workspace_id,),
    )
    rows = await cursor.fetchall()
    out: dict[str, list[dict[str, Any]]] = {}
    for doc_id, stage, status, detail, updated_at in rows:
        out.setdefault(doc_id, []).append(
            {"stage": stage, "status": status, "detail": detail, "updated_at": updated_at}
        )
    return out
