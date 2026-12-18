"""The runner service: the only process that can reach Docker (PLAN.md §5).

It runs from the app's image as its own container. The app can ask it whether the
runner works and to run one payload, and can't choose anything about the container.
"""
