from collections import Counter, deque
from heapq import heapify, heappop, heappush


# Time O(m log d) for a plan of m minutes and d dishes, space O(d) besides the result.
def cooldown_scheduler(orders, cooldown):
    # Dishes that can be made now, as (-orders left, dish): most orders on top.
    ready = [(-count, dish) for dish, count in Counter(orders).items()]
    heapify(ready)
    # Dishes whose pan is hot, as (minute it is ready, -orders left, dish). They cool
    # down in the order in which they were made.
    cooling = deque()
    plan = []
    while ready or cooling:
        minute = len(plan)
        if cooling and cooling[0][0] == minute:
            _, left, dish = cooling.popleft()
            heappush(ready, (left, dish))
        if not ready:
            plan.append(None)
            continue
        left, dish = heappop(ready)
        plan.append(dish)
        if left + 1 < 0:
            cooling.append((minute + cooldown + 1, left + 1, dish))
    return plan
