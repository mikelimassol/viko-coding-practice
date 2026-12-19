# Time O(moments * log(readings)), space O(1) besides the result.
def merged_median(first, second, moments):
    return [median(first, a, second, b) for a, b in moments]


def median(first, a, second, b):
    # This many readings come before the median. Find out how many are from first.
    before = (a + b) // 2
    low = max(0, before - b)
    high = min(a, before)
    while low < high:
        middle = (low + high) // 2
        if first[middle] < second[before - middle - 1]:
            # This reading of first has to come before the median too.
            low = middle + 1
        else:
            high = middle
    # The median is the lower one of the next two readings.
    following = []
    if low < a:
        following.append(first[low])
    if before - low < b:
        following.append(second[before - low])
    return min(following)
