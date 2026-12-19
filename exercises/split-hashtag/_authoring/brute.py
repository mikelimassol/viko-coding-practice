"""Slow but obviously correct. It must time out on the large cases."""


def split_hashtag(tag, words):
    if not tag:
        return []
    best = None
    for word in words:
        if tag.startswith(word):
            rest = split_hashtag(tag[len(word) :], words)
            if rest is not None:
                split = [word, *rest]
                if best is None or (len(split), split) < (len(best), best):
                    best = split
    return best
