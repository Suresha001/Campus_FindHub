"""
performance.py - Real timing and comparison benchmarks for F7.

Measures actual execution time (ms) and comparison counts for:
- Linear Search (by name)
- Hash Table Exact Lookup (by ID)
- Bubble Sort (by name)
- Insertion Sort (by name)

Across synthetic input sizes of 50, 100, and 500 records, and pairs each
measurement with its theoretical time and space complexity.
"""

import time

from dsa.hash_table import HashTable
from dsa.linked_list import LinkedList
from dsa.search import hash_lookup_by_id, linear_search_by_name, normalize_id
from dsa.sorting import bubble_sort, insertion_sort


BENCHMARK_SIZES = (50, 100, 500)


THEORETICAL_COMPLEXITIES = [
    {
        "module": "F1: Linked List (append / find / delete)",
        "time_best": "O(1) append",
        "time_avg": "O(n) find / delete",
        "time_worst": "O(n)",
        "space": "O(n)",
    },
    {
        "module": "F2: Linear Search (name / category)",
        "time_best": "O(n) full scan",
        "time_avg": "O(n)",
        "time_worst": "O(n)",
        "space": "O(k) matches",
    },
    {
        "module": "F2: Hash Table Exact Lookup (ID / name)",
        "time_best": "O(1)",
        "time_avg": "O(1)",
        "time_worst": "O(n) all collide",
        "space": "O(n)",
    },
    {
        "module": "F3: Bubble Sort (LinkedList)",
        "time_best": "O(n) already sorted",
        "time_avg": "O(n^2)",
        "time_worst": "O(n^2)",
        "space": "O(n) copy / O(1) aux",
    },
    {
        "module": "F3: Insertion Sort (LinkedList)",
        "time_best": "O(n) already sorted",
        "time_avg": "O(n^2)",
        "time_worst": "O(n^2)",
        "space": "O(n)",
    },
    {
        "module": "F4: Category Hash Table Matching",
        "time_best": "O(1) bucket",
        "time_avg": "O(1 + c) bucket size c",
        "time_worst": "O(n)",
        "space": "O(n)",
    },
    {
        "module": "F5: Claim Queue (FIFO enqueue / dequeue)",
        "time_best": "O(1)",
        "time_avg": "O(1)",
        "time_worst": "O(1)",
        "space": "O(n)",
    },
    {
        "module": "F6: Undo Stack (LIFO push / pop)",
        "time_best": "O(1)",
        "time_avg": "O(1)",
        "time_worst": "O(1)",
        "space": "O(n)",
    },
]


def build_benchmark_inputs(size):
    """
    Create a deterministic unsorted LinkedList and ID HashTable of `size`
    synthetic records for repeatable benchmarking.
    """
    categories = (
        "ID Cards",
        "Electronics",
        "Water Bottles",
        "Books",
        "Keys",
        "Bags",
        "Accessories",
    )
    locations = (
        "Main Library",
        "Cafeteria",
        "Lecture Hall A",
        "Science Block",
        "Sports Complex",
    )

    ll = LinkedList()
    id_table = HashTable(capacity=251)

    for i in range(1, size + 1):
        # Mix name order deterministically so sorting runs on unsorted input
        scrambled = (i * 37) % size
        day = ((i * 7) % 28) + 1
        item = {
            "id": f"BM-{i:04d}",
            "item_name": f"Benchmark Item {scrambled:04d}",
            "category": categories[i % len(categories)],
            "description": "Synthetic benchmark record",
            "location": locations[i % len(locations)],
            "date": f"2026-12-{day:02d}",
            "report_type": "found" if i % 2 == 0 else "lost",
            "status": "open",
        }
        ll.append(item)
        id_table.put(normalize_id(item["id"]), item)

    return ll, id_table


def measure_linear_search(item_list, query, repeats=20):
    """Measure average real time (ms) and comparisons for one linear search."""
    start = time.perf_counter()
    comparisons = 0
    for _ in range(repeats):
        _, comparisons = linear_search_by_name(item_list, query)
    elapsed_ms = ((time.perf_counter() - start) * 1000.0) / repeats
    return elapsed_ms, comparisons


def measure_hash_lookup(id_table, target_id, repeats=100):
    """Measure average real time (ms) and chain comparisons for hash lookup."""
    start = time.perf_counter()
    comparisons = 0
    for _ in range(repeats):
        _, comparisons, _ = hash_lookup_by_id(id_table, target_id)
    elapsed_ms = ((time.perf_counter() - start) * 1000.0) / repeats
    return elapsed_ms, comparisons


def run_benchmarks(sizes=BENCHMARK_SIZES):
    """
    Run real timing and comparison benchmarks for input sizes 50, 100, and 500.
    Returns a list of benchmark row dicts for rendering or CLI reporting.
    """
    rows = []

    for size in sizes:
        item_list, id_table = build_benchmark_inputs(size)
        # Target an item at the end / missing query for realistic full scan
        last_id = f"BM-{size:04d}"
        search_query = item_list.tail.data["item_name"]

        lin_ms, lin_comps = measure_linear_search(item_list, search_query)
        rows.append(
            {
                "size": size,
                "operation": "Linear Search (by Name)",
                "comparisons": lin_comps,
                "elapsed_ms": lin_ms,
                "time_complexity": "O(n) avg / O(n) worst",
                "space_complexity": "O(k) matches",
            }
        )

        hash_ms, hash_comps = measure_hash_lookup(id_table, last_id)
        rows.append(
            {
                "size": size,
                "operation": "Hash Table Lookup (by ID)",
                "comparisons": hash_comps,
                "elapsed_ms": hash_ms,
                "time_complexity": "O(1) avg / O(n) worst",
                "space_complexity": "O(n)",
            }
        )

        bubble_res = bubble_sort(item_list, sort_by="name", descending=False)
        rows.append(
            {
                "size": size,
                "operation": "Bubble Sort (by Name)",
                "comparisons": bubble_res.comparisons,
                "elapsed_ms": bubble_res.elapsed_ms,
                "time_complexity": "O(n) best / O(n^2) avg & worst",
                "space_complexity": "O(n) copy / O(1) aux",
            }
        )

        insertion_res = insertion_sort(item_list, sort_by="name", descending=False)
        rows.append(
            {
                "size": size,
                "operation": "Insertion Sort (by Name)",
                "comparisons": insertion_res.comparisons,
                "elapsed_ms": insertion_res.elapsed_ms,
                "time_complexity": "O(n) best / O(n^2) avg & worst",
                "space_complexity": "O(n)",
            }
        )

    return rows


if __name__ == "__main__":
    results = run_benchmarks()
    print(
        f"{'Size':>5} | {'Operation':<28} | {'Comparisons':>11} | {'Time (ms)':>10} | {'Time Complexity'}"
    )
    print("-" * 88)
    for r in results:
        print(
            f"{r['size']:>5} | {r['operation']:<28} | {r['comparisons']:>11} | {r['elapsed_ms']:>10.4f} | {r['time_complexity']}"
        )
