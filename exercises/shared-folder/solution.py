# Time O(characters), space O(characters in one path).
def shared_folder(paths):
    shared = folders_of(paths[0])
    for path in paths[1:]:
        depth = 0
        for ours, other in zip(shared, folders_of(path), strict=False):
            if ours != other:
                break
            depth += 1
        shared = shared[:depth]
    return "/".join(shared) or "/"


def folders_of(path):
    # Without the file. The first name is empty, because of the / at the start.
    return path.split("/")[:-1]
