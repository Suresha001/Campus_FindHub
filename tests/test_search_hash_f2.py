"""
Unit and Flask route tests for F2 (HashTable, Collision Handling, Linear Search).
"""

from app import create_app
from dsa.hash_table import HashTable, normalize_key
from dsa.linked_list import LinkedList
from dsa.search import (
    hash_lookup_by_id,
    hash_lookup_by_name,
    linear_search,
)


def test_hash_table_collisions_and_missing_keys():
    # Capacity=1 forces every distinct key into bucket 0 (guaranteed collisions)
    ht = HashTable(capacity=1)
    ht.put("CF-001", {"id": "CF-001", "item_name": "Alpha"})
    ht.put("CF-002", {"id": "CF-002", "item_name": "Beta"})
    ht.put("CF-003", {"id": "CF-003", "item_name": "Gamma"})

    assert ht.collisions == 2
    assert ht.size == 3
    assert ht.get("CF-001")["item_name"] == "Alpha"
    assert ht.get("CF-002")["item_name"] == "Beta"
    assert ht.get("CF-003")["item_name"] == "Gamma"

    # Missing key returns None and delete returns False
    assert ht.get("CF-999") is None
    assert ht.delete("CF-999") is False

    # Deleting middle node in collision chain preserves other colliding keys
    assert ht.delete("CF-002") is True
    assert ht.size == 2
    assert ht.get("CF-002") is None
    assert ht.get("CF-001")["item_name"] == "Alpha"
    assert ht.get("CF-003")["item_name"] == "Gamma"


def test_linear_search_and_hash_lookup_functions():
    ll = LinkedList()
    id_table = HashTable(capacity=11)
    name_table = HashTable(capacity=11)

    sample_items = [
        {"id": "CF-001", "item_name": "Blue Water Bottle", "category": "Water Bottles"},
        {"id": "CF-002", "item_name": "Black USB Drive", "category": "Electronics"},
        {"id": "CF-003", "item_name": "Blue Water Bottle", "category": "Water Bottles"},
    ]
    for item in sample_items:
        ll.append(item)
        id_table.put(item["id"], item)
        name_table.add_item(normalize_key(item["item_name"]), item)

    # Linear search by name (case-insensitive substring)
    matches, comps = linear_search(ll, "water", search_by="name")
    assert len(matches) == 2
    assert comps == 3

    # Linear search by category
    cat_matches, comps = linear_search(ll, "electronics", search_by="category")
    assert len(cat_matches) == 1
    assert comps == 3

    # Unsuccessful linear search
    no_matches, comps = linear_search(ll, "umbrella", search_by="name")
    assert len(no_matches) == 0
    assert comps == 3

    # Hash exact lookup by ID (found & missing)
    found_item, _, _ = hash_lookup_by_id(id_table, "cf-002")
    assert found_item is not None
    assert found_item["item_name"] == "Black USB Drive"

    missing_item, _, _ = hash_lookup_by_id(id_table, "CF-404")
    assert missing_item is None

    # Hash exact lookup by normalized name (duplicate items & missing)
    dup_matches, _, _ = hash_lookup_by_name(name_table, "  blue   WATER bottle ")
    assert len(dup_matches) == 2

    missing_names, _, _ = hash_lookup_by_name(name_table, "nonexistent item")
    assert len(missing_names) == 0


def test_f2_search_routes_and_index_sync(tmp_path, monkeypatch):
    monkeypatch.setenv("REVIEWER_PASSWORD", "f2-reviewer-pass")
    test_db = str(tmp_path / "f2_search.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    # Linear search by name
    res = client.get("/search?mode=linear&search_by=name&query=Water+Bottle")
    assert res.status_code == 200
    assert b"Blue Water Bottle" in res.data
    assert b"56</strong> comparison(s)" in res.data

    # Linear search by category
    res_cat = client.get("/search?mode=linear&search_by=category&query=Keys")
    assert res_cat.status_code == 200
    assert b"Silver Keychain" in res_cat.data

    # Unsuccessful linear search
    res_none = client.get("/search?mode=linear&search_by=name&query=Spaceship")
    assert res_none.status_code == 200
    assert b"No items matched" in res_none.data

    # Hash lookup by exact ID
    res_id = client.get("/search?mode=hash&lookup_by=id&hash_query=cf-001")
    assert res_id.status_code == 200
    assert b"Campus Smart Card" in res_id.data

    # Hash lookup by normalized name (duplicates)
    res_name = client.get("/search?mode=hash&lookup_by=name&hash_query=+campus+smart+card+")
    assert res_name.status_code == 200
    assert b"Found <strong>3</strong> item(s)" in res_name.data

    # Hash lookup missing key
    res_miss = client.get("/search?mode=hash&lookup_by=id&hash_query=CF-999")
    assert res_miss.status_code == 200
    assert b"missing key handled cleanly" in res_miss.data

    # Add -> Edit -> Delete keeps hash tables synced
    client.post(
        "/report",
        data={
            "report_type": "found",
            "item_name": "Bronze Compass",
            "category": "Accessories",
            "location": "Campus Lawn",
            "date": "2026-12-27",
            "description": "Pocket compass",
        },
    )
    assert flask_app.config["ID_TABLE"].get("CF-057") is not None
    assert len(flask_app.config["NAME_TABLE"].get_all("bronze compass")) == 1

    # Sign in as reviewer for edit and delete index synchronization
    client.post("/reviewer/login", data={"password": "f2-reviewer-pass"})

    client.post(
        "/items/CF-057/edit",
        data={
            "report_type": "found",
            "item_name": "Brass Compass",
            "category": "Accessories",
            "location": "Campus Lawn",
            "date": "2026-12-27",
            "description": "Pocket compass",
        },
    )
    assert len(flask_app.config["NAME_TABLE"].get_all("bronze compass")) == 0
    assert len(flask_app.config["NAME_TABLE"].get_all("brass compass")) == 1

    client.post("/items/CF-057/delete")
    assert flask_app.config["ID_TABLE"].get("CF-057") is None
    assert len(flask_app.config["NAME_TABLE"].get_all("brass compass")) == 0
