# Time O(n), space O(1).
def missing_ticket_number(tickets, first):
    sold = range(first, first + len(tickets) + 2)
    # Every ticket that was handed in is XORed in twice and cancels out. What is left
    # is the XOR of the two missing numbers.
    both = 0
    for number in sold:
        both ^= number
    for number in tickets:
        both ^= number

    # The two differ in this bit, so it parts all the numbers into two groups with
    # one missing number each.
    bit = both & -both
    one = 0
    for number in sold:
        if number & bit:
            one ^= number
    for number in tickets:
        if number & bit:
            one ^= number
    return sorted([one, one ^ both])
