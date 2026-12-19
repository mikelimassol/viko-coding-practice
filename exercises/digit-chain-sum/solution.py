# Time O(n), space O(1) besides the result.
def digit_chain_sum(first, second, base):
    # A node in front, so that the first digit is not a special case.
    front = ListNode()
    end = front
    carry = 0
    while first is not None or second is not None or carry:
        total = carry
        if first is not None:
            total += first.val
            first = first.next
        if second is not None:
            total += second.val
            second = second.next
        carry, digit = divmod(total, base)
        end.next = ListNode(digit)
        end = end.next
    return front.next
