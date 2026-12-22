def dry_run(bucket_one, bucket_two, goal, start_bucket):
    answer, notes = trace(lambda: measure(bucket_one, bucket_two, goal, start_bucket), "key = bucket_str(buckets)", "return (count, goal_bucket, other_bucket)", see=lambda now: (tuple(now.buckets), now.count))
    sizes = (bucket_one, bucket_two)
    names = ("one", "two")
    first = tuple(sizes[i] if names[i] == start_bucket else 0 for i in range(2))
    banned = tuple(0 if names[i] == start_bucket else sizes[i] for i in range(2))

    def moves(state):
        """List what can be done, in the order of the solution."""
        for i in range(2):
            other = 1 - i
            if state[i]:
                yield f"empty {names[i]}", tuple(0 if j == i else state[j] for j in range(2))
            if state[i] != sizes[i]:
                yield f"fill {names[i]}", tuple(sizes[j] if j == i else state[j] for j in range(2))
                amount = min(state[other], sizes[i] - state[i])
                yield f"pour {names[other]} into {names[i]}", tuple(state[j] + amount if j == i else state[j] - amount for j in range(2))

    came, seen = {}, []
    for state, count in notes[:-1]:
        if state in seen or state == banned:
            continue
        seen.append(state)
        for name, after in moves(state):
            if after != first:
                came.setdefault(after, (name, state))
    way = [notes[-1][0]]
    while way[-1] != first:
        way.append(came[way[-1]][1])
    way.reverse()
    rows = [[1, f"fill {start_bucket}", *first]] + [[number, came[state][0], *state] for number, state in enumerate(way[1:], start=2)]
    by_count = {}
    for state, count in notes:
        if state != banned and not any(state in group for group in by_count.values()):
            by_count.setdefault(count, []).append(state)
    rounds = [
        draw.row(f"After {count} action{'s' if count > 1 else ''}", [draw.cell(f"{a}, {b}", "green" if (a, b) == way[-1] else "blue" if (a, b) in way else "grey") for a, b in states])
        for count, states in sorted(by_count.items())
    ]
    return answer, [
        draw.idea(
            "What matters is only how much is in the two buckets. Call that a **state**, such as (3, 0). From each state, there are a few actions: empty a bucket, fill it, or pour one into the other. Each leads to another state.",
            f"We want the fewest actions until {goal} litre{'s are' if goal > 1 else ' is'} in one of the buckets. So search in rounds: all the states after 1 action, then after 2, and so on. This is **breadth-first search**, and the first hit is the shortest way.",
        ),
        draw.section(
            "1. Search in rounds",
            *rounds,
            draw.legend(green=f"{goal} litre{'s' if goal > 1 else ''}: finished", blue="On the shortest way", grey="Also tried"),
            draw.text(f"Each state is listed once, when it is first reached. The state {banned[0]}, {banned[1]} is not allowed: the bucket we started with would be empty and the other one full."),
            code=draw.block("while goal not in buckets:"),
        ),
        draw.section(
            "2. The shortest way",
            draw.table(["Action", "What", "Bucket one", "Bucket two"], rows),
            draw.text(f"{answer[0]} actions, {goal} in bucket {answer[1]}, and {answer[2]} in the other one."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(a × b)", "`a` and `b` are the sizes of the buckets. There are at most (a + 1) × (b + 1) states, and each is looked at once.", "O(a × b)", "The set of visited states, and the list of the ones to visit."),
        draw.remember(
            "**Puzzle with states and actions → breadth-first search.** The graph doesn't have to be given, you make it on the way.",
            "**Remember the states you have seen,** or you fill and empty for ever.",
            "**Use a `deque`:** `to_visit.pop(0)` on a list moves everything up each time.",
        ),
    ]
