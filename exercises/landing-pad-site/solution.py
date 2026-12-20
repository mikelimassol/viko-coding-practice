# Time O(rows * columns), space O(columns).
def landing_pad_site(roof):
    best = None
    largest = 0
    # For each column, the side of the largest free area whose bottom right corner is
    # there, in the row above. The extra 0 is for the edge on the left.
    above = [0] * (len(roof[0]) + 1)
    for bottom, line in enumerate(roof):
        sides = [0]
        for right, spot in enumerate(line):
            side = 0
            if spot == ".":
                # The areas that end above, to the left and at the corner between them
                # all have to be free.
                side = 1 + min(above[right], above[right + 1], sides[right])
            sides.append(side)
            # Areas of the same size are found in the order of their corners.
            if side > largest:
                largest = side
                best = [bottom - side + 1, right - side + 1, side]
        above = sides
    return best
