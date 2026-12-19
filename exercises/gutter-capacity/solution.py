# Time O(n), space O(1).
def gutter_capacity(heights):
    total = deepest = 0
    section = None
    left, right = 0, len(heights) - 1
    left_wall = right_wall = 0
    while left <= right:
        # The lower wall decides the water level, whatever is further in.
        if left_wall <= right_wall:
            position = left
            left_wall = max(left_wall, heights[left])
            depth = left_wall - heights[left]
            left += 1
        else:
            position = right
            right_wall = max(right_wall, heights[right])
            depth = right_wall - heights[right]
            right -= 1
        total += depth
        # Positions are not visited in order, so a tie needs the lower one.
        if depth > deepest or (depth == deepest > 0 and position < section):
            deepest, section = depth, position
    return [total, section]
