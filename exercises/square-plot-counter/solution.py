from collections import defaultdict


# Space O(posts added).
class SquarePlotCounter:
    def __init__(self):
        # The y of every post, for each x.
        self._posts = defaultdict(set)

    # Time O(1).
    def add_post(self, x, y):
        self._posts[x].add(y)

    # Time O(1).
    def remove_post(self, x, y):
        self._posts[x].discard(y)

    # Time O(posts with this x).
    def count_plots(self, x, y):
        plots = 0
        for other_y in self._posts.get(x, ()):
            # This side gives the size, and the plot is to the left or to the right.
            side = abs(other_y - y)
            if side > 0:
                for other_x in (x - side, x + side):
                    corners = self._posts.get(other_x, ())
                    plots += y in corners and other_y in corners
        return plots
