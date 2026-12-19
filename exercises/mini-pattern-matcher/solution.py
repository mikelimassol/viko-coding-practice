# Time O(pattern * name) for each name, space O(name).
def mini_pattern_matcher(pattern, names):
    parts = []
    for character in pattern:
        if character in "+?":
            parts[-1] = (parts[-1][0], character)
        else:
            parts.append((character, ""))
    return [name for name in names if matches(parts, name)]


def matches(parts, name):
    # reached[n] is whether the parts so far can match the first n letters of the name.
    reached = [True] + [False] * len(name)
    for letter, sign in parts:
        # Without its letter, a part only matches if it may be missing.
        following = [sign == "?" and reached[0]]
        for end in range(1, len(name) + 1):
            possible = sign == "?" and reached[end]
            if letter in ("_", name[end - 1]):
                possible = possible or reached[end - 1]
                # With a plus, the same part may have matched the letter before too.
                possible = possible or (sign == "+" and following[end - 1])
            following.append(possible)
        reached = following
    return reached[-1]
