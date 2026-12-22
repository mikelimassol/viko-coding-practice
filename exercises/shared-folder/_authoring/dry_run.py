def dry_run(paths):
    answer, steps = trace(lambda: shared_folder(paths), "shared = shared[:depth]", "return \"/\".join(shared) or \"/\"")
    name = lambda folder: folder or "(start)"
    figures = [draw.row(f"Start with the folders of {paths[0]}", draw.cells(map(name, folders_of(paths[0])), "blue"))]
    for now in steps:
        if now.line != "shared = shared[:depth]":
            continue
        folders = folders_of(now.path)
        wrong = [now.depth] if now.depth < min(len(now.shared), len(folders)) else []
        figures.append(draw.row("shared", draw.cells(map(name, now.shared), "grey", green=range(now.depth), red=wrong)))
        figures.append(draw.row(now.path, draw.cells(map(name, folders), "grey", green=range(now.depth), red=wrong), result=f"depth = {now.depth}: keep the first {now.depth}"))
    return answer, [
        draw.idea(
            "We want the deepest folder that holds all the files. Take the folders of the first path as a first answer. Every other path can only make it **shorter**: keep the part at the start that both have in common.",
            "Compare whole folder names, not letters. `ann` and `anna` start with the same letters, but they are different folders.",
        ),
        draw.section(
            "1. Cut a path into folders",
            draw.text("`split(\"/\")` cuts at every slash, and `[:-1]` leaves out the last piece, the file. The first piece is empty, because a path starts with a slash. The pictures show it as *(start)*."),
            draw.code(f"folders_of({paths[0]!r}) = {folders_of(paths[0])}"),
            code=draw.block("def folders_of(path):"),
        ),
        draw.section(
            "2. Shorten it with every other path",
            *figures,
            draw.legend(green="The same", red="Different: stop here", grey="Not compared"),
            code=draw.block("for path in paths[1:]:"),
        ),
        draw.section(
            "3. Join them again",
            draw.text("`or \"/\"` helps if only the empty first piece is left. Then the joined text is empty, and the answer is the root folder."),
            draw.code(f"return {answer!r}"),
            code="return \"/\".join(shared) or \"/\"",
        ),
        draw.cost("O(n)", "`n` is the number of characters in all the paths. Each path is cut up and compared once.", "O(m)", "`m` is the length of one path. Only the shared folders and the current path are kept."),
        draw.remember(
            "**A common start can only get shorter,** so go through the paths one by one.",
            "**Compare folders, not letters.**",
            "**`zip` stops at the shorter one,** so a short path is no problem.",
        ),
    ]
