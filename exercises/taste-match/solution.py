# Time O(first + second), space O(1).
def taste_match(first, second):
    total = None
    i = j = 0
    while i < len(first) and j < len(second):
        film, stars = first[i]
        other_film, other_stars = second[j]
        if film == other_film:
            total = (total or 0) + stars * other_stars
        # The smaller film can't come up again in the other list.
        if film <= other_film:
            i += 1
        if other_film <= film:
            j += 1
    return total
