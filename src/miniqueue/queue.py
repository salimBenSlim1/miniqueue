from collections import deque
from typing import Any


class JobQueue:
    """An in-memory FIFO job queue for learning queue fundamentals.

    This implementation is single-process and not thread-safe.
    It does not provide persistence, leases, or crash recovery.
    """

    def __init__(self) -> None:
        self.jobs: dict[int, dict[str, Any]] = {}
        self.waiting: deque[int] = deque()
        self.active: set[int] = set()
        self.completed: set[int] = set()
        self.failed: set[int] = set()
        self._next_id = 0

    def add_job(self, email: str, subject: str) -> dict[str, Any]:
        self._next_id += 1
        job_id = self._next_id

        job = {
            "id": job_id,
            "email": email,
            "subject": subject,
            "status": "waiting",
            "worker_id": None,
            "attempts": 0,
            "error": None,
        }

        self.jobs[job_id] = job
        self.waiting.append(job_id)
        return job

    def claim_job(self, worker_id: str) -> dict[str, Any] | None:
        if not self.waiting:
            return None

        job_id = self.waiting.popleft()
        job = self.jobs[job_id]

        job["status"] = "active"
        job["worker_id"] = worker_id
        job["attempts"] += 1
        self.active.add(job_id)

        return job

    def complete_job(self, job_id: int) -> bool:
        if job_id not in self.active:
            return False

        self.active.remove(job_id)
        self.completed.add(job_id)

        job = self.jobs[job_id]
        job["status"] = "completed"
        job["worker_id"] = None
        job["error"] = None
        return True

    def fail_job(self, job_id: int, reason: str) -> bool:
        if job_id not in self.active:
            return False

        self.active.remove(job_id)
        self.failed.add(job_id)

        job = self.jobs[job_id]
        job["status"] = "failed"
        job["worker_id"] = None
        job["error"] = reason
        return True

    def retry_job(self, job_id: int) -> bool:
        if job_id not in self.failed:
            return False

        self.failed.remove(job_id)
        self.jobs[job_id]["status"] = "waiting"
        self.jobs[job_id]["worker_id"] = None
        self.jobs[job_id]["error"] = None
        self.waiting.append(job_id)
        return True

    def get_job(self, job_id: int) -> dict[str, Any] | None:
        return self.jobs.get(job_id)

    def get_worker_jobs(self, worker_id: str) -> list[dict[str, Any]]:
        return [
            self.jobs[job_id]
            for job_id in self.active
            if self.jobs[job_id]["worker_id"] == worker_id
        ]

    def get_queue_size(self) -> int:
        return len(self.waiting)

    def get_job_counts(self) -> dict[str, int]:
        return {
            "waiting": len(self.waiting),
            "active": len(self.active),
            "completed": len(self.completed),
            "failed": len(self.failed),
        }

    def show_state(self) -> dict[str, list[int]]:
        return {
            "waiting": list(self.waiting),
            "active": sorted(self.active),
            "completed": sorted(self.completed),
            "failed": sorted(self.failed),
        }
