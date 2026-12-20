"""Inputs only: the expected values come from solution.py."""

import random


def random_menu(rng, drinks, ingredients, most):
    menu = []
    for number in range(drinks):
        portions = rng.choices(ingredients, k=rng.randint(1, most))
        menu.append([f"d{number}", portions])
    return menu


def generate(seed):
    rng = random.Random(seed)
    samples = [
        [
            ["Flat White", ["espresso", "milk", "espresso"]],
            ["Latte", ["milk", "espresso", "milk"]],
            ["Doppio Latte", ["espresso", "espresso", "milk"]],
        ],
        [
            ["Sunrise", ["orange", "lime"]],
            ["Cola", ["cola"]],
            ["Dawn", ["lime", "orange"]],
            ["Cuba", ["cola"]],
            ["Water", ["water"]],
        ],
    ]
    small = [
        [],
        [["Tea", ["tea"]]],
        [["Tea", ["tea"]], ["Chai", ["tea"]], ["Cha", ["tea"]]],
        [["A", ["x"]], ["B", ["x", "x"]]],
        [["A", ["x", "y"]], ["B", ["x"]], ["C", ["y"]]],
        # Written one after the other, these are the same letters.
        [["A", ["ab", "c"]], ["B", ["a", "bc"]], ["C", ["abc"]]],
        [["A", ["lime", "gin"]], ["B", ["Lime", "gin"]]],
        # The second group is complete before the first one.
        [["B", ["x"]], ["A", ["y"]], ["D", ["y"]], ["C", ["x"]]],
        [["Z", ["y", "x", "z"]], ["Y", ["z", "y", "x"]], ["X", ["x", "z", "y"]]],
    ]
    small += [random_menu(rng, rng.randint(5, 12), "xyz", 3) for _ in range(10)]
    stock = [f"i{number}" for number in range(30)]
    large = [
        random_menu(rng, 6_000, stock, 8),
        # Mostly the same ingredients, so the number of portions decides.
        random_menu(rng, 6_000, stock[:8], 8),
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"menu": menu} for menu in group] for name, group in groups.items()}
