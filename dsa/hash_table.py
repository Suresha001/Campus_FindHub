"""
dsa/hash_table.py - Custom Hash Table for F2 (Exact Lookup) and F4 (Category Index).

Uses a fixed-size bucket array (the only allowed plain Python list) and
separate chaining with linked nodes (HashNode) to handle hash collisions.
For keys with multiple items (duplicate names or categories), each node
stores a custom LinkedList.
"""

from dsa.linked_list import LinkedList


def normalize_key(text):
    """Trim extra spaces and convert text to lowercase for consistent hashing."""
    if text is None:
        return ""
    return " ".join(str(text).strip().lower().split())


class HashNode:
    """Linked node stored inside a hash table bucket for separate chaining."""

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTable:
    """Hash table using separate chaining to handle collisions and missing keys."""

    def __init__(self, capacity=31):
        # Prime bucket count helps spread keys evenly across buckets
        self.capacity = capacity
        self.buckets = [None] * capacity
        self.size = 0
        self.collisions = 0

    def hash_index(self, key):
        """Compute bucket index from a string key using a simple polynomial hash."""
        text = str(key)
        hash_value = 0
        for ch in text:
            hash_value = (hash_value * 31 + ord(ch)) % self.capacity
        return hash_value

    def clear(self):
        """Reset all buckets and counters."""
        self.buckets = [None] * self.capacity
        self.size = 0
        self.collisions = 0

    def put(self, key, value):
        """Insert or update a single value for an exact key."""
        index = self.hash_index(key)
        head = self.buckets[index]

        # Check if the key already exists in this bucket's chain
        current = head
        while current is not None:
            if current.key == key:
                current.value = value
                return
            current = current.next

        # Bucket already had at least one different key -> collision occurred
        if head is not None:
            self.collisions += 1

        # Insert new node at the front of the bucket chain (O(1))
        new_node = HashNode(key, value)
        new_node.next = head
        self.buckets[index] = new_node
        self.size += 1

    def get(self, key):
        """Return the value for an exact key, or None if the key is missing."""
        value, _ = self.get_with_stats(key)
        return value

    def get_with_stats(self, key):
        """Return (value_or_None, comparisons_count) for exact key lookup."""
        index = self.hash_index(key)
        current = self.buckets[index]
        comparisons = 0

        while current is not None:
            comparisons += 1
            if current.key == key:
                return current.value, comparisons
            current = current.next

        return None, comparisons

    def delete(self, key):
        """Remove a key from the hash table. Return True if removed, False if missing."""
        index = self.hash_index(key)
        previous = None
        current = self.buckets[index]

        while current is not None:
            if current.key == key:
                if previous is None:
                    self.buckets[index] = current.next
                else:
                    previous.next = current.next
                self.size -= 1
                return True
            previous = current
            current = current.next

        return False

    def add_item(self, key, item):
        """Store an item inside a LinkedList under the given key (supports duplicates)."""
        existing_list = self.get(key)
        if existing_list is None:
            bucket_list = LinkedList()
            bucket_list.append(item)
            self.put(key, bucket_list)
        else:
            # Avoid adding the exact same item ID twice under the same key
            if existing_list.find_by_id(item["id"]) is None:
                existing_list.append(item)

    def get_all(self, key):
        """Return a LinkedList of all items stored under key (empty if missing)."""
        items, _ = self.get_all_with_stats(key)
        return items

    def get_all_with_stats(self, key):
        """Return (LinkedList_of_items, comparisons_count) for multi-item lookup."""
        bucket_list, comparisons = self.get_with_stats(key)
        if bucket_list is None:
            return LinkedList(), comparisons
        return bucket_list, comparisons

    def remove_item(self, key, item_id):
        """Remove one item by ID from the LinkedList stored under key."""
        bucket_list = self.get(key)
        if bucket_list is None:
            return False

        removed = bucket_list.delete_by_id(item_id)
        if removed is None:
            return False

        # Clean up empty key node if no items remain under this key
        if bucket_list.is_empty():
            self.delete(key)
        return True
