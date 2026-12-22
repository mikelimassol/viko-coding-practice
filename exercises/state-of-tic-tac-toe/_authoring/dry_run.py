def dry_run(board):
    answer = gamestate(board)
    lines = [[(row, column) for column in range(3)] for row in range(3)]
    lines += [[(row, column) for row in range(3)] for column in range(3)]
    lines += [[(i, i) for i in range(3)], [(i, 2 - i) for i in range(3)]]
    won = {player: [line for line in lines if all(board[row][column] == player for row, column in line)] for player in "XO"}
    places = {place for found in won.values() for line in found for place in line}
    x_count, o_count = [sum(row.count(player) for row in board) for player in "XO"]
    names = {"X": "yes" if won["X"] else "no", "O": "yes" if won["O"] else "no"}

    def picture(label, tone):
        return draw.grid(label, [[draw.cell(sign if sign != " " else "·", tone(row, column, sign)) for column, sign in enumerate(line)] for row, line in enumerate(board)])

    return answer, [
        draw.idea(
            "There are only eight lines on the board: three rows, three columns and two diagonals. Somebody has won if one of them holds the same sign three times.",
            "But first: **can this board exist at all**? X begins, and the players take turns. So there are as many X as O, or one X more. And when somebody has won, the game is over, so nobody may have played on.",
        ),
        draw.section(
            "1. Count the signs",
            picture("The board", lambda row, column, sign: {"X": "blue", "O": "amber"}.get(sign, "grey")),
            draw.text(f"{x_count} times X and {o_count} times O. " + ("X was the last to play. That is allowed." if x_count == o_count + 1 else "O was the last to play. That is allowed.")),
            code=draw.block("if o_count > x_count:", 'raise ValueError("Wrong turn order: X went twice")'),
        ),
        draw.section(
            "2. Has somebody won?",
            picture("X has a full line" if won["X"] else "O has a full line" if won["O"] else "No line is full", lambda row, column, sign: "green" if (row, column) in places else "grey"),
            draw.table(["Player", "Has won"], [["X", names["X"]], ["O", names["O"]]]),
            code=draw.block("def check_if_won(player):"),
        ),
        draw.section(
            "3. The answer",
            draw.text("X has won and was the last to play, so everything fits. With as many O as X, O would have played on after the end, and that is an error." if won["X"] else "Nobody has won yet."),
            draw.code(f"return {answer!r}"),
            code=draw.block("if x_won:"),
        ),
        draw.cost("O(1)", "The board always has 9 squares and 8 lines. For a board of size n, it would be O(n²).", "O(1)", "Only a few numbers."),
        draw.remember(
            "**First ask whether the input is possible,** then work out the answer.",
            "**The two diagonals: `[i][i]` and `[i][2 - i]`.**",
            "**The order of the checks matters:** a full board can still be a win, so *draw* comes last.",
        ),
    ]
