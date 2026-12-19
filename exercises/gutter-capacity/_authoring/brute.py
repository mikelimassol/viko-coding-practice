"""Slow but obviously correct. It must time out on the large cases."""


def gutter_capacity(heights):
    depths = []
    for position, height in enumerate(heights):
        level = min(max(heights[: position + 1]), max(heights[position:]))
        depths.append(level - height)
    if not any(depths):
        return [0, None]
    return [sum(depths), depths.index(max(depths))]
