"""
dsa/stack.py - Custom LIFO Stack for F6 (Undo Recently Deleted Records).

Stores deleted item snapshots in last-in, first-out (LIFO) order using
linked nodes with a top pointer. Does not use Python list or deque.
"""


class StackNode:
    """A single node in the LIFO undo stack."""

    def __init__(self, data):
        self.data = data
        self.next = None


class UndoStack:
    """Last-In, First-Out (LIFO) stack for restoring deleted item records."""

    def __init__(self):
        self.top = None
        self.count = 0

    def is_empty(self):
        """Return True when there are no deleted items to restore."""
        return self.top is None

    def clear(self):
        """Remove all nodes from the stack."""
        self.top = None
        self.count = 0

    def push(self, item_snapshot):
        """Push a deleted item record onto the top of the stack in O(1) time."""
        new_node = StackNode(item_snapshot)
        new_node.next = self.top
        self.top = new_node
        self.count += 1
        return item_snapshot

    def pop(self):
        """Remove and return the most recently deleted item, or None if empty."""
        if self.top is None:
            return None

        removed = self.top
        self.top = self.top.next
        self.count -= 1
        return removed.data

    def peek(self):
        """Return the most recently deleted item without removing it, or None if empty."""
        if self.top is None:
            return None
        return self.top.data

    def __len__(self):
        """Return total number of deleted records stored on the stack."""
        return self.count

    def __iter__(self):
        """Yield deleted records from top (most recent) to bottom."""
        current = self.top
        while current is not None:
            yield current.data
            current = current.next
