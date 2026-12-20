# Time O(characters), space O(characters).
def tidy_formula(formula):
    kept = list(formula)
    # Where the brackets are that are still open, with the nearest one last.
    still_open = []
    in_text = False
    for place, character in enumerate(formula):
        if character == '"':
            in_text = not in_text
        elif in_text:
            continue
        elif character == "(":
            still_open.append(place)
        elif character == ")":
            if still_open:
                still_open.pop()
            else:
                kept[place] = ""
    for place in still_open:
        kept[place] = ""
    return "".join(kept)
