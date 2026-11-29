"""SQLite storage for the PayGuard sample shop."""

from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "data" / "payguard.sqlite3"


def _path(db_path: str | Path | None) -> Path:
    return Path(db_path or os.getenv("PAYGUARD_DB_PATH") or DEFAULT_DB_PATH)


def _connect(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = _path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path: str | Path | None = None) -> None:
    with closing(_connect(db_path)) as connection, connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL,
                variant TEXT NOT NULL CHECK (variant IN ('flawed', 'fixed')),
                request_id TEXT NOT NULL,
                partner_code TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK (amount > 0),
                status TEXT NOT NULL CHECK (status IN ('PENDING', 'PAID')),
                created_at TEXT NOT NULL,
                paid_at TEXT
            );
            CREATE TABLE IF NOT EXISTS demo_runs (
                run_id TEXT PRIMARY KEY,
                scenario TEXT NOT NULL,
                sent_amount INTEGER NOT NULL,
                flawed_order_id TEXT NOT NULL REFERENCES orders(order_id),
                fixed_order_id TEXT NOT NULL REFERENCES orders(order_id),
                flawed_accepted INTEGER NOT NULL,
                fixed_accepted INTEGER NOT NULL,
                flawed_reason TEXT NOT NULL,
                fixed_reason TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def create_order(
    *,
    order_id: str,
    run_id: str,
    variant: str,
    request_id: str,
    partner_code: str,
    amount: int,
    db_path: str | Path | None = None,
) -> None:
    with closing(_connect(db_path)) as connection, connection:
        connection.execute(
            """INSERT INTO orders
               (order_id, run_id, variant, request_id, partner_code, amount, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'PENDING', ?)""",
            (
                order_id,
                run_id,
                variant,
                request_id,
                partner_code,
                amount,
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_order(order_id: str, db_path: str | Path | None = None) -> dict[str, Any] | None:
    with closing(_connect(db_path)) as connection:
        row = connection.execute(
            "SELECT * FROM orders WHERE order_id = ?", (order_id,)
        ).fetchone()
    return dict(row) if row else None


def mark_paid_if_pending(order_id: str, db_path: str | Path | None = None) -> bool:
    with closing(_connect(db_path)) as connection, connection:
        result = connection.execute(
            """UPDATE orders SET status = 'PAID', paid_at = ?
               WHERE order_id = ? AND status = 'PENDING'""",
            (datetime.now(timezone.utc).isoformat(), order_id),
        )
        return result.rowcount == 1


def create_run(
    *,
    run_id: str,
    scenario: str,
    sent_amount: int,
    flawed_order_id: str,
    fixed_order_id: str,
    flawed_accepted: bool,
    fixed_accepted: bool,
    flawed_reason: str,
    fixed_reason: str,
    db_path: str | Path | None = None,
) -> None:
    with closing(_connect(db_path)) as connection, connection:
        connection.execute(
            """INSERT INTO demo_runs
               (run_id, scenario, sent_amount, flawed_order_id, fixed_order_id,
                flawed_accepted, fixed_accepted, flawed_reason, fixed_reason, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                run_id,
                scenario,
                sent_amount,
                flawed_order_id,
                fixed_order_id,
                int(flawed_accepted),
                int(fixed_accepted),
                flawed_reason,
                fixed_reason,
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_run(run_id: str, db_path: str | Path | None = None) -> dict[str, Any] | None:
    with closing(_connect(db_path)) as connection:
        row = connection.execute(
            "SELECT * FROM demo_runs WHERE run_id = ?", (run_id,)
        ).fetchone()
    return dict(row) if row else None
