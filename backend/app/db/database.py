"""SQLite + JSON storage for strategies, scenarios, and audit logs."""
import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from app.models.schemas import (
    StrategyCreate,
    StrategyUpdate,
    ScenarioCreate,
    ScenarioUpdate,
    CriteriaWeights,
)


def _get_db_path() -> Path:
    return Path(__file__).parent.parent.parent / "aicogov.db"


def get_db():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(str(_get_db_path()), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they do not exist."""
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS strategies (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            censorship_level TEXT,
            metadata TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS scenarios (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            description TEXT,
            regulatory_pressure TEXT,
            public_sentiment TEXT,
            regional_context TEXT,
            criteria_weights TEXT,
            created_at TEXT,
            updated_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id TEXT PRIMARY KEY,
            timestamp TEXT NOT NULL,
            user_role TEXT,
            action TEXT NOT NULL,
            scenario_id TEXT,
            scenario_name TEXT,
            strategy_ids TEXT,
            results_summary TEXT,
            explanation_snippet TEXT,
            recommendation TEXT
        )
    """)
    conn.commit()
    conn.close()


class StrategyStore:
    """CRUD for strategies (JSON metadata stored in DB)."""

    @staticmethod
    def create(data: StrategyCreate) -> dict:
        conn = get_db()
        cur = conn.cursor()
        id_ = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        metadata_json = json.dumps(data.metadata or {})
        cur.execute(
            """INSERT INTO strategies (id, name, description, censorship_level, metadata, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (id_, data.name, data.description, data.censorship_level, metadata_json, now, now),
        )
        conn.commit()
        conn.close()
        return StrategyStore.get(id_)

    @staticmethod
    def get(id: str) -> Optional[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM strategies WHERE id = ?", (id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        return _row_to_strategy(row)

    @staticmethod
    def list_all() -> list[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM strategies ORDER BY created_at DESC")
        rows = cur.fetchall()
        conn.close()
        return [_row_to_strategy(r) for r in rows]

    @staticmethod
    def update(id: str, data: StrategyUpdate) -> Optional[dict]:
        existing = StrategyStore.get(id)
        if not existing:
            return None
        conn = get_db()
        cur = conn.cursor()
        now = datetime.utcnow().isoformat()
        name = data.name if data.name is not None else existing["name"]
        description = data.description if data.description is not None else existing["description"]
        level = data.censorship_level if data.censorship_level is not None else existing["censorship_level"]
        meta = data.metadata if data.metadata is not None else existing.get("metadata") or {}
        meta_json = json.dumps(meta)
        cur.execute(
            """UPDATE strategies SET name = ?, description = ?, censorship_level = ?, metadata = ?, updated_at = ?
               WHERE id = ?""",
            (name, description, level, meta_json, now, id),
        )
        conn.commit()
        conn.close()
        return StrategyStore.get(id)

    @staticmethod
    def delete(id: str) -> bool:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM strategies WHERE id = ?", (id,))
        deleted = cur.rowcount > 0
        conn.commit()
        conn.close()
        return deleted


def _row_to_strategy(row) -> dict:
    meta = row["metadata"]
    if isinstance(meta, str):
        try:
            meta = json.loads(meta)
        except Exception:
            meta = {}
    return {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "censorship_level": row["censorship_level"],
        "metadata": meta,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


class ScenarioStore:
    """CRUD for scenarios."""

    @staticmethod
    def create(data: ScenarioCreate) -> dict:
        conn = get_db()
        cur = conn.cursor()
        id_ = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        weights = data.criteria_weights.model_dump()
        weights_json = json.dumps(weights)
        cur.execute(
            """INSERT INTO scenarios (id, name, description, regulatory_pressure, public_sentiment,
               regional_context, criteria_weights, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                id_,
                data.name,
                data.description or "",
                data.regulatory_pressure.value,
                data.public_sentiment.value,
                data.regional_context or "",
                weights_json,
                now,
                now,
            ),
        )
        conn.commit()
        conn.close()
        return ScenarioStore.get(id_)

    @staticmethod
    def get(id: str) -> Optional[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM scenarios WHERE id = ?", (id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        return _row_to_scenario(row)

    @staticmethod
    def list_all() -> list[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM scenarios ORDER BY created_at DESC")
        rows = cur.fetchall()
        conn.close()
        return [_row_to_scenario(r) for r in rows]

    @staticmethod
    def update(id: str, data: ScenarioUpdate) -> Optional[dict]:
        existing = ScenarioStore.get(id)
        if not existing:
            return None
        conn = get_db()
        cur = conn.cursor()
        now = datetime.utcnow().isoformat()
        name = data.name if data.name is not None else existing["name"]
        desc = data.description if data.description is not None else existing.get("description") or ""
        reg = data.regulatory_pressure.value if data.regulatory_pressure is not None else existing["regulatory_pressure"]
        sent = data.public_sentiment.value if data.public_sentiment is not None else existing["public_sentiment"]
        region = data.regional_context if data.regional_context is not None else existing.get("regional_context") or ""
        weights = data.criteria_weights.model_dump() if data.criteria_weights is not None else existing["criteria_weights"]
        weights_json = json.dumps(weights)
        cur.execute(
            """UPDATE scenarios SET name = ?, description = ?, regulatory_pressure = ?, public_sentiment = ?,
               regional_context = ?, criteria_weights = ?, updated_at = ? WHERE id = ?""",
            (name, desc, reg, sent, region, weights_json, now, id),
        )
        conn.commit()
        conn.close()
        return ScenarioStore.get(id)

    @staticmethod
    def delete(id: str) -> bool:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM scenarios WHERE id = ?", (id,))
        deleted = cur.rowcount > 0
        conn.commit()
        conn.close()
        return deleted


def _row_to_scenario(row) -> dict:
    w = row["criteria_weights"]
    if isinstance(w, str):
        try:
            w = json.loads(w)
        except Exception:
            w = {"revenue": 0.25, "user_satisfaction": 0.25, "legal_risk": 0.25, "brand_reputation": 0.25}
    return {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "regulatory_pressure": row["regulatory_pressure"],
        "public_sentiment": row["public_sentiment"],
        "regional_context": row["regional_context"],
        "criteria_weights": w,
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


class AuditStore:
    """Append-only audit log."""

    @staticmethod
    def append(entry: dict) -> dict:
        conn = get_db()
        cur = conn.cursor()
        id_ = entry.get("id") or str(uuid.uuid4())
        strategy_ids_json = json.dumps(entry.get("strategy_ids") or [])
        results_json = json.dumps(entry.get("results_summary") or {}) if entry.get("results_summary") else "{}"
        cur.execute(
            """INSERT INTO audit_logs (id, timestamp, user_role, action, scenario_id, scenario_name,
               strategy_ids, results_summary, explanation_snippet, recommendation)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                id_,
                entry.get("timestamp", datetime.utcnow().isoformat()),
                entry.get("user_role"),
                entry.get("action", "unknown"),
                entry.get("scenario_id"),
                entry.get("scenario_name"),
                strategy_ids_json,
                results_json,
                entry.get("explanation_snippet"),
                entry.get("recommendation"),
            ),
        )
        conn.commit()
        conn.close()
        entry["id"] = id_
        return entry

    @staticmethod
    def list_all(limit: int = 100) -> list[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC LIMIT ?", (limit,))
        rows = cur.fetchall()
        conn.close()
        return [_row_to_audit(r) for r in rows]

    @staticmethod
    def get(id: str) -> Optional[dict]:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM audit_logs WHERE id = ?", (id,))
        row = cur.fetchone()
        conn.close()
        if not row:
            return None
        return _row_to_audit(row)


def _row_to_audit(row) -> dict:
    try:
        strategy_ids = json.loads(row["strategy_ids"]) if row["strategy_ids"] else []
    except Exception:
        strategy_ids = []
    try:
        results = json.loads(row["results_summary"]) if row["results_summary"] else {}
    except Exception:
        results = {}
    return {
        "id": row["id"],
        "timestamp": row["timestamp"],
        "user_role": row["user_role"],
        "action": row["action"],
        "scenario_id": row["scenario_id"],
        "scenario_name": row["scenario_name"],
        "strategy_ids": strategy_ids,
        "results_summary": results,
        "explanation_snippet": row["explanation_snippet"],
        "recommendation": row["recommendation"],
    }
