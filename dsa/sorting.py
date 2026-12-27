"""
dsa/sorting.py - Custom Bubble Sort and Insertion Sort for F3.

Both sorting algorithms operate directly on custom LinkedList nodes
without using Python's sorted(), .sort(), lists, or dicts.
They compare items by item_name or date and return real comparison
counts and execution timings on the exact same input.
"""

import time

from dsa.hash_table import normalize_key
from dsa.linked_list import LinkedList, Node


class SortResult:
    """Stores the sorted LinkedList and measured metrics from one sort run."""

    def __init__(self, algorithm, sorted_list, comparisons, moves, elapsed_ms):
        self.algorithm = algorithm
        self.sorted_list = sorted_list
        self.comparisons = comparisons
        self.moves = moves
        self.elapsed_ms = elapsed_ms


def copy_linked_list(source_list):
    """Create a fresh LinkedList with the same item records in the same order."""
    copied = LinkedList()
    current = source_list.head
    while current is not None:
        copied.append(current.data)
        current = current.next
    return copied


def _get_sort_value(item, sort_by):
    """Extract the normalized key used for comparing two item records."""
    if sort_by == "date":
        return str(item["date"]).strip()
    return normalize_key(item["item_name"])


def _comes_before(item_a, item_b, sort_by, descending=False):
    """
    Return True if item_a should be placed before item_b.
    Uses item ID as a deterministic tie-breaker when names or dates are equal.
    """
    key_a = _get_sort_value(item_a, sort_by)
    key_b = _get_sort_value(item_b, sort_by)

    if key_a == key_b:
        if descending:
            return item_a["id"] > item_b["id"]
        return item_a["id"] < item_b["id"]

    if descending:
        return key_a > key_b
    return key_a < key_b


def bubble_sort(source_list, sort_by="name", descending=False):
    """
    Sort a copy of source_list using Bubble Sort on linked list nodes.
    Returns a SortResult with comparisons, swap count, and elapsed_ms.
    """
    sorted_list = copy_linked_list(source_list)
    comparisons = 0
    swaps = 0

    start = time.perf_counter()

    if sorted_list.head is not None and sorted_list.head.next is not None:
        end_boundary = None
        swapped = True

        while swapped:
            swapped = False
            current = sorted_list.head

            while current.next is not end_boundary:
                comparisons += 1
                # Swap node payloads if the next item belongs before the current one
                if _comes_before(current.next.data, current.data, sort_by, descending):
                    temp = current.data
                    current.data = current.next.data
                    current.next.data = temp
                    swaps += 1
                    swapped = True
                current = current.next

            # Last visited node is now in its final sorted place
            end_boundary = current

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return SortResult("Bubble Sort", sorted_list, comparisons, swaps, elapsed_ms)


def insertion_sort(source_list, sort_by="name", descending=False):
    """
    Sort items from source_list using Insertion Sort by inserting each node
    into a new sorted LinkedList in the proper position.
    Returns a SortResult with comparisons, insertion shifts, and elapsed_ms.
    """
    sorted_list = LinkedList()
    comparisons = 0
    insertions = 0

    start = time.perf_counter()

    current = source_list.head
    while current is not None:
        new_node = Node(current.data)

        if sorted_list.head is None:
            # First element starts the sorted list
            sorted_list.head = new_node
            sorted_list.tail = new_node
            sorted_list.count += 1
        else:
            comparisons += 1
            if _comes_before(new_node.data, sorted_list.head.data, sort_by, descending):
                # Insert before current head
                new_node.next = sorted_list.head
                sorted_list.head = new_node
                sorted_list.count += 1
                insertions += 1
            else:
                # Walk sorted_list until we find the right spot
                prev = sorted_list.head
                while prev.next is not None:
                    comparisons += 1
                    if _comes_before(new_node.data, prev.next.data, sort_by, descending):
                        break
                    prev = prev.next
                    insertions += 1

                new_node.next = prev.next
                prev.next = new_node
                if new_node.next is None:
                    sorted_list.tail = new_node
                sorted_list.count += 1

        current = current.next

    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return SortResult("Insertion Sort", sorted_list, comparisons, insertions, elapsed_ms)


def lists_have_same_order(list_a, list_b):
    """Verify two LinkedLists contain the exact same sequence of item IDs."""
    if len(list_a) != len(list_b):
        return False

    node_a = list_a.head
    node_b = list_b.head
    while node_a is not None and node_b is not None:
        if node_a.data["id"] != node_b.data["id"]:
            return False
        node_a = node_a.next
        node_b = node_b.next

    return True


def compare_sorts(source_list, sort_by="name", descending=False):
    """Run both Bubble Sort and Insertion Sort on the same input and compare them."""
    bubble_res = bubble_sort(source_list, sort_by=sort_by, descending=descending)
    insertion_res = insertion_sort(source_list, sort_by=sort_by, descending=descending)
    outputs_match = lists_have_same_order(
        bubble_res.sorted_list, insertion_res.sorted_list
    )
    return bubble_res, insertion_res, outputs_match
