# Time O(n), space O(1).
def fuel_loop(fuel, needed):
    if sum(fuel) < sum(needed):
        return None
    start = 0
    tank = 0
    for station in range(len(fuel)):
        tank += fuel[station] - needed[station]
        if tank < 0:
            # No station from start to here works: each was reached with a tank that
            # was empty or better, and it still wasn't enough.
            start = station + 1
            tank = 0
    return start
