"""
dsa/matching.py - Potential Match Suggestions for F4.

Indexes all open 'found' items by category inside a custom HashTable.
When a 'lost' item is checked, retrieves found candidates from that
category bucket and filters them using simple, explainable rules:
  1. Similar name
  2. Similar or same location
  3. Close date (within 3 days)

Every suggestion includes the exact reasons it matched and reminds users
that a match suggestion is NOT proof of ownership.
"""

from datetime import date

from dsa.hash_table import normalize_key
from dsa.linked_list import LinkedList, Node


class MatchSuggestion:
    """Represents one suggested found item along with its match score and reasons."""

    def __init__(self, item, score, reasons_text):
        self.item = item
        self.score = score
        self.reasons_text = reasons_text


def index_found_item(category_table, item):
    """Add an open found item into the category HashTable."""
    if item["report_type"] == "found" and item["status"] != "returned":
        cat_key = normalize_key(item["category"])
        category_table.add_item(cat_key, item)


def unindex_found_item(category_table, category_name, item_id):
    """Remove an item from the category HashTable."""
    cat_key = normalize_key(category_name)
    category_table.remove_item(cat_key, item_id)


def _has_shared_word(name_a, name_b):
    """
    Check if two normalized strings share any word of length >= 3
    without creating Python lists or sets.
    """
    length = len(name_a)
    start = 0

    while start < length:
        # Skip spaces
        while start < length and name_a[start] == " ":
            start += 1
        if start >= length:
            break

        # Find end of current word
        end = start
        while end < length and name_a[end] != " ":
            end += 1

        word = name_a[start:end]
        if len(word) >= 3:
            # Match whole-word boundaries in name_b by padding with spaces
            padded_b = " " + name_b + " "
            if (" " + word + " ") in padded_b:
                return True

        start = end

    return False


def _names_are_similar(lost_name, found_name):
    """Return True if two item names are identical, substring-related, or share a word."""
    a = normalize_key(lost_name)
    b = normalize_key(found_name)
    if not a or not b:
        return False
    if a == b or a in b or b in a:
        return True
    return _has_shared_word(a, b)


def _locations_match(lost_loc, found_loc):
    """Return True if two normalized locations match or overlap."""
    a = normalize_key(lost_loc)
    b = normalize_key(found_loc)
    if not a or not b:
        return False
    return a == b or a in b or b in a


def _days_apart(date_a_str, date_b_str):
    """Return integer day difference between two YYYY-MM-DD strings, or None if invalid."""
    try:
        date_a = date.fromisoformat(str(date_a_str).strip())
        date_b = date.fromisoformat(str(date_b_str).strip())
        diff = (date_a - date_b).days
        return -diff if diff < 0 else diff
    except ValueError:
        return None


def _insert_sorted_by_score(suggestions_ll, suggestion):
    """Insert a MatchSuggestion node into a LinkedList in descending score order."""
    new_node = Node(suggestion)

    if suggestions_ll.head is None:
        suggestions_ll.head = new_node
        suggestions_ll.tail = new_node
        suggestions_ll.count += 1
        return

    if suggestion.score > suggestions_ll.head.data.score:
        new_node.next = suggestions_ll.head
        suggestions_ll.head = new_node
        suggestions_ll.count += 1
        return

    current = suggestions_ll.head
    while current.next is not None and current.next.data.score >= suggestion.score:
        current = current.next

    new_node.next = current.next
    current.next = new_node
    if new_node.next is None:
        suggestions_ll.tail = new_node
    suggestions_ll.count += 1


def find_potential_matches(lost_item, category_table, max_days_apart=3):
    """
    Look up found items in the same category via HashTable, then filter by:
    - similar name
    - similar location
    - date within max_days_apart days

    Returns (suggestions_LinkedList, candidates_checked_count).
    """
    suggestions = LinkedList()
    if lost_item is None:
        return suggestions, 0

    cat_key = normalize_key(lost_item["category"])
    candidates = category_table.get_all(cat_key)
    candidates_checked = len(candidates)

    current = candidates.head
    while current is not None:
        candidate = current.data

        # Only suggest open/unreturned found items (never the item itself)
        if candidate["id"] != lost_item["id"] and candidate["status"] != "returned":
            score = 0
            reasons = "Same category (" + candidate["category"] + ")"
            matched_rule = False

            if _names_are_similar(lost_item["item_name"], candidate["item_name"]):
                score += 2
                reasons += "; Similar name"
                matched_rule = True

            if _locations_match(lost_item["location"], candidate["location"]):
                score += 1
                reasons += "; Same/similar location (" + candidate["location"] + ")"
                matched_rule = True

            day_diff = _days_apart(lost_item["date"], candidate["date"])
            if day_diff is not None and day_diff <= max_days_apart:
                score += 1
                if day_diff == 0:
                    reasons += "; Same date (" + candidate["date"] + ")"
                else:
                    reasons += "; Date within " + str(day_diff) + " day(s)"
                matched_rule = True

            if matched_rule:
                suggestion = MatchSuggestion(candidate, score, reasons)
                _insert_sorted_by_score(suggestions, suggestion)

        current = current.next

    return suggestions, candidates_checked
