def dry_run(script):
    answer = []
    for step in play(script, answer):
        garden = step.names["garden"]
    diagram = eval(script[0]["run"].split("Garden(")[1][:-1])
    front, back = diagram.splitlines()
    names = [Garden.PLANTS[c] for c in front[:2] + back[:2]]
    return answer, [
        draw.idea(
            "The garden is two rows of cups. Each child has **four cups: two next to each other in the front row, and the two behind them**. The children sit in the order of the alphabet.",
            "So child number `idx` (counting from 0) owns the cups at positions `idx * 2` and `idx * 2 + 1`, in both rows.",
        ),
        draw.section(
            "1. Find Alice's cups",
            draw.text("Alice is the first in the alphabet, so her number is 0. `start = 0 * 2 = 0` and `stop = 0 + 2 = 2`."),
            draw.grid("The two rows", [draw.cells(front, "grey", blue=range(2)), draw.cells(back, "grey", green=range(2))]),
            draw.legend(blue="Front row, 0 to 1", green="Back row, 0 to 1"),
            code=draw.block("for idx, student in enumerate(students[: len(front)]):"),
        ),
        draw.section(
            "2. Turn the letters into plants",
            draw.text("A dictionary translates each letter. Front row first, then back row."),
            draw.table(["Cup", "Letter", "Plant"], [[f"{'front' if i < 2 else 'back'} {i % 2}", c, name] for i, (c, name) in enumerate(zip(front[:2] + back[:2], names))]),
            draw.code(f"garden.plants('Alice') = {answer[-1]}"),
            draw.text("The other children have no cups in this small garden, because the rows end after Alice's. For them, `plants` returns an empty list."),
            code="PLANTS = {'C': 'Clover', 'G': 'Grass', 'R': 'Radishes', 'V': 'Violets'}",
        ),
        draw.cost("O(n)", "`n` is the number of cups. All of them are read once when the garden is made. After that, `plants` is one lookup in a dictionary.", "O(n)", "The dictionary `cups` holds every plant of every child."),
        draw.remember(
            "**Position = number of the child × 2.** Working out positions saves searching.",
            "**Do the work once** in `__init__`, and every question afterwards is quick.",
            "**`splitlines()`** cuts a text into its lines.",
        ),
    ]
