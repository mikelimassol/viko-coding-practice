"""Slow but obviously correct. It must time out on the large cases."""


def budget_flights(flights, start, goal, max_stops):
    trips = []

    def travel(city, price, count):
        if city == goal:
            trips.append([price, count])
        if count <= max_stops:
            for a, b, cost in flights:
                if a == city:
                    travel(b, price + cost, count + 1)

    travel(start, 0, 0)
    return min(trips, default=None)
