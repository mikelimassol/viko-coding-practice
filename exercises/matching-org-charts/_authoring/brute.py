"""Slow but obviously correct. It must time out on the large cases."""


def matching_org_charts(old, new):
    before, after = positions(old, "boss"), positions(new, "boss")
    changed = [position for position in before if position not in after]
    places = [place for place, _ in before]
    for place, person in after:
        if (place, person) not in before and place not in places:
            changed.append((place, person))
    return len(changed)


def positions(node, place):
    if node is None:
        return []
    return [
        (place, node.val),
        *positions(node.left, place + " left"),
        *positions(node.right, place + " right"),
    ]
