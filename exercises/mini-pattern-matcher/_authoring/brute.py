"""Slow but obviously correct. It must time out on the large cases."""


def mini_pattern_matcher(pattern, names):
    return [name for name in names if matches(pattern, name)]


def matches(pattern, name):
    if not pattern:
        return not name
    sign = pattern[1] if pattern[1:2] in ("+", "?") else ""
    rest = pattern[1 + len(sign) :]
    if sign == "?" and matches(rest, name):
        return True
    if not name or pattern[0] not in ("_", name[0]):
        return False
    if sign == "+" and matches(pattern, name[1:]):
        return True
    return matches(rest, name[1:])
