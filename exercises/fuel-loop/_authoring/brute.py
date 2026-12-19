"""Slow but obviously correct. It must time out on the large cases."""


def fuel_loop(fuel, needed):
    stations = len(fuel)
    for start in range(stations):
        tank = 0
        for driven in range(stations):
            station = (start + driven) % stations
            tank += fuel[station] - needed[station]
            if tank < 0:
                break
        else:
            return start
    return None
