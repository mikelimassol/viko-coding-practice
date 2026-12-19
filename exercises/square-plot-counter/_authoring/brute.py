"""Slow but obviously correct. It must time out on the large cases."""


class SquarePlotCounter:
    def __init__(self):
        self._posts = []

    def add_post(self, x, y):
        if (x, y) not in self._posts:
            self._posts.append((x, y))

    def remove_post(self, x, y):
        if (x, y) in self._posts:
            self._posts.remove((x, y))

    def count_plots(self, x, y):
        # Look for the opposite corner of each plot.
        plots = 0
        for other_x, other_y in self._posts:
            if abs(other_x - x) == abs(other_y - y) > 0:
                if (x, other_y) in self._posts and (other_x, y) in self._posts:
                    plots += 1
        return plots
