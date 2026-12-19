# Time O(squares) plus sorting the names, space O(squares).
def shift_grid_check(grid, height, width):
    seen = set()
    clashes = set()
    for ward, names in enumerate(grid):
        for hour, name in enumerate(names):
            if not name:
                continue
            zone = (ward // height, hour // width)
            for place in (("ward", ward), ("hour", hour), ("zone", zone)):
                if (name, place) in seen:
                    clashes.add(name)
                seen.add((name, place))
    return sorted(clashes)
