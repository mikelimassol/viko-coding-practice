def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    board = step.names["board"]
    whole = "territories" in step.names

    def picture(label, tones):
        return draw.grid(
            label,
            [[draw.cell(stone if stone != " " else "·", tones.get((column, row), "plain" if stone != " " else "grey")) for column, stone in enumerate(line)] for row, line in enumerate(board.board)],
        )

    def around(squares):
        return {
            (x + dx, y + dy)
            for x, y in squares
            for dx, dy in DIRECTIONS
            if board.valid(x + dx, y + dy) and board.board[y + dy][x + dx] in STONES
        }

    if whole:
        found = step.names["territories"]
        tones = {at: {"B": "blue", "W": "green", "": "red"}[owner] for owner, squares in found.items() for at in squares}
        parts = [
            draw.section(
                "1. Look at every empty place that has no owner yet",
                picture("The board", {}),
                picture("Each territory with its owner", tones),
                draw.legend(blue="Belongs to black", green="Belongs to white", plain="A stone"),
                draw.text("After one search, all the places of that territory are in `visited`, so the search doesn't start there again."),
                *[draw.code(f"territories[{name}] = {sorted(found[owner])}") for name, owner in (("BLACK", BLACK), ("WHITE", WHITE), ("NONE", NONE))],
                code=draw.block("def territories(self):"),
            ),
            draw.section(
                "2. Who is the owner?",
                draw.text("If only one colour touches the territory, it belongs to that colour. If both do, or none, it belongs to nobody."),
                code=draw.block("def territory(self, x, y):"),
            ),
        ]
    else:
        call = script[1]["run"]
        x, y = int(call.split("x=")[1].split(",")[0]), int(call.split("y=")[1].split(")")[0])
        _, seen = trace(lambda: board.territory(x, y), "for direction in DIRECTIONS:", see=lambda now: (now.width, now.height))
        order = list(dict.fromkeys(seen))
        figures = []
        for number, at in enumerate(order, start=1):
            stones = around(order[:number])
            tones = {place: "red" for place in stones} | {place: "green" for place in order[:number]} | {at: "amber"}
            figures.append(picture(f"At ({at[0]}, {at[1]}): an empty place, so it belongs to the territory. Look at its neighbours", tones))
        colours = sorted({board.board[row][column] for column, row in around(order)})
        parts = [
            draw.section(
                f"1. Walk from ({x}, {y}) over all the empty places",
                *figures,
                draw.legend(amber="Here now", green="In the territory", red="A stone that touches it"),
                draw.text("Places are (column, row), counted from the top left. A stone stops the walk, and its colour is noted."),
                code=draw.block("def walk(self, width, height, visited_territory=None, visited_coords=None, visited_stones=None):"),
            ),
            draw.section(
                "2. Who is the owner?",
                draw.text(f"The territory touches only {' and '.join({'B': 'black', 'W': 'white'}[colour] for colour in colours)} stones, so it belongs to that colour. If it touched both colours, it would belong to nobody."),
                draw.code(f"territory = {sorted(order)}"),
                code="if len(visited_stones) == 1:\n    return (visited_stones[0], result)\nreturn (NONE, result)",
            ),
        ]
    return answer, [
        draw.idea(
            "A territory is a group of empty places that hang together. To find it, start at one empty place and go to all the empty neighbours, then to their neighbours, and so on. This is called a **flood fill**, because it spreads like water.",
            "On the way, note which colours of stones we bump into. They decide who owns the territory.",
        ),
        *parts,
        draw.cost("O(2ⁿ)", "Roughly, in the worst case, where `n` is the number of places. The code only remembers the places on the way to the current one, so in a large empty area it comes to the same place again and again. One shared set of visited places would make it `O(n)`.", "O(n²)", "Every step makes new lists with the way so far."),
        draw.remember(
            "**A connected area → flood fill** from one of its places.",
            "**Mark visited places in one shared set,** or large areas take for ever.",
            "**`board[y][x]`:** first the row, then the column. This is easy to mix up.",
        ),
    ]
