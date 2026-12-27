from miniqueue import JobQueue


def main() -> None:
    queue = JobQueue()

    queue.add_job("dev@example.com", "Welcome email")
    queue.add_job("ops@example.com", "Daily report")
    queue.add_job("support@example.com", "Ticket notification")

    worker_a = "worker-a"
    worker_b = "worker-b"

    job_a = queue.claim_job(worker_a)
    job_b = queue.claim_job(worker_b)

    print("Worker A:", job_a)
    print("Worker B:", job_b)

    if job_a is not None:
        queue.complete_job(job_a["id"])

    if job_b is not None:
        queue.fail_job(job_b["id"], "Temporary delivery error")

    print("\nQueue state:")
    print(queue.show_state())
    print("\nCounts:")
    print(queue.get_job_counts())


if __name__ == "__main__":
    main()
