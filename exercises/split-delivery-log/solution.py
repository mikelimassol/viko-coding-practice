# Time O(n), space O(customers).
def split_delivery_log(log):
    last = {customer: position for position, customer in enumerate(log)}
    parts = []
    start = end = 0
    customers = set()
    for position, customer in enumerate(log):
        customers.add(customer)
        # The part has to go on until the last delivery to this customer.
        end = max(end, last[customer])
        if position == end:
            parts.append([position - start + 1, len(customers)])
            start = position + 1
            customers = set()
    return parts
