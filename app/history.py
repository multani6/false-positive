import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_DB_PATH = Path("data/history.db")


def get_db_path() -> Path:
    raw = os.getenv("FALSE_POSITIVE_DB", "").strip()
    return Path(raw) if raw else DEFAULT_DB_PATH


def init_db(db_path: Path | None = None) -> Path:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_code TEXT NOT NULL,
                tournament_code TEXT,
                team_name TEXT,
                final_score INTEGER NOT NULL,
                final_health INTEGER NOT NULL,
                tokens_left INTEGER NOT NULL,
                rounds_total INTEGER NOT NULL,
                team_correct_count INTEGER NOT NULL,
                model_correct_count INTEGER NOT NULL,
                history_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    return path


def save_match_history(
    *,
    room_code: str,
    score: int,
    health: int,
    tokens: int,
    history: list[dict[str, Any]],
    tournament_code: str | None = None,
    team_name: str | None = None,
    db_path: Path | None = None,
) -> int:
    path = init_db(db_path)
    rounds_total = len(history)
    team_correct_count = sum(1 for item in history if item.get("team_correct"))
    model_correct_count = sum(1 for item in history if item.get("model_correct"))
    now_iso = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO matches (
                room_code, tournament_code, team_name,
                final_score, final_health, tokens_left,
                rounds_total, team_correct_count, model_correct_count,
                history_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                room_code,
                tournament_code,
                team_name,
                int(score),
                int(health),
                int(tokens),
                rounds_total,
                team_correct_count,
                model_correct_count,
                json.dumps(history, ensure_ascii=False),
                now_iso,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_recent_matches(limit: int = 20, db_path: Path | None = None) -> list[dict[str, Any]]:
    path = init_db(db_path)
    safe_limit = max(1, min(int(limit), 100))
    with sqlite3.connect(path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT id, room_code, tournament_code, team_name,
                   final_score, final_health, tokens_left,
                   rounds_total, team_correct_count, model_correct_count,
                   created_at
            FROM matches
            ORDER BY id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()
    return [dict(row) for row in rows]
