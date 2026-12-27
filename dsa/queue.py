"""
dsa/queue.py - Custom FIFO Queue for F5 (Item Claims).

Stores pending claims in first-in, first-out (FIFO) order using linked
nodes (front and rear pointers). Does not use Python deque or list.
"""


class QueueNode:
    """A single node in the FIFO claim queue."""

    def __init__(self, data):
        self.data = data
        self.next = None


class ClaimQueue:
    """First-In, First-Out (FIFO) queue for pending found-item claims."""

    def __init__(self):
        self.front = None
        self.rear = None
        self.count = 0

    def is_empty(self):
        """Return True when there are no pending claims in the queue."""
        return self.front is None

    def clear(self):
        """Remove all nodes from the queue."""
        self.front = None
        self.rear = None
        self.count = 0

    def enqueue(self, claim):
        """Add a new claim at the rear of the queue in O(1) time."""
        new_node = QueueNode(claim)

        if self.rear is None:
            # First node becomes both front and rear
            self.front = new_node
            self.rear = new_node
        else:
            # Link current rear to the new node, then advance rear
            self.rear.next = new_node
            self.rear = new_node

        self.count += 1
        return claim

    def dequeue(self):
        """Remove and return the oldest claim from the front, or None if empty."""
        if self.front is None:
            return None

        removed = self.front
        self.front = self.front.next

        # If the queue became empty, also reset rear to None
        if self.front is None:
            self.rear = None

        self.count -= 1
        return removed.data

    def peek(self):
        """Return the front claim without removing it, or None if empty."""
        if self.front is None:
            return None
        return self.front.data

    def __len__(self):
        """Return total number of pending claims in the queue."""
        return self.count

    def __iter__(self):
        """Yield pending claims from front (oldest) to rear (newest)."""
        current = self.front
        while current is not None:
            yield current.data
            current = current.next


def next_claim_id(pending_queue, processed_list, prefix="CLM"):
    """Find the highest existing CLM-### ID across pending and processed claims."""
    highest = 0

    for claim in pending_queue:
        raw_id = claim["claim_id"]
        if raw_id.startswith(prefix + "-"):
            suffix = raw_id[len(prefix) + 1 :]
            if suffix.isdigit() and int(suffix) > highest:
                highest = int(suffix)

    for claim in processed_list:
        raw_id = claim["claim_id"]
        if raw_id.startswith(prefix + "-"):
            suffix = raw_id[len(prefix) + 1 :]
            if suffix.isdigit() and int(suffix) > highest:
                highest = int(suffix)

    return f"{prefix}-{highest + 1:03d}"
