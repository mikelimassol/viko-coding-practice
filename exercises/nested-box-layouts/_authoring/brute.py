"""Slow but obviously correct. It must time out on the large cases."""

from itertools import product


def is_layout(walls, depth):
    level = 0
    for wall in walls:
        level += 1 if wall == "[" else -1
        if not 0 <= level <= depth:
            return False
    return level == 0


def nested_box_layouts(boxes, depth):
    drawings = product("[]", repeat=2 * boxes)
    return sorted("".join(walls) for walls in drawings if is_layout(walls, depth))
