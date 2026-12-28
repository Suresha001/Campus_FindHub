"""
Unit and Flask route tests for F3 (Bubble Sort and Insertion Sort).
"""

from app import create_app
from dsa.linked_list import LinkedList
from dsa.sorting import bubble_sort, compare_sorts, insertion_sort


def _build_sample_list():
    ll = LinkedList()
    records = [
        {"id": "CF-003", "item_name": "Water Bottle", "date": "2026-12-15"},
        {"id": "CF-001", "item_name": "Campus Card", "date": "2026-12-10"},
        {"id": "CF-004", "item_name": "Blue Bottle", "date": "2026-12-12"},
        {"id": "CF-002", "item_name": "Water Bottle", "date": "2026-12-10"},
    ]
    for rec in records:
        ll.append(rec)
    return ll


def test_bubble_and_insertion_sort_empty_and_single():
    empty = LinkedList()
    b_empty, i_empty, match_empty = compare_sorts(empty, sort_by="name")
    assert len(b_empty.sorted_list) == 0
    assert len(i_empty.sorted_list) == 0
    assert match_empty is True

    single = LinkedList()
    single.append({"id": "CF-001", "item_name": "Keys", "date": "2026-12-10"})
    b_single, i_single, match_single = compare_sorts(single, sort_by="date")
    assert len(b_single.sorted_list) == 1
    assert match_single is True


def test_compare_sorts_by_name_and_date_on_same_input():
    ll = _build_sample_list()

    # Sort by name ascending
    b_name, i_name, match_name = compare_sorts(ll, sort_by="name", descending=False)
    assert match_name is True
    assert b_name.comparisons > 0
    assert i_name.comparisons > 0
    assert b_name.elapsed_ms >= 0
    assert i_name.elapsed_ms >= 0

    ordered_ids = [item["id"] for item in b_name.sorted_list]
    assert ordered_ids == ["CF-004", "CF-001", "CF-002", "CF-003"]

    # Original list order must remain untouched
    original_ids = [item["id"] for item in ll]
    assert original_ids == ["CF-003", "CF-001", "CF-004", "CF-002"]

    # Sort by date descending (newest first)
    b_date, i_date, match_date = compare_sorts(ll, sort_by="date", descending=True)
    assert match_date is True
    date_ids = [item["id"] for item in i_date.sorted_list]
    assert date_ids == ["CF-003", "CF-004", "CF-002", "CF-001"]

    # Standalone functions agree too
    assert [x["id"] for x in bubble_sort(ll, "date").sorted_list] == [
        x["id"] for x in insertion_sort(ll, "date").sorted_list
    ]


def test_f3_sort_route(tmp_path):
    test_db = str(tmp_path / "f3_sort.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    res_name = client.get("/sort?sort_by=name&order=asc")
    assert res_name.status_code == 200
    assert b"Sorted Records (by Name, ASC)" in res_name.data
    assert res_name.data.index(b"Bicycle Lock Key") < res_name.data.index(b"Woolen Scarf")

    res_date = client.get("/sort?sort_by=date&order=desc")
    assert res_date.status_code == 200
    assert b"Sorted Records (by Date, DESC)" in res_date.data
    assert res_date.data.index(b"2026-12-24") < res_date.data.index(b"2026-12-07")
