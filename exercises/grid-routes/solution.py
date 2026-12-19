# Time O(rows * columns), space O(columns).
def grid_routes(city):
    # In how many ways each square of the row below can be reached. From below the
    # first square, there is one way to enter the map.
    routes = [1] + [0] * (len(city[0]) - 1)
    for line in reversed(city):
        for column, square in enumerate(line):
            if square == "#":
                routes[column] = 0
            elif column > 0:
                # From the square below, and from the one on the left.
                routes[column] += routes[column - 1]
    return routes[-1]
