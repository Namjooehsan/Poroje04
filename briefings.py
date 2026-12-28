"""Persistence helpers for user-requested market briefing samples.

This module stores generated samples locally using SQLite. Configure
BRIEFINGS_DB_PATH to point at a durable mounted volume in hosted deployments.
"""
import json
import os
import sqlite3
from pathlib import Path


def save_briefing(briefing_id, user_id, chat_id, symbols, report_text, data,
                  created_at, database_path=None):
    path = database_path or os.getenv("BRIEFINGS_DB_PATH", "data/briefings.sqlite3")
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS briefings (
                id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                chat_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                symbols_json TEXT NOT NULL,
                report_text TEXT NOT NULL,
                source_payload_json TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO briefings
                (id, user_id, chat_id, created_at, symbols_json,
                 report_text, source_payload_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(briefing_id), str(user_id), str(chat_id), created_at,
                json.dumps(symbols, ensure_ascii=False),
                report_text,
                json.dumps(data, ensure_ascii=False, separators=(",", ":")),
            ),
        )
    return str(briefing_id)
