"""
Unit and Flask route tests for F5 (FIFO ClaimQueue + Reviewer Login)
and F6 (LIFO UndoStack + Index Restoration).
"""

from app import create_app
from dsa.queue import ClaimQueue
from dsa.stack import UndoStack


def test_claim_queue_fifo_and_empty_behavior():
    q = ClaimQueue()
    assert q.is_empty() is True
    assert len(q) == 0
    assert q.peek() is None
    assert q.dequeue() is None

    q.enqueue({"claim_id": "CLM-001", "item_id": "CF-019"})
    q.enqueue({"claim_id": "CLM-002", "item_id": "CF-019"})
    q.enqueue({"claim_id": "CLM-003", "item_id": "CF-011"})

    assert len(q) == 3
    assert q.peek()["claim_id"] == "CLM-001"
    assert q.dequeue()["claim_id"] == "CLM-001"
    assert q.dequeue()["claim_id"] == "CLM-002"
    assert q.dequeue()["claim_id"] == "CLM-003"
    assert q.dequeue() is None
    assert q.is_empty() is True


def test_undo_stack_lifo_and_empty_behavior():
    s = UndoStack()
    assert s.is_empty() is True
    assert len(s) == 0
    assert s.peek() is None
    assert s.pop() is None

    s.push({"id": "CF-001"})
    s.push({"id": "CF-002"})
    s.push({"id": "CF-003"})

    assert len(s) == 3
    assert s.peek()["id"] == "CF-003"
    assert s.pop()["id"] == "CF-003"
    assert s.pop()["id"] == "CF-002"
    assert s.pop()["id"] == "CF-001"
    assert s.pop() is None
    assert s.is_empty() is True


def test_f5_claims_and_reviewer_workflow(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "test-secret-pass")
    test_db = str(tmp_path / "f5_claims.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # Private reviewer route redirects when not logged in
    unauth = client.get("/reviewer", follow_redirects=False)
    assert unauth.status_code == 302
    assert "/reviewer/login" in unauth.headers["Location"]

    # Wrong password is rejected
    bad_login = client.post("/reviewer/login", data={"password": "wrong"})
    assert bad_login.status_code == 401

    # Submit a new claim on CF-019 (seeded already has CLM-001 and CLM-002 on CF-019)
    claim_page = client.get("/claims?item_id=CF-019")
    assert claim_page.status_code == 200
    assert b"Claim this item" in claim_page.data
    assert b"Your name" in claim_page.data
    assert b"Proof of ownership" in claim_page.data
    assert b"Send claim" in claim_page.data

    submit_res = client.post(
        "/claims",
        data={
            "item_id": "CF-019",
            "claimant_alias": "Student-Z999",
            "proof_note": "Blue steel bottle with small scratch on cap",
        },
        follow_redirects=True,
    )
    assert submit_res.status_code == 200
    assert b"CLM-004" in submit_res.data
    assert len(flask_app.config["CLAIM_QUEUE"]) == 4

    # Item remains open before reviewer approval
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-019")["status"] == "open"

    # Log in as reviewer
    login_res = client.post(
        "/reviewer/login",
        data={"password": "test-secret-pass"},
        follow_redirects=True,
    )
    assert login_res.status_code == 200
    assert b"CLM-001" in login_res.data

    # Reject CLM-001 (front of queue): CF-019 stays open
    client.post("/reviewer/process", data={"decision": "reject"})
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-019")["status"] == "open"
    assert flask_app.config["CLAIM_QUEUE"].peek()["claim_id"] == "CLM-002"

    # Approve CLM-002 (next in FIFO): CF-019 becomes returned & removed from match index
    client.post("/reviewer/process", data={"decision": "approve"})
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-019")["status"] == "returned"
    water_found = flask_app.config["FOUND_CATEGORY_TABLE"].get_all("water bottles")
    assert water_found.find_by_id("CF-019") is None

    # Process remaining two claims (CLM-003 on CF-011, then CLM-004 on already-returned CF-019)
    client.post("/reviewer/process", data={"decision": "reject"})
    res_dup = client.post(
        "/reviewer/process", data={"decision": "approve"}, follow_redirects=True
    )
    assert b"already returned" in res_dup.data

    # Empty queue handling
    empty_res = client.post(
        "/reviewer/process", data={"decision": "approve"}, follow_redirects=True
    )
    assert b"claim queue is empty" in empty_res.data

    # Rebuild from SQLite preserves empty pending queue & processed history
    rebuilt_app = create_app(test_db)
    assert len(rebuilt_app.config["CLAIM_QUEUE"]) == 0
    assert len(rebuilt_app.config["PROCESSED_CLAIMS"]) == 4
    assert rebuilt_app.config["ITEM_LIST"].find_by_id("CF-019")["status"] == "returned"


def test_f6_undo_delete_lifo_and_all_indexes(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "f6-reviewer-pass")
    test_db = str(tmp_path / "f6_undo.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # Unauthenticated delete and undo redirect to reviewer login
    unauth_del = client.post("/items/CF-001/delete", follow_redirects=False)
    assert unauth_del.status_code == 302
    assert "/reviewer/login" in unauth_del.headers["Location"]

    unauth_undo = client.post("/undo", follow_redirects=False)
    assert unauth_undo.status_code == 302
    assert "/reviewer/login" in unauth_undo.headers["Location"]

    # Sign in as reviewer
    client.post("/reviewer/login", data={"password": "f6-reviewer-pass"})

    # Empty undo stack handles cleanly
    empty_undo = client.post("/undo", follow_redirects=True)
    assert empty_undo.status_code == 200
    assert b"delete stack is empty" in empty_undo.data

    # Delete CF-001 first, then CF-009 second
    client.post("/items/CF-001/delete")
    client.post("/items/CF-009/delete")
    assert len(flask_app.config["ITEM_LIST"]) == 54
    assert len(flask_app.config["UNDO_STACK"]) == 2
    assert flask_app.config["ID_TABLE"].get("CF-009") is None

    # First undo restores CF-009 (LIFO) and updates all indexes
    undo_1 = client.post("/undo", follow_redirects=True)
    assert undo_1.status_code == 200
    assert b"CF-009" in undo_1.data
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-009") is not None
    assert flask_app.config["ID_TABLE"].get("CF-009") is not None
    assert len(flask_app.config["NAME_TABLE"].get_all("black usb drive")) == 3
    assert (
        flask_app.config["FOUND_CATEGORY_TABLE"]
        .get_all("electronics")
        .find_by_id("CF-009")
        is not None
    )

    # Rebuild from SQLite still retains CF-001 on the persisted undo stack
    rebuilt_app = create_app(test_db)
    assert len(rebuilt_app.config["UNDO_STACK"]) == 1
    assert rebuilt_app.config["UNDO_STACK"].peek()["id"] == "CF-001"
    rebuilt_client = rebuilt_app.test_client()
    rebuilt_client.post("/reviewer/login", data={"password": "f6-reviewer-pass"})
    rebuilt_client.post("/undo")
    assert rebuilt_app.config["ITEM_LIST"].find_by_id("CF-001") is not None
    assert rebuilt_app.config["ID_TABLE"].get("CF-001") is not None
