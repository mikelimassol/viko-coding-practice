"""Slow but obviously correct. It must time out on the large cases."""


def zero_sum_adjustments(amounts):
    groups = set()
    for i in range(len(amounts)):
        for j in range(i + 1, len(amounts)):
            for k in range(j + 1, len(amounts)):
                if amounts[i] + amounts[j] + amounts[k] == 0:
                    groups.add(tuple(sorted((amounts[i], amounts[j], amounts[k]))))
    return sorted(groups)
