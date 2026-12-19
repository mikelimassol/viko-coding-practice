"""Slow but obviously correct. It must time out on the large cases."""


def mirror_floor_plan(entrance, kept):
    if entrance is None:
        return None
    left = mirror_floor_plan(entrance.left, kept)
    right = mirror_floor_plan(entrance.right, kept)
    if sum(1 for number in kept if number == entrance.val) == 1:
        return TreeNode(entrance.val, left, right)
    return TreeNode(entrance.val, right, left)
