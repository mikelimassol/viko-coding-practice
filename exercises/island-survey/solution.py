# Time O(rows * columns), space O(rows * columns).
def island_survey(grid):
    land = {
        (row, column)
        for row, line in enumerate(grid)
        for column, square in enumerate(line)
        if square == "#"
    }
    count = largest = 0
    while land:
        # A list instead of recursion: a winding island would exceed Python's limit.
        to_visit = [land.pop()]
        area = 0
        while to_visit:
            row, column = to_visit.pop()
            area += 1
            for neighbour in (
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1),
            ):
                if neighbour in land:
                    land.remove(neighbour)
                    to_visit.append(neighbour)
        count += 1
        largest = max(largest, area)
    return [count, largest]
