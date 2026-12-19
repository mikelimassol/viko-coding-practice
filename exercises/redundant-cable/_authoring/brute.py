"""Slow but obviously correct. It must time out on the large cases."""


def redundant_cable(computers, cables):
    redundant = []
    for position, (a, b) in enumerate(cables):
        # Every computer that a can reach over the older cables.
        reached = {a}
        waiting = [a]
        while waiting:
            computer = waiting.pop()
            for c, d in cables[:position]:
                for here, there in ((c, d), (d, c)):
                    if here == computer and there not in reached:
                        reached.add(there)
                        waiting.append(there)
        if b in reached:
            redundant.append(position)
    return redundant
