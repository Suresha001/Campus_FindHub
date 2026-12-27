"""
dsa/search.py - Search algorithms for F2 (Linear Search and Hash Table Lookup).

Provides:
- Linear search by item name or category on a LinkedList (with comparison count).
- Exact lookup by item ID or normalized item name using HashTable.
"""

from dsa.hash_table import normalize_key
from dsa.linked_list import LinkedList


def normalize_id(item_id):
    """Normalize an item ID by trimming whitespace and uppercasing."""
    if item_id is None:
        return ""
    return str(item_id).strip().upper()


def linear_search_by_name(item_list, query):
    """Scan linked list sequentially for items whose name contains the query."""
    matches = LinkedList()
    comparisons = 0
    clean_query = normalize_key(query)

    if not clean_query:
        return matches, comparisons

    current = item_list.head
    while current is not None:
        comparisons += 1
        item_name = normalize_key(current.data["item_name"])
        if clean_query in item_name:
            matches.append(current.data)
        current = current.next

    return matches, comparisons


def linear_search_by_category(item_list, category_query):
    """Scan linked list sequentially for items whose category matches the query."""
    matches = LinkedList()
    comparisons = 0
    clean_query = normalize_key(category_query)

    if not clean_query:
        return matches, comparisons

    current = item_list.head
    while current is not None:
        comparisons += 1
        item_category = normalize_key(current.data["category"])
        if clean_query in item_category:
            matches.append(current.data)
        current = current.next

    return matches, comparisons


def linear_search(item_list, query, search_by="name"):
    """Run linear search by 'name' or 'category' and return (LinkedList, comparisons)."""
    if search_by == "category":
        return linear_search_by_category(item_list, query)
    return linear_search_by_name(item_list, query)


def hash_lookup_by_id(id_table, item_id):
    """Exact O(1)-average lookup in the ID hash table. Returns (item_or_None, comparisons, bucket_index)."""
    clean_id = normalize_id(item_id)
    if not clean_id:
        return None, 0, -1

    bucket_index = id_table.hash_index(clean_id)
    item, comparisons = id_table.get_with_stats(clean_id)
    return item, comparisons, bucket_index


def hash_lookup_by_name(name_table, item_name):
    """Exact O(1)-average lookup by normalized item name. Returns (LinkedList, comparisons, bucket_index)."""
    clean_name = normalize_key(item_name)
    if not clean_name:
        return LinkedList(), 0, -1

    bucket_index = name_table.hash_index(clean_name)
    matches, comparisons = name_table.get_all_with_stats(clean_name)
    return matches, comparisons, bucket_index
