# Time O(halls + kept), space O(depth + kept).
def mirror_floor_plan(entrance, kept):
    kept = set(kept)

    def mirror(hall):
        if hall is None:
            return
        if hall.val not in kept:
            hall.left, hall.right = hall.right, hall.left
        mirror(hall.left)
        mirror(hall.right)

    mirror(entrance)
    return entrance
