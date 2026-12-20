from collections import defaultdict


# Time O(names * length²), and space as well, for the names with a gap.
def rename_steps(start, target, allowed):
    if start == target:
        return 0
    unused = set(allowed) - {start}
    # Names that are the same but for one letter have the same name with a gap.
    by_gap = defaultdict(list)
    for name in unused:
        for gap in gaps(name):
            by_gap[gap].append(name)
    names = [start]
    steps = 0
    # Each round has all the names that can't be reached in fewer steps.
    while names:
        steps += 1
        reached = []
        for name in names:
            found = swaps(name)
            for gap in gaps(name):
                # Nobody needs these again: after this, they have all been used.
                found += by_gap.pop(gap, ())
            for other in found:
                if other in unused:
                    if other == target:
                        return steps
                    unused.remove(other)
                    reached.append(other)
        names = reached
    return None


def gaps(name):
    return [name[:i] + "_" + name[i + 1 :] for i in range(len(name))]


def swaps(name):
    return [
        name[:i] + name[i + 1] + name[i] + name[i + 2 :] for i in range(len(name) - 1)
    ]
