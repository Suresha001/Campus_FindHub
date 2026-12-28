"""
Unit and Flask route tests for F4 (Category Hash Table & Match Suggestions).
"""

from app import create_app
from dsa.hash_table import HashTable
from dsa.matching import find_potential_matches, index_found_item


def test_matching_rules_and_no_match_case():
    category_table = HashTable(capacity=11)

    found_strong = {
        "id": "CF-101",
        "item_name": "Blue Water Bottle",
        "category": "Water Bottles",
        "location": "Sports Complex",
        "date": "2026-12-08",
        "report_type": "found",
        "status": "open",
    }
    found_partial = {
        "id": "CF-102",
        "item_name": "Red Thermos Flask",
        "category": "Water Bottles",
        "location": "Cafeteria",
        "date": "2026-12-09",
        "report_type": "found",
        "status": "open",
    }
    found_returned = {
        "id": "CF-103",
        "item_name": "Blue Water Bottle",
        "category": "Water Bottles",
        "location": "Sports Complex",
        "date": "2026-12-08",
        "report_type": "found",
        "status": "returned",
    }
    lost_query = {
        "id": "CF-201",
        "item_name": "Blue Water Bottle",
        "category": "Water Bottles",
        "location": "Sports Complex",
        "date": "2026-12-08",
        "report_type": "lost",
        "status": "open",
    }

    for item in (found_strong, found_partial, found_returned, lost_query):
        index_found_item(category_table, item)

    suggestions, checked = find_potential_matches(lost_query, category_table)
    assert checked == 2
    assert len(suggestions) == 2

    items_with_reasons = [s for s in suggestions]
    assert items_with_reasons[0].item["id"] == "CF-101"
    assert "Similar name" in items_with_reasons[0].reasons_text
    assert "Same/similar location" in items_with_reasons[0].reasons_text
    assert "Same date" in items_with_reasons[0].reasons_text
    assert items_with_reasons[1].item["id"] == "CF-102"
    assert "Date within 1 day(s)" in items_with_reasons[1].reasons_text

    # No-match case: different category or unrelated rules
    lost_no_match = {
        "id": "CF-202",
        "item_name": "Titanium Keyring Flashlight",
        "category": "Keys",
        "location": "Observatory Roof",
        "date": "2026-12-23",
        "report_type": "lost",
        "status": "open",
    }
    no_suggestions, checked_empty = find_potential_matches(lost_no_match, category_table)
    assert checked_empty == 0
    assert len(no_suggestions) == 0


def test_f4_matches_route_and_sync(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "f4-reviewer-pass")
    test_db = str(tmp_path / "f4_matches.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # Known match case: CF-020 (lost Blue Water Bottle) should match CF-019
    res = client.get("/matches?item_id=CF-020")
    assert res.status_code == 200
    assert b"not proof of ownership" in res.data
    assert b"CF-019" in res.data
    assert b"Similar name" in res.data

    # Known no-match case: CF-055 (Titanium Keyring Flashlight)
    res_none = client.get("/matches?item_id=CF-055")
    assert res_none.status_code == 200
    assert b"No potential matches found" in res_none.data

    # Reporting a lost item automatically shows matching found items
    post_res = client.post(
        "/report",
        data={
            "report_type": "lost",
            "item_name": "Black USB Drive",
            "category": "Electronics",
            "location": "Computer Lab",
            "date": "2026-12-09",
            "description": "32GB black flash drive",
        },
        follow_redirects=True,
    )
    assert post_res.status_code == 200
    assert b"CF-009" in post_res.data
    assert b"Similar name" in post_res.data

    # Deleting found item CF-009 (as reviewer) removes it from category hash table
    client.post("/reviewer/login", data={"password": "f4-reviewer-pass"})
    client.post("/items/CF-009/delete")
    electronics_found = flask_app.config["FOUND_CATEGORY_TABLE"].get_all("electronics")
    assert electronics_found.find_by_id("CF-009") is None
