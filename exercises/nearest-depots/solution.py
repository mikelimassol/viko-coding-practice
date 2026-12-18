import heapq


# Time O(n log k), space O(k).
def nearest_depots(depots, van, k):
    def distance(number):
        # Squared distances sort the same way, and stay exact.
        x, y = depots[number]
        return (x - van[0]) ** 2 + (y - van[1]) ** 2

    # nsmallest is stable, so equal distances keep the lower number first.
    return heapq.nsmallest(k, range(len(depots)), key=distance)
