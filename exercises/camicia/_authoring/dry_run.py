def dry_run(player_a, player_b):
    answer, steps = trace(
        lambda: simulate_game(player_a, player_b),
        "if not active_hand:",
        "pile.append(card_val)",
        "return {",
    )
    figures = []
    hands = {"A": list(player_a), "B": list(player_b)}
    table = []
    for now in steps:
        if now.line != "if not active_hand:":
            continue
        if not now.active_hand:
            figures.append(draw.text(f"**Player {now.turn}'s turn, but the hand is empty.** The game is over, and the other player gets the pile. That counts as one more trick."))
            continue
        card = hands[now.turn].pop(0)
        table.append(card)
        other = "B" if now.turn == "A" else "A"
        figures.append(draw.text(f"**Player {now.turn} plays {card}.** It is a number card, so there is nothing to pay and it is player {other}'s turn."))
        figures.append(draw.row("Hand of A", draw.cells(hands["A"], "blue")))
        figures.append(draw.row("Hand of B", draw.cells(hands["B"], "green")))
        figures.append(draw.row("Pile on the table", draw.cells(table, "amber")))
    return answer, [
        draw.idea(
            "This is a **simulation**: play the game exactly by its rules, one card at a time, and count along. No clever formula is needed, but the bookkeeping must be right.",
            "The rule: J, Q, K and A demand 1, 2, 3 or 4 cards from the other player. `current_debt` is how many are still to be paid. If they are all number cards, the player who laid the demanding card takes the pile, which is called a *trick*.",
            "Some games never end. To notice that, the solution stores the hands at the start of every new pile in a **set**. If the same hands come back, everything will repeat for ever: a loop.",
        ),
        draw.section(
            "1. Turn the cards into numbers",
            draw.text("Only the demand matters for the rules, so a number card becomes 0."),
            draw.table(["Card", "Value"], [["J", 1], ["Q", 2], ["K", 3], ["A", 4], ["any number", 0]]),
            code=draw.block("def get_value(card):"),
        ),
        draw.section(
            "2. Play",
            *figures,
            draw.legend(blue="Player A", green="Player B", amber="On the table"),
            code=draw.block("active_hand = hand_a if turn == \"A\" else hand_b", "cards_played += 1"),
        ),
        draw.section(
            "3. The answer",
            draw.text(f"{answer['cards']} cards were played, and there was {answer['tricks']} trick. There were no face cards here, so nobody ever had to pay."),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(c × n)", "`c` is the number of cards played and `n` the number of cards in the game. `pop(0)` takes the first card of a list and moves all the others up, which is up to n steps. A `deque` would do it in one.", "O(s × n)", "`s` is the number of times a new pile starts. The set keeps a copy of both hands for each."),
        draw.remember(
            "**A simulation follows the rules literally.** Keep each piece of state in its own variable.",
            "**Seen this state before? Then it loops.** Keep the states in a set.",
            "**Use a `deque`** when you take from the front often.",
        ),
    ]
