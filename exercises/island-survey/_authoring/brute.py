"""Slow but obviously correct. It must time out on the large cases."""


def island_survey(grid):
    # Every land square starts with its own label, then neighbours share the lowest.
    labels = {}
    for row, line in enumerate(grid):
        for column, square in enumerate(line):
            if square == "#":
                labels[row, column] = len(labels)
    changed = True
    while changed:
        changed = False
        for row, column in labels:
            for other in ((row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)):
                if other in labels and labels[other] < labels[row, column]:
                    labels[row, column] = labels[other]
                    changed = True
    areas = [list(labels.values()).count(label) for label in set(labels.values())]
    return [len(areas), max(areas, default=0)]
