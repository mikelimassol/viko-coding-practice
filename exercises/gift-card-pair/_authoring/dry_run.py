def dry_run(prices, card):
    answer, steps = trace(lambda: gift_card_pair(prices, card), "if card - price in positions:")
    figures = []
    for now in steps:
        need = card - now.price
        partner = now.positions.get(need)
        found = partner is not None
        figures.append(
            draw.row(
                f"Position {now.position}: {now.price} needs {need}. " + (f"We saw it at position {partner}!" if found else "Not seen yet, so remember this price"),
                draw.cells(prices, "grey", blue=range(now.position), **{"green" if found else "amber": [now.position] + ([partner] if found else [])}),
                result=f"{card} - {now.price} = {need}",
            )
        )
        figures.append(draw.code(f"positions = {now.positions}"))
    return answer, [
        draw.idea(
            f"We want two prices that add up to {card}. For each price, there is exactly one partner that fits: `{card} - price`. So the only question is: **have we seen that partner already?**",
            "A dictionary answers that at once. `positions` maps each price we have seen to its position. Searching the list again for each price would be much slower.",
        ),
        draw.section(
            "1. Look for the partner of each price",
            *figures,
            draw.legend(amber="This price", green="The pair", blue="Already remembered", grey="Not seen yet"),
            code=draw.block("for position, price in enumerate(prices):"),
        ),
        draw.section(
            "2. The answer",
            draw.text("We return positions, not prices, and the partner comes first because it was earlier in the list." if answer else "The list has ended without a pair, so the answer is `None`."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(n)", "`n` is the number of prices. One loop, and a dictionary finds a key in about one step. Trying all the pairs would be `O(n²)`.", "O(n)", "In the worst case, every price is remembered."),
        draw.remember(
            "**Turn \"find two\" into \"have I seen the other one?\"**",
            "**Check before you store,** or a price of 50 would find itself as its partner for 100.",
            "**`setdefault`** stores only if the key is new, so the first position of a price stays.",
        ),
    ]
