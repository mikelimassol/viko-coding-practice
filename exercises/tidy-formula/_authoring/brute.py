"""Slow but obviously correct. It must time out on the large cases."""


def tidy_formula(formula):
    return "".join(
        character
        for place, character in enumerate(formula)
        if character not in "()"
        or formula[:place].count('"') % 2 == 1
        or has_partner(formula, place)
    )


def has_partner(formula, place):
    # Walk forward from a ( and back from a ), until as many closed as opened.
    step = 1 if formula[place] == "(" else -1
    depth = 0
    in_text = False
    while 0 <= place < len(formula):
        if formula[place] == '"':
            in_text = not in_text
        elif not in_text and formula[place] in "()":
            depth += step if formula[place] == "(" else -step
            if depth == 0:
                return True
        place += step
    return False
