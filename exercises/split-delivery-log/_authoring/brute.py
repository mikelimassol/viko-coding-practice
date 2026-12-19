"""Slow but obviously correct. It must time out on the large cases."""


def split_delivery_log(log):
    parts = []
    start = 0
    for cut in range(1, len(log) + 1):
        if not any(customer in log[cut:] for customer in log[start:cut]):
            parts.append([cut - start, len(set(log[start:cut]))])
            start = cut
    return parts
