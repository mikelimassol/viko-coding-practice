"""Slow but obviously correct. It must time out on the large cases."""


def missing_ticket_number(tickets, first):
    missing = []
    for number in range(first, first + len(tickets) + 2):
        if number not in tickets:
            missing.append(number)
    return missing
