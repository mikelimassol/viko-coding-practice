def dry_run(hands):
    answer = best_hands(hands)
    names = {9: "five of a kind", 8: "straight flush", 7: "four of a kind", 6: "full house", 5: "flush", 4: "straight", 3: "three of a kind", 2: "two pairs", 1: "one pair", 0: "high card"}
    rows, figures = [], []
    best = max(map(hand_rank, hands))
    for number, hand in enumerate(hands, start=1):
        category, ranks = hand_rank(hand)
        rows.append([hand, names[category], f"({category}, {ranks})"])
        cards = hand.split()
        figures.append(draw.row(f"Hand {number}: {names[category]}, highest card {ranks[0]}", draw.cells(cards, "green" if (category, ranks) == best else "grey")))
    return answer, [
        draw.idea(
            "Poker has many rules, but comparing hands gets easy if each hand becomes **one value that Python can compare**. That value is a pair: how good the kind of hand is (0 to 9), and the card values for a tie.",
            "Python compares pairs from left to right: first the kind. Only if that is equal, the highest card, then the next, and so on. That is exactly the rule of poker.",
        ),
        draw.section(
            "1. Give every hand its value",
            draw.text("`'..23456789TJQKA'.index(card)` turns a card into a number: 2 is 2, J is 11, Q is 12, K is 13 and A is 14. `groups` counts how often each value comes up, and its sizes tell the kind: `(2, 2, 1)` is two pairs."),
            draw.table(["Hand", "Kind", "Value"], rows),
            draw.text("*High card* means that the hand is none of the special ones, so only its card values count."),
            code=draw.block("card_ranks = ['..23456789TJQKA'.index(idx) for idx, _ in hand]", "counts, ranks = zip(*groups)"),
        ),
        draw.section(
            "2. Keep the best",
            *figures,
            draw.legend(green="Best", grey="Beaten") if len(hands) > 1 else draw.text("There is only one hand, so it wins."),
            draw.text("A better hand starts a new list, and an equally good one joins the list. So a tie returns all the winners."),
            draw.code(f"return {answer}"),
            code=draw.block("for idx in iterable:"),
        ),
        draw.cost("O(n)", "`n` is the number of hands. A hand always has five cards, so working out its value takes about the same small time for each.", "O(n)", "If all the hands are equally good, all of them are in the answer."),
        draw.remember(
            "**Turn the rules into a value to compare,** and `>` does the rest.",
            "**Tuples compare from left to right,** which is perfect for tie-breakers.",
            "**An ace can also be a 1,** in the straight 5, 4, 3, 2, 1. The solution treats it as a special case.",
        ),
    ]
