# Time O(n^2), space O(n) for the sorted copy.
def zero_sum_adjustments(amounts):
    amounts = sorted(amounts)
    groups = []
    for index, first in enumerate(amounts):
        if first > 0:
            break
        if index > 0 and first == amounts[index - 1]:
            continue
        low, high = index + 1, len(amounts) - 1
        while low < high:
            total = first + amounts[low] + amounts[high]
            if total > 0:
                high -= 1
            elif total < 0:
                low += 1
            else:
                groups.append([first, amounts[low], amounts[high]])
                low += 1
                # Skip equal amounts, which would give the same group again.
                while low < high and amounts[low] == amounts[low - 1]:
                    low += 1
    return groups
