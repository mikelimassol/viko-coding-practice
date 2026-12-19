# Time O(length), space O(1), in one pass.
def drop_nth_from_end(jobs, n):
    # A node in front, so that removing the first job is not a special case.
    front = ListNode(next=jobs)
    ahead = front
    for _ in range(n):
        ahead = ahead.next
        if ahead is None:
            return jobs
    # ahead stays n steps in front of before. So when ahead is the last job, before is
    # just in front of the job to remove.
    before = front
    while ahead.next is not None:
        before = before.next
        ahead = ahead.next
    before.next = before.next.next
    return front.next
