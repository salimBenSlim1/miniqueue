# Development roadmap

This roadmap describes the intended learning path. A stage is not complete just because it appears here; implementation and tests should be added before changing its status.

## 1. Core queue — in progress

- [x] Generate unique, increasing job IDs (within one process).
- [x] Add jobs to a FIFO waiting queue.
- [x] Claim jobs and record worker ownership.
- [x] Complete and fail active jobs.
- [x] Retry failed jobs manually.
- [x] Query job details, worker assignments, and state counts.
- [x] Add basic unit tests.
- [ ] Add invariant checks so a job cannot appear in multiple states.
- [ ] Define behavior for invalid IDs and malformed transitions consistently.

## 2. Workers and concurrency — next

- [ ] Worker abstraction and processing loop.
- [ ] Multiple workers competing for work.
- [ ] Atomic claim operation within one process.
- [ ] Tests that deliberately race workers.
- [ ] Graceful worker shutdown.

## 3. Retry and scheduling

- [ ] Configurable attempt limits.
- [ ] Fixed and exponential backoff.
- [ ] Delayed jobs.
- [ ] Priority scheduling.
- [ ] Dead-letter handling for exhausted jobs.

## 4. Persistence and distributed coordination

- [ ] Redis-backed job storage.
- [ ] Atomic state transitions using Redis transactions or Lua scripts.
- [ ] Worker locks / leases with expiration.
- [ ] Heartbeats and lock renewal.
- [ ] Stalled-job detection and recovery.
- [ ] Recovery after process and machine restarts.

## 5. Delivery guarantees and operations

- [ ] Document at-least-once delivery semantics.
- [ ] Idempotency keys and duplicate-side-effect examples.
- [ ] Rate limiting.
- [ ] Queue events and event history.
- [ ] Metrics and monitoring.
- [ ] Graceful shutdown and draining.
- [ ] Integration and failure-injection tests.

## 6. Visual debugger

- [ ] Display waiting, active, completed, and failed jobs.
- [ ] Show worker ownership and lock expiration.
- [ ] Step through claim, completion, failure, retry, and recovery.
- [ ] Simulate worker crashes and restarts.
- [ ] Inspect the Redis keys involved in each operation.

## Non-goals

MiniQueue is a learning project. The aim is to understand design choices and failure modes, not to claim feature parity with BullMQ or production readiness.
