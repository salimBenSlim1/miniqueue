"""Small local benchmark for comparing queue data-structure approaches.

This is an educational microbenchmark, not a rigorous performance study.
Run several times on an otherwise idle machine before drawing conclusions.
"""

from collections import deque
from time import perf_counter


class SingleListQueue:
    def __init__(self):
        self.jobs = []
        self.next_id = 0

    def add(self):
        self.next_id += 1
        job = {"id": self.next_id, "status": "waiting"}
        self.jobs.append(job)
        return job

    def claim(self):
        for job in self.jobs:
            if job["status"] == "waiting":
                job["status"] = "active"
                return job
        return None

    def complete(self, job_id):
        for job in self.jobs:
            if job["id"] == job_id and job["status"] == "active":
                job["status"] = "completed"
                return True
        return False


class FourListQueue:
    def __init__(self):
        self.waiting = []
        self.active = []
        self.completed = []
        self.next_id = 0

    def add(self):
        self.next_id += 1
        job = {"id": self.next_id, "status": "waiting"}
        self.waiting.append(job)
        return job

    def claim(self):
        if not self.waiting:
            return None
        job = self.waiting.pop(0)
        job["status"] = "active"
        self.active.append(job)
        return job

    def complete(self, job_id):
        for index, job in enumerate(self.active):
            if job["id"] == job_id:
                job["status"] = "completed"
                self.completed.append(self.active.pop(index))
                return True
        return False


class DictionaryDequeQueue:
    def __init__(self):
        self.jobs = {}
        self.waiting = deque()
        self.active = set()
        self.completed = set()
        self.next_id = 0

    def add(self):
        self.next_id += 1
        job_id = self.next_id
        self.jobs[job_id] = {"id": job_id, "status": "waiting"}
        self.waiting.append(job_id)
        return self.jobs[job_id]

    def claim(self):
        if not self.waiting:
            return None
        job_id = self.waiting.popleft()
        job = self.jobs[job_id]
        job["status"] = "active"
        self.active.add(job_id)
        return job

    def complete(self, job_id):
        if job_id not in self.active:
            return False
        self.active.remove(job_id)
        self.completed.add(job_id)
        self.jobs[job_id]["status"] = "completed"
        return True


def measure(label, queue_type, total_jobs=20_000, jobs_to_process=10_000):
    queue = queue_type()
    started = perf_counter()

    for _ in range(total_jobs):
        queue.add()
    added_at = perf_counter()

    claimed = []
    for _ in range(jobs_to_process):
        job = queue.claim()
        if job is not None:
            claimed.append(job["id"])
    claimed_at = perf_counter()

    for job_id in claimed:
        queue.complete(job_id)
    completed_at = perf_counter()

    print(
        f"{label:24} "
        f"add={added_at - started:.4f}s  "
        f"claim={claimed_at - added_at:.4f}s  "
        f"complete={completed_at - claimed_at:.4f}s  "
        f"total={completed_at - started:.4f}s"
    )


if __name__ == "__main__":
    print("Times vary by machine and Python version; run more than once.")
    measure("Single list", SingleListQueue)
    measure("Four lists", FourListQueue)
    measure("Dict + deque + sets", DictionaryDequeQueue)
