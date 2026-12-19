"""Slow but obviously correct. It must time out on the large cases."""


def largest_billboard(heights):
    boards = []
    for first in range(len(heights)):
        lowest = heights[first]
        for last in range(first, len(heights)):
            lowest = min(lowest, heights[last])
            width = last - first + 1
            if lowest > 0:
                boards.append((-width * lowest, -width, first, last, lowest))
                boards = [min(boards)]
    return list(boards[0][2:]) if boards else None
