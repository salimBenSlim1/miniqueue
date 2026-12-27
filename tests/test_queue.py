import unittest

from miniqueue import JobQueue


class JobQueueTests(unittest.TestCase):
    def setUp(self):
        self.queue = JobQueue()

    def test_add_job_assigns_increasing_ids_and_waiting_state(self):
        first = self.queue.add_job("a@example.com", "First")
        second = self.queue.add_job("b@example.com", "Second")

        self.assertEqual(first["id"], 1)
        self.assertEqual(second["id"], 2)
        self.assertEqual(self.queue.show_state()["waiting"], [1, 2])

    def test_claim_is_fifo_and_assigns_worker(self):
        self.queue.add_job("a@example.com", "First")
        self.queue.add_job("b@example.com", "Second")

        job = self.queue.claim_job("worker-a")

        self.assertEqual(job["id"], 1)
        self.assertEqual(job["worker_id"], "worker-a")
        self.assertEqual(job["status"], "active")
        self.assertEqual(job["attempts"], 1)
        self.assertEqual(self.queue.show_state()["waiting"], [2])

    def test_claim_empty_queue_returns_none(self):
        self.assertIsNone(self.queue.claim_job("worker-a"))

    def test_complete_only_accepts_active_job(self):
        job = self.queue.add_job("a@example.com", "First")

        self.assertFalse(self.queue.complete_job(job["id"]))
        self.queue.claim_job("worker-a")
        self.assertTrue(self.queue.complete_job(job["id"]))
        self.assertEqual(job["status"], "completed")
        self.assertIsNone(job["worker_id"])

    def test_fail_and_retry(self):
        job = self.queue.add_job("a@example.com", "First")
        self.queue.claim_job("worker-a")

        self.assertTrue(self.queue.fail_job(job["id"], "SMTP unavailable"))
        self.assertEqual(job["error"], "SMTP unavailable")
        self.assertEqual(self.queue.show_state()["failed"], [1])

        self.assertTrue(self.queue.retry_job(job["id"]))
        self.assertEqual(self.queue.show_state()["waiting"], [1])
        self.assertEqual(job["status"], "waiting")
        self.assertIsNone(job["worker_id"])

    def test_worker_jobs(self):
        self.queue.add_job("a@example.com", "First")
        self.queue.add_job("b@example.com", "Second")
        self.queue.claim_job("worker-a")
        self.queue.claim_job("worker-b")

        self.assertEqual(
            [job["id"] for job in self.queue.get_worker_jobs("worker-a")],
            [1],
        )

    def test_counts(self):
        self.queue.add_job("a@example.com", "First")
        self.queue.add_job("b@example.com", "Second")
        self.queue.claim_job("worker-a")
        self.queue.complete_job(1)

        self.assertEqual(
            self.queue.get_job_counts(),
            {"waiting": 1, "active": 0, "completed": 1, "failed": 0},
        )


if __name__ == "__main__":
    unittest.main()
