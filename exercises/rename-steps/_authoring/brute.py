"""Slow but obviously correct. It must time out on the large cases."""


def rename_steps(start, target, allowed):
    names = [start]
    unused = [name for name in allowed if name != start]
    steps = 0
    while names:
        if target in names:
            return steps
        reached = [
            name for name in unused if any(one_step(other, name) for other in names)
        ]
        unused = [name for name in unused if name not in reached]
        names = reached
        steps += 1
    return None


def one_step(name, other):
    different = [i for i in range(len(name)) if name[i] != other[i]]
    if len(different) == 2:
        i, j = different
        return j == i + 1 and name[i] == other[j] and name[j] == other[i]
    return len(different) <= 1
