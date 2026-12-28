"""
Step 9: Comprehensive audit and edge-case integration tests covering all
PDF and AGENTS.md requirements.
"""

import ast
import pathlib
import re

from app import app as wsgi_app
from app import create_app


def test_dsa_restrictions_and_sql_rules():
    forbidden_names = {"dict", "set", "deque", "sorted", "heapq", "bisect"}

    for path in sorted(pathlib.Path("dsa").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                assert node.id not in forbidden_names, f"{path}: forbidden {node.id}"
            if isinstance(node, ast.Attribute):
                assert node.attr != "sort", f"{path}: forbidden .sort()"
            assert not isinstance(node, (ast.Dict, ast.Set)), f"{path}: forbidden literal"
            if path.name != "hash_table.py":
                assert not isinstance(node, ast.List), f"{path}: unexpected list literal"

    db_source = pathlib.Path("db.py").read_text(encoding="utf-8").upper()
    assert "LIKE" not in db_source
    assert "ORDER BY" not in db_source


def test_seed_data_has_no_phone_numbers_or_emails():
    seed_source = pathlib.Path("seed.py").read_text(encoding="utf-8")
    # Ensure no 10-digit phone numbers or @ email addresses exist in seed data
    assert re.search(r"\b\d{10}\b", seed_source) is None
    assert "@" not in seed_source


def test_wsgi_entrypoint_exists():
    assert wsgi_app is not None


def test_full_end_to_end_edge_cases(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "audit-pass-123")
    monkeypatch.setenv("SECRET_KEY", "audit-secret-key")

    test_db = str(tmp_path / "audit.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # 1. Auto-seed >= 50 records with real collisions
    assert len(flask_app.config["ITEM_LIST"]) >= 50
    assert flask_app.config["ID_TABLE"].collisions > 0
    assert flask_app.config["NAME_TABLE"].collisions > 0

    # 2. Unsuccessful searches (linear + hash)
    lin_miss = client.get("/search?mode=linear&search_by=name&query=QuantumFluxItem")
    assert b"No items matched" in lin_miss.data

    hash_miss = client.get("/search?mode=hash&lookup_by=id&hash_query=CF-9999")
    assert b"missing key handled cleanly" in hash_miss.data

    # 3. No-match case (F4)
    no_match = client.get("/matches?item_id=CF-056")
    assert b"No potential matches found" in no_match.data
    assert b"not proof of ownership" in no_match.data

    # 4. Public Browse page notice & protection of edit/delete/undo
    browse = client.get("/")
    assert b"Editing, deleting, undo and claim review need reviewer sign-in on the Reviewer page." in browse.data
    assert b"Reviewer Sign In" in browse.data
    assert b"Undo Last Delete" not in browse.data
    assert b"Claim this item" in browse.data

    assert client.get("/items/CF-019/edit", follow_redirects=False).status_code == 302
    assert client.post("/items/CF-019/delete", follow_redirects=False).status_code == 302
    assert client.post("/undo", follow_redirects=False).status_code == 302

    # Sign in as reviewer for management actions + claim queue
    client.post("/reviewer/login", data={"password": "audit-pass-123"})

    auth_browse = client.get("/")
    assert b"Undo Last Delete" in auth_browse.data
    assert b"Reviewer Sign In" not in auth_browse.data

    # 5. Empty stack undo (F6)
    empty_undo = client.post("/undo", follow_redirects=True)
    assert b"delete stack is empty" in empty_undo.data

    # 6. Delete found item & undo restores all indexes including FOUND_CATEGORY_TABLE
    client.post("/items/CF-019/delete")
    assert flask_app.config["ID_TABLE"].get("CF-019") is None
    assert (
        flask_app.config["FOUND_CATEGORY_TABLE"]
        .get_all("water bottles")
        .find_by_id("CF-019")
        is None
    )

    client.post("/undo")
    assert flask_app.config["ID_TABLE"].get("CF-019") is not None
    assert (
        flask_app.config["FOUND_CATEGORY_TABLE"]
        .get_all("water bottles")
        .find_by_id("CF-019")
        is not None
    )

    # 7. Reviewer claim queue + logout + empty queue handling (F5)
    # Drain the 3 seeded claims in FIFO order
    client.post("/reviewer/process", data={"decision": "reject"})
    client.post("/reviewer/process", data={"decision": "approve"})
    client.post("/reviewer/process", data={"decision": "reject"})
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-019")["status"] == "returned"

    # Empty queue process does not crash
    empty_q = client.post(
        "/reviewer/process", data={"decision": "reject"}, follow_redirects=True
    )
    assert b"claim queue is empty" in empty_q.data

    # Logout blocks access to /reviewer and management routes again
    client.post("/reviewer/logout")
    assert client.get("/reviewer", follow_redirects=False).status_code == 302
    assert client.post("/reviewer/process", data={"decision": "approve"}).status_code == 302
    assert client.post("/items/CF-001/delete", follow_redirects=False).status_code == 302
