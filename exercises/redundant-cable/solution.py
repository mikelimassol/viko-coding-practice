# Time close to O(computers + cables), space O(computers).
def redundant_cable(computers, cables):
    # Each computer points to another one in its group, or to itself at the top.
    above = list(range(computers))
    sizes = [1] * computers

    def top(computer):
        while above[computer] != computer:
            # Shortens the way for the next time.
            above[computer] = above[above[computer]]
            computer = above[computer]
        return computer

    redundant = []
    for position, (a, b) in enumerate(cables):
        small, large = top(a), top(b)
        if small == large:
            redundant.append(position)
            continue
        if sizes[small] > sizes[large]:
            small, large = large, small
        above[small] = large
        sizes[large] += sizes[small]
    return redundant
