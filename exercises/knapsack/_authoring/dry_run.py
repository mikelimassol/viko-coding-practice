def dry_run(maximum_weight, items):
    answer = maximum_value(maximum_weight, items)
    own, limit = [{"weight": 1, "value": 3}, {"weight": 3, "value": 5}, {"weight": 4, "value": 7}], 5
    result, notes = trace(lambda: maximum_value(limit, own), "return totals[maximum_weight][len(items)]", see=lambda now: [list(line) for line in now.totals])
    totals = notes[0]
    taken, weight = [], limit
    path = [(limit, len(own))]
    for index in range(len(own), 0, -1):
        if totals[weight][index] != totals[weight][index - 1]:
            taken.append(index)
            weight -= own[index - 1]["weight"]
        path.append((weight, index - 1))
    header = [draw.cell("limit"), draw.cell("no items"), *[draw.cell(f"+ item {number}") for number in range(1, len(own) + 1)]]
    grid = [header] + [[draw.cell(row), *[draw.cell(value, "green" if (row, column) in path else "grey") for column, value in enumerate(totals[row])]] for row in range(limit + 1)]
    rows = []
    for index in range(1, len(own) + 1):
        item = own[index - 1]
        without = totals[limit][index - 1]
        rest = limit - item["weight"]
        rows.append([f"{index}: weight {item['weight']}, value {item['value']}", without, f"{item['value']} + {totals[rest][index - 1]} = {item['value'] + totals[rest][index - 1]}", totals[limit][index]])
    this = "There are no items, so the value is 0." if not items else f"The only item weighs {items[0]['weight']}, which is more than {maximum_weight}. It doesn't fit, so the value is 0."
    return answer, [
        draw.idea(
            "Each item can be taken or left. Trying all the groups of items would take 2 × 2 × 2 … steps. Taking the most valuable item first can be wrong, because it may use up all the room.",
            "Go through the items one by one, and ask for **each weight limit**: is it better to leave this item, or to take it? If we take it, its weight is gone, and for the rest we need the best value of the **smaller limit without this item**. That stands in the table already. This is **dynamic programming**.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer}"), code="return totals[maximum_weight][len(items)]"),
        draw.section(
            f"2. A larger example of our own, with the limit {limit}",
            draw.table([f"Item, at the limit {limit}", "Leave it", "Take it: value + rest", "Better"], rows),
            draw.grid("totals: the best value for each limit", grid),
            draw.text(f"Follow the green boxes back from the last one. Where the value changes, the item was taken: here {' and '.join(f'item {number}' for number in reversed(taken))}. Item 3 alone has the highest value, but there is still room for item 1."),
            draw.code(f"return {result}"),
            code=draw.block("if item['weight'] <= weight:"),
        ),
        draw.cost("O(W × n)", "`W` is the weight limit and `n` the number of items. The table has one box for each pair, and each needs one comparison.", "O(W × n)", "The whole table is kept. One line for each item would be enough, because only the line before is used."),
        draw.remember(
            "**Take it or leave it, with a limit → the knapsack table.**",
            "**Each item only once: read from the column before.**",
            "**The time depends on the limit itself.** For a limit of a billion, this table is too large.",
        ),
    ]
