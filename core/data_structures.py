"""Linked list, Stack (LIFO) and Queue (FIFO) used by the game."""


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def prepend(self, value):
        node = Node(value)
        node.next = self.head
        self.head = node
        if self.tail is None:
            self.tail = node
        self._size += 1

    def append(self, value):
        node = Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def remove_first(self):
        if self.head is None:
            return None
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value

    def is_empty(self):
        return self.head is None

    def peek(self):
        return None if self.head is None else self.head.value

    def __len__(self):
        return self._size

    def __iter__(self):
        current = self.head
        while current:
            yield current.value
            current = current.next


class Stack:
    """LIFO. Iterating yields the top item first."""

    def __init__(self):
        self.items = LinkedList()

    def push(self, item):
        self.items.prepend(item)

    def pop(self):
        return self.items.remove_first()

    def is_empty(self):
        return self.items.is_empty()

    def peek(self):
        return self.items.peek()

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)


class Queue:
    """FIFO. Iterating yields the front item first."""

    def __init__(self):
        self.items = LinkedList()

    def enqueue(self, item):
        self.items.append(item)

    def enqueue_front(self, item):
        """Put an item back at the front (needed to undo a draw)."""
        self.items.prepend(item)

    def dequeue(self):
        return self.items.remove_first()

    def is_empty(self):
        return self.items.is_empty()

    def peek(self):
        return self.items.peek()

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)
