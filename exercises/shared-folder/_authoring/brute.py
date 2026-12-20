"""Slow but obviously correct. It must time out on the large cases."""


def shared_folder(paths):
    shared = all_folders(paths[0])
    for path in paths[1:]:
        shared &= all_folders(path)
    return max(shared, key=len) or "/"


def all_folders(path):
    # The path of every folder that the file is in, from the top down.
    names = path.split("/")
    return {"/".join(names[:end]) for end in range(1, len(names))}
