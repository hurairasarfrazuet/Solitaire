import unittest

from core.data_structures import Queue, Stack


class DataStructureTests(unittest.TestCase):
    def test_stack_is_last_in_first_out(self):
        stack = Stack()
        stack.push("first")
        stack.push("second")

        self.assertEqual(stack.pop(), "second")
        self.assertEqual(stack.pop(), "first")
        self.assertIsNone(stack.pop())

    def test_queue_is_first_in_first_out(self):
        queue = Queue()
        queue.enqueue("first")
        queue.enqueue("second")

        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(queue.dequeue(), "second")
        self.assertIsNone(queue.dequeue())


if __name__ == "__main__":
    unittest.main()
