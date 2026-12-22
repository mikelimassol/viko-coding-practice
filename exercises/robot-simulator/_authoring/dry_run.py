def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    start = script[0]["run"]
    x, y = [int(part) for part in start.split("NORTH, ")[1].rstrip(")").split(", ")]
    commands = next((line["run"].split("'")[1] for line in script if ".move(" in line["run"]), "")
    names = ["north", "east", "south", "west"]
    arrows = ["↑", "→", "↓", "←"]
    robot = Robot(NORTH, x, y)
    rows, way = [["start", f"({x}, {y})", names[robot.direction]]], [(x, y)]
    for command in commands:
        robot.move(command)
        rows.append([{"A": "A: one step forward", "L": "L: turn left", "R": "R: turn right"}[command], str(robot.coordinates), names[robot.direction]])
        way.append(robot.coordinates)
    left, right = min(a for a, _ in way) - 1, max(a for a, _ in way) + 1
    low, high = min(b for _, b in way) - 1, max(b for _, b in way) + 1

    def cell(a, b):
        if (a, b) == way[-1]:
            return draw.cell(arrows[robot.direction], "green")
        return draw.cell("·", "blue" if (a, b) in way else "grey")

    grid = [[draw.cell("y \\ x"), *[draw.cell(a) for a in range(left, right + 1)]]] + [[draw.cell(b), *[cell(a, b) for a in range(left, right + 1)]] for b in range(high, low - 1, -1)]
    return answer, [
        draw.idea(
            "The robot has a place and a direction. If the four directions have the numbers 0 to 3, **clockwise** from north, then turning right is + 1 and turning left is - 1. After west comes north again, so the numbers go round in a circle.",
            "Each command belongs to one method. A **dictionary** from the letter to the method saves a chain of `if` and `elif`.",
        ),
        draw.section(
            "1. Command by command" if commands else "1. The start",
            draw.table(["Command", "Place (x, y)", "Direction"], rows),
            draw.grid("The way" if len(set(way)) > 1 else "The place", grid),
            draw.legend(green="Where it is now, and where it looks", **({"blue": "Where it has been"} if len(set(way)) > 1 else {})),
            *([draw.text("North is up, so y gets larger there. A turn doesn't change the place.")] if commands else [draw.text("No command is given, so the robot stays as it is.")]),
            code=draw.block("def move(self, commands):") if commands else draw.block("class Robot:", "self.y_pos = y_pos"),
        ),
        draw.section(
            "2. How turning works",
            draw.table(["Direction", "Number", "Left of it", "Right of it"], [[names[i], i, names[i - 1], names[(i + 1) % 4]] for i in range(4)]),
            draw.text("From north, left is index -1. In Python, that is the last one in the list, west, which is just right. To the right, `% 4` brings 4 back to 0."),
            code=draw.block("def left(self):", "self.direction = self.compass[(self.direction + 1) % 4]"),
        ),
        draw.section("3. The answer", draw.code(f"coordinates = {robot.coordinates}\ndirection = {names[robot.direction].upper()}")),
        draw.cost("O(n)", "`n` is the number of commands. Each takes one small step.", "O(1)", "Only the place and the direction are stored."),
        draw.remember(
            "**Directions as numbers in a circle → turning is + 1 or - 1.**",
            "**A dictionary of functions** in place of many `if` lines.",
            "**Say which way y grows.** On a map up, in a grid of lists often down.",
        ),
    ]
