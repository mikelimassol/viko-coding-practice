def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    given = step.names["input_dominoes"]
    own = [(2, 5), (6, 3), (5, 3), (6, 2)]
    _, tries = trace(lambda: can_chain(own), "if chain is not None and chain[0][0] == chain[-1][1]:", see=lambda now: (now.perm, now.chain))

    def show(dominoes, tone):
        return [draw.cell(f"{a}|{b}", tone) for a, b in dominoes]

    figures = []
    for number, (order, chain) in enumerate(tries, start=1):
        if chain is None:
            fits = 1
            while reduce(build_chain, order[1 : fits + 1], [order[0]]) is not None:
                fits += 1
            cells = draw.cells([f"{a}|{b}" for a, b in order], "grey", green=range(fits), red=[fits])
            figures.append(draw.row(f"Order {number}: {order[fits][0]}|{order[fits][1]} doesn't fit behind the ones before it", cells))
        else:
            figures.append(draw.row(f"Order {number}: all of them fit, some of them turned around", show(chain, "green"), result=f"begins with {chain[0][0]} and ends with {chain[-1][1]}"))
    this = (
        draw.text(f"One domino, {given[0][0]}|{given[0][1]}. Both its ends are the same, so it is a closed chain by itself.")
        if given
        else draw.text("There are no dominoes. The empty chain is fine, so the answer is an empty list.")
    )
    return answer, [
        draw.idea(
            "In a chain, touching halves must have the same number, and because the chain is closed, the last number must be the same as the first. Which order works? The simple way: **try all the orders**.",
            "For each order, put down one domino after another. A domino may be turned around. If one doesn't fit, this order is no good, and the next one is tried.",
        ),
        draw.section("1. This sample", this, draw.code(f"return {can_chain(given)}"), code="if not any(dominoes):\n    return []"),
        draw.section(
            "2. A larger example of our own",
            draw.row("The dominoes", show(own, "blue")),
            *figures,
            draw.legend(green="Fits", red="Doesn't fit", grey="Not tried any more"),
            draw.text("`reduce` puts the dominoes down one by one: it gives the chain so far and the next domino to `build_chain`, which returns the longer chain, or `None`."),
            code=draw.block("for perm in permutations(dominoes):"),
        ),
        draw.section(
            "3. How a domino is added",
            draw.text("Compare the last number of the chain with both halves. If the second half fits, turn the domino around. Only while there is a single domino in the chain, that one may be turned as well."),
            code=draw.block("def build_chain(chain, domino):"),
        ),
        draw.cost("O(n!)", "`n` is the number of dominoes. The number of orders is 1 × 2 × 3 … × n, which grows extremely fast: 4 dominoes have 24 orders, 10 have more than 3 million. Going back at the first domino that doesn't fit would save much of it.", "O(n)", "One order and one chain at a time."),
        draw.remember(
            "**`permutations` gives all the orders.** That is fine for a few items only.",
            "**The numbers are places, the dominoes are ways between them.** Then the question is: can I use every way once and come back? Such a round trip exists if all the ways are connected and every number comes up an even number of times.",
            "**Don't forget the closing check** between the last and the first.",
        ),
    ]
