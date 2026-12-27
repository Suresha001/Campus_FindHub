"""
Unit and Flask route tests for F7 (Performance Benchmark Table).
"""

from app import create_app
import performance


def test_run_benchmarks_sizes_and_real_metrics():
    rows = performance.run_benchmarks((50, 100, 500))

    # 4 operations x 3 sizes = 12 rows
    assert len(rows) == 12

    sizes_seen = []
    for row in rows:
        if row["size"] not in sizes_seen:
            sizes_seen.append(row["size"])
        assert row["elapsed_ms"] >= 0
        assert row["comparisons"] >= 1
        assert row["time_complexity"]
        assert row["space_complexity"]

    assert sizes_seen == [50, 100, 500]

    # Verify linear search scans all n items while bubble sort does n*(n-1)/2 comparisons
    lin_500 = [r for r in rows if r["size"] == 500 and "Linear Search" in r["operation"]][0]
    bub_500 = [r for r in rows if r["size"] == 500 and "Bubble Sort" in r["operation"]][0]
    ins_500 = [r for r in rows if r["size"] == 500 and "Insertion Sort" in r["operation"]][0]

    assert lin_500["comparisons"] == 500
    assert bub_500["comparisons"] == (500 * 499) // 2
    assert ins_500["comparisons"] < bub_500["comparisons"]


def test_f7_performance_route(tmp_path):
    test_db = str(tmp_path / "f7_perf.db")
    flask_app = create_app(test_db)
    client = flask_app.test_client()

    res = client.get("/performance")
    assert res.status_code == 200
    assert b"50" in res.data
    assert b"100" in res.data
    assert b"500" in res.data
    assert b"Linear Search (by Name)" in res.data
    assert b"Hash Table Lookup (by ID)" in res.data
    assert b"Bubble Sort (by Name)" in res.data
    assert b"Insertion Sort (by Name)" in res.data
