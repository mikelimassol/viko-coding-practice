"""Slow but obviously correct. It must time out on the large cases."""


def drop_nth_from_end(jobs, n):
    kept = []
    job = jobs
    while job is not None:
        if count_from(job) != n:
            kept.append(job.val)
        job = job.next
    first = None
    for value in reversed(kept):
        first = ListNode(value, first)
    return first


def count_from(job):
    count = 0
    while job is not None:
        count += 1
        job = job.next
    return count
