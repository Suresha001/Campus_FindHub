"""
dsa/linked_list.py - Custom Singly Linked List for F1 (Active Item Records).

Stores lost and found item records in linked nodes using head/tail pointers.
Does not use Python built-in lists, dicts, or sorting functions to manage records.
"""


class Node:
    """A single node in the linked list holding one item record."""

    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list for managing active CampusFind item records."""

    def __init__(self):
        # Start with an empty list
        self.head = None
        self.tail = None
        self.count = 0

    def is_empty(self):
        """Return True when there are no nodes in the list."""
        return self.head is None

    def clear(self):
        """Remove all nodes from the linked list."""
        self.head = None
        self.tail = None
        self.count = 0

    def append(self, item):
        """Add a new item record at the end of the linked list in O(1) time."""
        new_node = Node(item)

        if self.head is None:
            # First node becomes both head and tail
            self.head = new_node
            self.tail = new_node
        else:
            # Link current tail to the new node, then move tail forward
            self.tail.next = new_node
            self.tail = new_node

        self.count += 1
        return item

    def find_by_id(self, item_id):
        """Walk from head to tail and return the item with matching id, or None."""
        current = self.head
        while current is not None:
            if current.data["id"] == item_id:
                return current.data
            current = current.next
        return None

    def update_by_id(self, item_id, updated_fields):
        """Find the node with matching id and update its fields in place."""
        current = self.head
        while current is not None:
            if current.data["id"] == item_id:
                # Copy allowed fields onto the stored record
                for key in updated_fields:
                    current.data[key] = updated_fields[key]
                return current.data
            current = current.next
        return None

    def delete_by_id(self, item_id):
        """Remove the first node with matching id and return its data, or None."""
        previous = None
        current = self.head

        while current is not None:
            if current.data["id"] == item_id:
                # Case 1: removing the head node
                if previous is None:
                    self.head = current.next
                else:
                    # Bypass current node
                    previous.next = current.next

                # Case 2: removing the tail node (update tail pointer)
                if current is self.tail:
                    self.tail = previous

                self.count -= 1
                return current.data

            previous = current
            current = current.next

        return None

    def next_id(self, prefix="CF"):
        """Traverse nodes to compute the next sequential ID like CF-057."""
        highest_num = 0
        current = self.head

        while current is not None:
            raw_id = current.data["id"]
            if raw_id.startswith(prefix + "-"):
                suffix = raw_id[len(prefix) + 1 :]
                if suffix.isdigit():
                    num = int(suffix)
                    if num > highest_num:
                        highest_num = num
            current = current.next

        next_num = highest_num + 1
        return f"{prefix}-{next_num:03d}"

    def __len__(self):
        """Return total number of nodes stored in the linked list."""
        return self.count

    def __iter__(self):
        """Yield each item record from head to tail."""
        current = self.head
        while current is not None:
            yield current.data
            current = current.next
