"""Slow but obviously correct. It must time out on the large cases."""


def cooldown_scheduler(orders, cooldown):
    left = {dish: orders.count(dish) for dish in sorted(set(orders))}
    ready_at = dict.fromkeys(left, 0)
    plan = []
    while any(left.values()):
        chosen = None
        for dish, count in left.items():
            if count > 0 and ready_at[dish] <= len(plan):
                if chosen is None or count > left[chosen]:
                    chosen = dish
        if chosen is not None:
            left[chosen] -= 1
            ready_at[chosen] = len(plan) + cooldown + 1
        plan.append(chosen)
    return plan
