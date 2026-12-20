"""Slow but obviously correct. It must time out on the large cases."""


def same_mix_drinks(menu):
    groups = []
    placed = set()
    for start, (name, portions) in enumerate(menu):
        if name in placed:
            continue
        group = [name]
        for other, other_portions in menu[start + 1 :]:
            if same(portions, other_portions):
                group.append(other)
        placed.update(group)
        if len(group) > 1:
            groups.append(group)
    return groups


def same(portions, others):
    left = list(others)
    for portion in portions:
        if portion not in left:
            return False
        left.remove(portion)
    return not left
