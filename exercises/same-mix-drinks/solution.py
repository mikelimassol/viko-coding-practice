from collections import defaultdict


# Time O(drinks * p log p) for p portions in a drink, space O(portions in all drinks).
def same_mix_drinks(menu):
    groups = defaultdict(list)
    for name, portions in menu:
        # Sorted, the same mix always looks the same.
        groups[tuple(sorted(portions))].append(name)
    # A dictionary keeps the order in which its keys were added.
    return [names for names in groups.values() if len(names) > 1]
