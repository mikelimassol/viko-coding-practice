# Time O(rows * columns), space O(rows * columns).
def spreading_outage(grid):
    working = set()
    failed = []
    for row, line in enumerate(grid):
        for column, square in enumerate(line):
            if square == "o":
                working.add((row, column))
            elif square == "x":
                failed.append((row, column))

    minutes = 0
    while True:
        # Only stations that failed in the last minute can reach new ones.
        failing = []
        for row, column in failed:
            for station in (
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1),
            ):
                if station in working:
                    working.remove(station)
                    failing.append(station)
        if not failing:
            return [minutes, len(working)]
        minutes += 1
        failed = failing
