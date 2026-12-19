"""Slow but obviously correct. It must time out on the large cases."""


def running_balance_queries(changes, periods):
    answers = []
    for first, last in periods:
        total = 0
        for day, change in enumerate(changes, start=1):
            if first <= day <= last:
                total += change
        answers.append(total)
    return answers
