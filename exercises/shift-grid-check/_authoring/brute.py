"""Slow but obviously correct. It must time out on the large cases."""


def shift_grid_check(grid, height, width):
    squares = [
        (ward, hour) for ward in range(len(grid)) for hour in range(len(grid[0]))
    ]
    clashes = []
    for ward, hour in squares:
        name = grid[ward][hour]
        for other_ward, other_hour in squares:
            same_square = (ward, hour) == (other_ward, other_hour)
            if same_square or not name or grid[other_ward][other_hour] != name:
                continue
            same_zone = (
                ward // height == other_ward // height
                and hour // width == other_hour // width
            )
            if ward == other_ward or hour == other_hour or same_zone:
                clashes.append(name)
    return sorted(set(clashes))
