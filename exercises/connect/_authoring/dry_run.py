def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    game = step.names["game"]

    def board(label, lines, now=None, way=()):
        """Draw the board with each row half a place further to the right."""
        boxes, places, edges = {}, {}, []
        for row, line in enumerate(lines):
            for column, stone in enumerate(line):
                at = (column, row)
                tone = "green" if at in way else "amber" if at == now else "blue" if stone == "X" else "plain" if stone == "O" else "grey"
                boxes[at] = draw.cell("·" if stone == "." else stone, tone)
                places[at] = (column + row / 2, row * 0.8)
        for column, row in boxes:
            for other in ((column + 1, row), (column, row + 1), (column - 1, row + 1)):
                if other in boxes:
                    edges.append(draw_edge((column, row), other, tone="green" if other in way and (column, row) in way else "grey"))
        return draw_graph(label, boxes, edges, places)

    own = ConnectGame(". O X\nX X O\nO O .")
    figures = []

    def see(now):
        way = [*now.visited, (now.width, now.height)]
        figures.append(board(f"At column {now.width}, row {now.height}: " + ("this is the right side, so X has won" if now.width == own.width - 1 else "an X, but not the right side yet. Try the neighbours"), own.board, way=way))

    winner, _ = trace(lambda: own.get_winner(), "if self.player_reach_dest(player, width, height):", see=see)
    if any(stone != "." for line in game.board for stone in line):
        this = "The board has one place, and X is on it. The left side and the right side are the same place, so X has won."
    else:
        this = "There are no stones, so no walk can even begin. Nobody has won."
    return answer, [
        draw.idea(
            "X wins with an unbroken line of stones from the left side to the right, O with one from the top to the bottom. So start at every stone of the player on the first side, and walk from stone to stone. If we reach the other side, the player has won.",
            "Each place has six neighbours, because every row is moved by half a place. In the text, these are left, right, up, down, up right and down left.",
            "Walking on as far as possible, and going back when there is no way on, is called **depth-first search**.",
        ),
        draw.section("1. This sample", board("The board", game.board), draw.text(this), draw.code(f"return {answer[0]!r}"), code=draw.block("def get_winner(self):")),
        draw.section(
            "2. A larger example of our own",
            board("The board", own.board),
            *figures,
            draw.legend(blue="X", plain="O", green="The way so far", grey="Empty"),
            draw.text("`visited` holds the places on the way, so that the walk doesn't go round in circles."),
            draw.code(f"return {winner!r}"),
            code=draw.block("def walk_board(self, player, width, height, visited=None):"),
        ),
        draw.cost("O(2ⁿ)", "Roughly, in the worst case, where `n` is the number of places. `visited` belongs to one way only. So a place that led nowhere is tried again on every other way, and there can be very many ways. One shared set for all the ways would make it `O(n)`.", "O(n²)", "Each step makes a new list with the way so far, and up to `n` of them are open at once."),
        draw.remember(
            "**Is there a way from one side to the other? → search from every start.**",
            "**Mark what you have visited in one shared set.** In an interview, say this about the code above.",
            "**Write the directions as a list,** and one loop covers them all.",
        ),
    ]
