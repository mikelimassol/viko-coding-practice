# Time O(n log(sum of the weights)), space O(1).
def minimum_truck_capacity(weights, trips, slots):
    if len(weights) > trips * slots:
        return None
    # The smallest capacity that can carry every parcel, and one that is always enough.
    low, high = max(weights), sum(weights)
    while low < high:
        middle = (low + high) // 2
        if trips_needed(weights, middle, slots) <= trips:
            high = middle
        else:
            low = middle + 1
    return low


def trips_needed(weights, capacity, slots):
    # Filling each trip as far as possible never needs more trips.
    trips = 1
    load = parcels = 0
    for weight in weights:
        if load + weight > capacity or parcels == slots:
            trips += 1
            load = parcels = 0
        load += weight
        parcels += 1
    return trips
