"""
db.py - Simple SQLite storage helpers for CampusFind.

Important rule:
SQLite is ONLY used to save and reload records.
All searching, sorting, matching, queueing, and undo logic happen
inside the custom data structures in dsa/, never in SQL queries.
"""

import os
import sqlite3


def get_db_path():
    """Return the SQLite database file path from environment or default."""
    return os.environ.get("DATABASE_PATH", "campusfind.db")


def get_connection(db_path=None):
    """Open a connection to the SQLite database with row access by column name."""
    path = db_path or get_db_path()
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_item(row):
    """Convert one SQLite row from the items table into a plain record dictionary."""
    return {
        "id": row["id"],
        "item_name": row["item_name"],
        "category": row["category"],
        "description": row["description"],
        "location": row["location"],
        "date": row["date"],
        "report_type": row["report_type"],
        "status": row["status"],
    }


def _row_to_claim(row):
    """Convert one SQLite row from the claims table into a plain claim dictionary."""
    return {
        "claim_id": row["claim_id"],
        "item_id": row["item_id"],
        "claimant_alias": row["claimant_alias"],
        "proof_note": row["proof_note"],
        "submitted_at": row["submitted_at"],
        "status": row["status"],
    }


def init_db(db_path=None):
    """Create the items, claims, and deleted_items tables if they do not exist."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()

        # Table for active lost and found items
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id TEXT PRIMARY KEY,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                date TEXT NOT NULL,
                report_type TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )

        # Table for user claims on found items
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS claims (
                claim_id TEXT PRIMARY KEY,
                item_id TEXT NOT NULL,
                claimant_alias TEXT NOT NULL,
                proof_note TEXT NOT NULL,
                submitted_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )

        # Table to persist deleted items so the undo stack survives restarts
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS deleted_items (
                stack_seq INTEGER PRIMARY KEY AUTOINCREMENT,
                id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                date TEXT NOT NULL,
                report_type TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )

        conn.commit()
    finally:
        conn.close()


def count_items(db_path=None):
    """Return total number of saved records in the items table."""
    conn = get_connection(db_path)
    try:
        row = conn.execute("SELECT COUNT(*) AS total FROM items").fetchone()
        return row["total"]
    finally:
        conn.close()


def load_all_items(db_path=None):
    """Load all item records from SQLite without filtering or sorting in SQL."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT id, item_name, category, description, location, date, report_type, status
            FROM items
            """
        ).fetchall()
        records = []
        for row in rows:
            records.append(_row_to_item(row))
        return records
    finally:
        conn.close()


def insert_item(item, db_path=None):
    """Save a single new item record into SQLite."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO items (id, item_name, category, description, location, date, report_type, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["item_name"],
                item["category"],
                item["description"],
                item["location"],
                item["date"],
                item["report_type"],
                item["status"],
            ),
        )
        conn.commit()
    finally:
        conn.close()


def update_item(item, db_path=None):
    """Update an existing item record in SQLite by exact primary key."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            UPDATE items
            SET item_name = ?, category = ?, description = ?, location = ?,
                date = ?, report_type = ?, status = ?
            WHERE id = ?
            """,
            (
                item["item_name"],
                item["category"],
                item["description"],
                item["location"],
                item["date"],
                item["report_type"],
                item["status"],
                item["id"],
            ),
        )
        conn.commit()
    finally:
        conn.close()


def delete_item(item_id, db_path=None):
    """Delete an item record from SQLite by exact primary key."""
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()
    finally:
        conn.close()


def load_all_claims(db_path=None):
    """Load all claim records from SQLite without filtering or sorting in SQL."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT claim_id, item_id, claimant_alias, proof_note, submitted_at, status
            FROM claims
            """
        ).fetchall()
        claims = []
        for row in rows:
            claims.append(_row_to_claim(row))
        return claims
    finally:
        conn.close()


def insert_claim(claim, db_path=None):
    """Save a new claim record into SQLite."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            """
            INSERT INTO claims (claim_id, item_id, claimant_alias, proof_note, submitted_at, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                claim["claim_id"],
                claim["item_id"],
                claim["claimant_alias"],
                claim["proof_note"],
                claim["submitted_at"],
                claim["status"],
            ),
        )
        conn.commit()
    finally:
        conn.close()


def update_claim_status(claim_id, new_status, db_path=None):
    """Update a claim's status in SQLite by exact claim_id."""
    conn = get_connection(db_path)
    try:
        conn.execute(
            "UPDATE claims SET status = ? WHERE claim_id = ?",
            (new_status, claim_id),
        )
        conn.commit()
    finally:
        conn.close()


def load_all_deleted_items(db_path=None):
    """Load deleted item snapshots from SQLite in insertion order."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            """
            SELECT stack_seq, id, item_name, category, description, location, date, report_type, status
            FROM deleted_items
            """
        ).fetchall()
        deleted = []
        for row in rows:
            item = _row_to_item(row)
            item["stack_seq"] = row["stack_seq"]
            deleted.append(item)
        return deleted
    finally:
        conn.close()


def push_deleted_item_db(item, db_path=None):
    """Save a deleted item snapshot to deleted_items and return its stack_seq."""
    conn = get_connection(db_path)
    try:
        cursor = conn.execute(
            """
            INSERT INTO deleted_items (id, item_name, category, description, location, date, report_type, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["item_name"],
                item["category"],
                item["description"],
                item["location"],
                item["date"],
                item["report_type"],
                item["status"],
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def remove_deleted_item_db(stack_seq, db_path=None):
    """Remove a restored item snapshot from deleted_items by exact stack_seq."""
    conn = get_connection(db_path)
    try:
        conn.execute("DELETE FROM deleted_items WHERE stack_seq = ?", (stack_seq,))
        conn.commit()
    finally:
        conn.close()
