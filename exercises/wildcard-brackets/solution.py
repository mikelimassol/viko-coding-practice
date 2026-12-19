# Time O(n), space O(1).
def wildcard_brackets(printout):
    # How many brackets can be open by now: anything from lowest to highest.
    lowest = highest = 0
    # How many are open without the smudges, and how many closed without a partner.
    unclosed = unopened = 0
    for character in printout:
        if character == "(":
            lowest += 1
            highest += 1
            unclosed += 1
        elif character == ")":
            lowest -= 1
            highest -= 1
            if unclosed > 0:
                unclosed -= 1
            else:
                unopened += 1
        else:
            lowest -= 1
            highest += 1
        if highest < 0:
            return None
        lowest = max(lowest, 0)
    # Every bracket without a partner needs a smudge of its own.
    return unclosed + unopened if lowest == 0 else None
