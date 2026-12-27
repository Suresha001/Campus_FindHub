"""
Unit tests for db.py and seed.py using a temporary SQLite database.
"""

import db
import seed


def test_seed_if_empty_inserts_at_least_50_records(tmp_path):
    test_db = str(tmp_path / "test_campusfind.db")

    first_run = seed.seed_if_empty(test_db)
    assert first_run is True
    assert db.count_items(test_db) >= 50

    items = db.load_all_items(test_db)
    assert len(items) == 56

    # Check duplicate item names exist (without using set())
    seen_names = []
    has_duplicate = False
    for item in items:
        if item["item_name"] in seen_names:
            has_duplicate = True
            break
        seen_names.append(item["item_name"])
    assert has_duplicate is True

    # Running seed_if_empty again must not duplicate rows
    second_run = seed.seed_if_empty(test_db)
    assert second_run is False
    assert db.count_items(test_db) == 56


def test_crud_and_claims_and_deleted_items(tmp_path):
    test_db = str(tmp_path / "test_crud.db")
    db.init_db(test_db)

    sample = {
        "id": "CF-999",
        "item_name": "Test Notebook",
        "category": "Books",
        "description": "Red cover test notebook",
        "location": "Main Library",
        "date": "2026-12-27",
        "report_type": "lost",
        "status": "open",
    }
    db.insert_item(sample, test_db)
    loaded = db.load_all_items(test_db)
    assert len(loaded) == 1
    assert loaded[0]["item_name"] == "Test Notebook"

    sample["status"] = "returned"
    db.update_item(sample, test_db)
    loaded = db.load_all_items(test_db)
    assert loaded[0]["status"] == "returned"

    seq = db.push_deleted_item_db(sample, test_db)
    db.delete_item("CF-999", test_db)
    assert db.count_items(test_db) == 0

    deleted = db.load_all_deleted_items(test_db)
    assert len(deleted) == 1
    assert deleted[0]["id"] == "CF-999"

    db.remove_deleted_item_db(seq, test_db)
    assert len(db.load_all_deleted_items(test_db)) == 0

    claim = {
        "claim_id": "CLM-999",
        "item_id": "CF-001",
        "claimant_alias": "Student-T1",
        "proof_note": "Blue lanyard test note",
        "submitted_at": "2026-12-27 12:00",
        "status": "pending",
    }
    db.insert_claim(claim, test_db)
    claims = db.load_all_claims(test_db)
    assert len(claims) == 1
    assert claims[0]["status"] == "pending"

    db.update_claim_status("CLM-999", "approved", test_db)
    claims = db.load_all_claims(test_db)
    assert claims[0]["status"] == "approved"
