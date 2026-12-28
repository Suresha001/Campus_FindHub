"""
Unit and Flask route tests for F1 (LinkedList + Add, View, Edit, Delete).
"""

from app import create_app
from dsa.linked_list import LinkedList


def _sample_item(item_id, name="Test Item"):
    return {
        "id": item_id,
        "item_name": name,
        "category": "Electronics",
        "description": "Synthetic test description",
        "location": "Main Library",
        "date": "2026-12-27",
        "report_type": "lost",
        "status": "open",
    }


def test_linked_list_crud_operations():
    ll = LinkedList()
    assert ll.is_empty() is True
    assert len(ll) == 0
    assert ll.next_id() == "CF-001"

    ll.append(_sample_item("CF-001", "First"))
    ll.append(_sample_item("CF-002", "Second"))
    ll.append(_sample_item("CF-003", "Third"))

    assert ll.is_empty() is False
    assert len(ll) == 3
    assert ll.next_id() == "CF-004"

    # Find existing and missing
    assert ll.find_by_id("CF-002")["item_name"] == "Second"
    assert ll.find_by_id("CF-999") is None

    # Update existing and missing
    updated = ll.update_by_id("CF-002", {"item_name": "Updated Second"})
    assert updated["item_name"] == "Updated Second"
    assert ll.update_by_id("CF-999", {"item_name": "Nope"}) is None

    # Delete middle, head, tail, and missing
    assert ll.delete_by_id("CF-999") is None
    assert ll.delete_by_id("CF-002")["id"] == "CF-002"
    assert ll.delete_by_id("CF-001")["id"] == "CF-001"
    assert ll.delete_by_id("CF-003")["id"] == "CF-003"
    assert ll.is_empty() is True
    assert len(ll) == 0


def test_f1_flask_routes_add_view_edit_delete(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "f1-reviewer-pass")
    test_db = str(tmp_path / "f1_routes.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # Home page shows auto-seeded records and reviewer notice when signed out
    home_res = client.get("/")
    assert home_res.status_code == 200
    assert b"CF-001" in home_res.data
    assert b"Claim this item" in home_res.data
    assert b"Undo Last Delete" not in home_res.data
    assert len(flask_app.config["ITEM_LIST"]) == 56

    # Invalid submit returns 400
    bad_res = client.post("/report", data={"item_name": ""})
    assert bad_res.status_code == 400

    # Add a new item (CF-057) without needing login
    add_res = client.post(
        "/report",
        data={
            "report_type": "lost",
            "item_name": "Silver Pen",
            "category": "Accessories",
            "location": "Lecture Hall A",
            "date": "2026-12-27",
            "description": "Metallic ballpoint pen",
        },
        follow_redirects=True,
    )
    assert add_res.status_code == 200
    assert b"CF-057" in add_res.data
    assert b"Silver Pen" in add_res.data

    # View item detail without needing login
    view_res = client.get("/items/CF-057")
    assert view_res.status_code == 200
    assert b"Metallic ballpoint pen" in view_res.data

    # Unauthenticated edit and delete must redirect to reviewer login
    unauth_edit = client.post(
        "/items/CF-057/edit",
        data={"item_name": "Hacked"},
        follow_redirects=False,
    )
    assert unauth_edit.status_code == 302
    assert "/reviewer/login" in unauth_edit.headers["Location"]

    unauth_del = client.post("/items/CF-057/delete", follow_redirects=False)
    assert unauth_del.status_code == 302
    assert "/reviewer/login" in unauth_del.headers["Location"]
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-057") is not None

    # Sign in as reviewer to edit and delete
    client.post("/reviewer/login", data={"password": "f1-reviewer-pass"})

    # Edit item
    edit_res = client.post(
        "/items/CF-057/edit",
        data={
            "report_type": "lost",
            "item_name": "Silver Fountain Pen",
            "category": "Accessories",
            "location": "Main Library",
            "date": "2026-12-27",
            "description": "Updated metallic pen",
        },
        follow_redirects=True,
    )
    assert edit_res.status_code == 200
    assert b"Silver Fountain Pen" in edit_res.data

    # Verify persistence across app rebuild from SQLite
    rebuilt_app = create_app(test_db)
    rebuilt_item = rebuilt_app.config["ITEM_LIST"].find_by_id("CF-057")
    assert rebuilt_item is not None
    assert rebuilt_item["item_name"] == "Silver Fountain Pen"

    # Delete item as reviewer
    del_res = client.post("/items/CF-057/delete", follow_redirects=True)
    assert del_res.status_code == 200
    assert flask_app.config["ITEM_LIST"].find_by_id("CF-057") is None
