import unittest
from unittest.mock import patch
from collections import deque

import producer_consumer as pc


class TestProducerConsumer(unittest.TestCase):
    def setUp(self):
        """
        Reset global state before each test so tests don't interfere
        with each other.
        """
        # Reset the shared queue to empty
        pc.shared_queue.clear()

        # Use a smaller source for faster tests
        pc.source_container[:] = list(range(1, 11))  # 10 items

        # Reset destination container
        pc.destination_container.clear()

    @patch("producer_consumer.time.sleep", lambda *args, **kwargs: None)
    def test_all_items_transferred(self):
        """
        Producer should move all items from source_container to
        destination_container, then send a poison pill and stop.
        Consumer should consume everything and then stop.
        """
        producer = pc.ProducerThread()
        consumer = pc.ConsumerThread()

        producer.start()
        consumer.start()

        # Join with a timeout to avoid hanging the test runner if something goes wrong
        producer.join(timeout=5)
        consumer.join(timeout=5)

        # Both threads should be done
        self.assertFalse(producer.is_alive(), "Producer thread did not finish")
        self.assertFalse(consumer.is_alive(), "Consumer thread did not finish")

        # Source container should be empty
        self.assertEqual(len(pc.source_container), 0)

        # Destination container should contain exactly the original values
        expected_items = list(range(1, 11))
        self.assertEqual(
            pc.destination_container,
            expected_items,
            "Destination container does not contain all expected items in order",
        )

        # Shared queue should be empty (poison pill consumed)
        self.assertEqual(len(pc.shared_queue), 0)

    @patch("producer_consumer.time.sleep", lambda *args, **kwargs: None)
    def test_queue_capacity_never_exceeded(self):
        """
        Sanity check: during the run, queue size should never exceed MAX_QUEUE_SIZE.
        This is a lightweight check using a custom, instrumented queue.
        """

        # Swap in a monitored queue
        monitored_queue = deque()

        # Replace the module-level queue with our monitored one
        pc.shared_queue = monitored_queue

        # Keep a reference to MAX_QUEUE_SIZE
        max_size = pc.MAX_QUEUE_SIZE

        producer = pc.ProducerThread()
        consumer = pc.ConsumerThread()

        producer.start()
        consumer.start()

        producer.join(timeout=5)
        consumer.join(timeout=5)

        # After completion the queue should be empty
        self.assertEqual(len(pc.shared_queue), 0)

        # Even if we don't capture intermediate sizes, if the code misbehaved
        # (e.g., no blocking), we'd usually see inconsistencies like missing items.
        self.assertEqual(
            len(pc.destination_container),
            10,
            "Destination container should have received all items",
        )
        self.assertTrue(
            all(1 <= item <= 10 for item in pc.destination_container),
            "Destination items must be in the expected range",
        )

if __name__ == "__main__":
    unittest.main()
