"""Slow but obviously correct. It must time out on the large cases."""


def landing_pad_site(roof):
    best = None
    largest = 0
    for row in range(len(roof)):
        for column in range(len(roof[0])):
            side = largest_from(roof, row, column)
            if side > largest:
                largest = side
                best = [row, column, side]
    return best


def largest_from(roof, row, column):
    # Try one more row and column until something is in the way.
    side = 0
    while row + side < len(roof) and column + side < len(roof[0]):
        for step in range(side + 1):
            if roof[row + side][column + step] == "#":
                return side
            if roof[row + step][column + side] == "#":
                return side
        side += 1
    return side
