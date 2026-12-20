"""Slow but obviously correct. It must time out on the large cases."""


def lantern_columns(top):
    columns = []
    # No lantern is further from the middle than there are levels.
    levels = depth(top)
    for column in range(-levels, levels + 1):
        found = []
        collect(top, 0, column, found)
        if found:
            # Sorting keeps lanterns of the same level in the order of the tree.
            found.sort(key=lambda pair: pair[0])
            columns.append([number for _, number in found])
    return columns


def depth(lantern):
    if lantern is None:
        return 0
    return 1 + max(depth(lantern.left), depth(lantern.right))


def collect(lantern, level, steps, found):
    # steps is how far to the right the column still is.
    if lantern is None:
        return
    if steps == 0:
        found.append((level, lantern.val))
    collect(lantern.left, level + 1, steps + 1, found)
    collect(lantern.right, level + 1, steps - 1, found)
