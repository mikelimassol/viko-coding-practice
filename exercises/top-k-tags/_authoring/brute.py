"""Slow but obviously correct. It must time out on the large cases."""


def top_k_tags(posts, k):
    ranked = []
    for tag in sorted({tag for post in posts for tag in post}):
        used_on = sum(1 for post in posts if tag in post)
        ranked.append((-used_on, tag))
    return [tag for _, tag in sorted(ranked)][:k]
