# MiniQueue

A small Python project for learning how background job queues work by building the core pieces from scratch.

The goal is to understand the engineering decisions behind systems such as [BullMQ](https://docs.bullmq.io/), not to wrap an existing queue library.

> **Status:** early learning project. The current implementation is an in-memory, single-process queue. Distributed processing, crash recovery, and persistence are planned work, not implemented guarantees.

## Why this project?

I wanted to understand what happens behind a job queue instead of treating it as a black box:

- How jobs move through their lifecycle.
- How workers claim work and keep ownership of it.
- What happens when processing fails or a worker disappears.
- How retries, delays, and priorities affect scheduling.
- How multiple workers coordinate without processing the same job at the same time.
- What Redis contributes when the queue needs to work across processes or machines.

I am building it incrementally, testing each design, and keeping notes about the trade-offs.

## Current implementation

The first version uses Python's standard library:

- `dict` stores job records by ID.
- `collections.deque` maintains FIFO waiting order.
- `set` tracks membership in active and terminal states.
- No queue framework or external dependency is required.

The data structures are deliberately separated by responsibility. The queue stores job data once and keeps IDs in the state structures.

### Current lifecycle

```text
add_job
   |
   v
waiting --claim_job(worker_id)--> active
                                  |    |
                                  |    +--complete_job(job_id)--> completed
                                  |
                                  +-------fail_job(job_id)------> failed
```

The implementation is currently sequential. It does not yet provide thread-safe or distributed atomic claiming.

## Quick start

Requires Python 3.10 or newer.

```bash
git clone https://github.com/salimBenSlim1/miniqueue.git
cd miniqueue

python -m unittest discover -s tests -v
python examples/basic_usage.py
python benchmarks/compare_queues.py
```

There are no third-party runtime dependencies.

## Example

```python
from miniqueue import JobQueue

queue = JobQueue()

first = queue.add_job("dev@example.com", "Welcome")
second = queue.add_job("ops@example.com", "Daily report")

job = queue.claim_job(worker_id="worker-1")
if job is not None:
    print(f"Worker received job {job['id']}")
    queue.complete_job(job["id"])

print(queue.show_state())
```

## Project structure

```text
miniqueue/
├── src/
│   └── miniqueue/
│       ├── __init__.py
│       └── queue.py
├── tests/
│   └── test_queue.py
├── examples/
│   └── basic_usage.py
├── benchmarks/
│   └── compare_queues.py
├── docs/
│   └── roadmap.md
├── .gitignore
├── pyproject.toml
└── README.md
```

## Design notes

### Why `dict + deque + set`?

A single list is easy to start with, but searching for jobs and removing from the front can become expensive as the queue grows.

This version uses:

| Structure | Purpose | Typical operation |
|---|---|---|
| `dict` | Look up a job by ID | Average O(1) |
| `deque` | FIFO waiting order | O(1) append / popleft |
| `set` | Check and update state membership | Average O(1) |

This is a useful in-memory model, not a claim that every production queue should use the same structures. The right design depends on scheduling rules, persistence, concurrency, and operational requirements.

## Roadmap

See [docs/roadmap.md](docs/roadmap.md) for the planned stages, including:

1. Job lifecycle and state invariants.
2. Multiple workers and atomic claiming.
3. Retry policies and exponential backoff.
4. Delayed jobs and priorities.
5. Persistence with Redis.
6. Locks, leases, heartbeats, and stalled-job recovery.
7. At-least-once delivery and idempotent handlers.
8. Rate limiting, events, graceful shutdown, and monitoring.
9. A small visual debugger for inspecting queue state and worker activity.

Features will be marked complete only after implementation and tests exist.

## Scope

MiniQueue is an educational project. It is not a production-ready replacement for BullMQ, Celery, RQ, or other mature job-processing systems.

## License

MIT
