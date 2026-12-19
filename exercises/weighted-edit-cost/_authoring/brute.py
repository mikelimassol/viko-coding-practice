"""Slow but obviously correct. It must time out on the large cases."""


def weighted_edit_cost(old, new, insert, delete, replace):
    prices = (insert, delete, replace)
    if not old:
        return insert * len(new)
    if not new:
        return delete * len(old)
    change = 0 if old[0] == new[0] else replace
    return min(
        change + weighted_edit_cost(old[1:], new[1:], *prices),
        delete + weighted_edit_cost(old[1:], new, *prices),
        insert + weighted_edit_cost(old, new[1:], *prices),
    )
