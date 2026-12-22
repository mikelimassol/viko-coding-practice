import re


def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    call = next(line["run"] for line in script if line["run"].startswith("result = zipper"))
    initial = ast.literal_eval(script[0]["run"].removeprefix("initial = "))
    focus = Zipper.from_tree(initial)
    top = focus.tree

    def picture(label, zipper):
        def node(data):
            return data and SimpleNamespace(data=data, left=node(data["left"]), right=node(data["right"]))

        above = [id(tree) for tree in zipper.ancestors]
        return draw_tree(label, node(top), lambda item: draw.cell(item.data["value"], "green" if item.data is zipper.tree else "amber" if id(item.data) in above else "grey"))

    figures = [picture("from_tree: the focus is at the top", focus)]
    rest = call.removeprefix("result = zipper")
    calls = re.findall(r"\.(\w+)\((.*?)\)(?=\.|$)", rest)
    for name, argument in calls:
        arguments = [ast.literal_eval(argument)] if argument else []
        after = getattr(focus, name)(*arguments)
        text = f"{name}({argument if len(argument) < 12 else '…'})"
        if name in ("left", "right"):
            figures.append(picture(f"{text}: go down, and remember where we came from", after))
            focus = after
        elif name == "up":
            figures.append(picture(f"{text}: the last one we came from is the focus again", after))
            focus = after
        elif name.startswith("set"):
            what = {"set_value": "change the value at the focus", "set_left": "put another tree on the left of the focus", "set_right": "put another tree on the right of the focus"}[name]
            figures.append(picture(f"{text}: {what}" + (". None takes it away" if argument == "None" else ""), after))
            focus = after
        elif name == "value":
            figures.append(draw.code(f"value() returns {after}"))
        else:
            figures.append(draw.text("`to_tree()` returns the whole tree: the first one in the list of ancestors is the top."))
    used = [name for name, _ in calls]
    code = draw.block("def left(self):")
    if "up" in used:
        code += "\n...\n" + draw.block("def up(self):")
    changing = next((name for name in used if name.startswith("set")), None)
    parts = [draw.section("1. Move the focus", *figures, draw.legend(green="The focus", amber="Where we came from", grey="Other nodes"), code=code)]
    if changing:
        parts.append(draw.section("2. Change something and get the tree", draw.text("Changing works on the dictionary of the node itself. The nodes above still point to the same dictionary, so the whole tree has the change."), code=draw.block(f"def {changing}(self, {'value' if changing == 'set_value' else 'tree'}):") + "\n...\n" + draw.block("def to_tree(self):")))
    parts.append(draw.section(f"{len(parts) + 1}. The answer", draw.code(f"result = {answer[0]}")))
    return answer, [
        draw.idea(
            "A **zipper** is a finger on one node of a tree, the *focus*. You can move the finger to the left, to the right and up, and change what is under it.",
            "The nodes don't know their parent. So how can we go up? The zipper remembers the way it came: a list of all the **ancestors**, the nodes above. Going down adds one, going up takes the last one off.",
        ),
        *parts,
        draw.cost("O(depth)", "Each step down copies the list of ancestors, which has one entry for each level. Changing a value takes one step.", "O(depth)", "The list of ancestors."),
        draw.remember(
            "**To get back up, remember the way down.**",
            "**`ancestors[-1]` is the parent, `ancestors[0]` is the top.**",
            "**Returning `self`** lets you write several calls in one line, one after another.",
        ),
    ]
