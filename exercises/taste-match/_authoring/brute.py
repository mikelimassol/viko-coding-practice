"""Slow but obviously correct. It must time out on the large cases."""


def taste_match(first, second):
    products = []
    for film, stars in first:
        for other_film, other_stars in second:
            if film == other_film:
                products.append(stars * other_stars)
    return sum(products) if products else None
