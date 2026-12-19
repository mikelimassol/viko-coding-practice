# Time O(n * longest^2), space O(n), where longest is the length of the longest word.
def split_hashtag(tag, words):
    known = set(words)
    longest = max(len(word) for word in words)
    # best[i] is for the rest of the tag from i on: the number of words, and the first
    # one of them.
    best = [None] * len(tag) + [(0, "")]
    for start in reversed(range(len(tag))):
        for end in range(start + 1, min(start + longest, len(tag)) + 1):
            word = tag[start:end]
            if word in known and best[end] is not None:
                option = (best[end][0] + 1, word)
                if best[start] is None or option < best[start]:
                    best[start] = option

    if best[0] is None:
        return None
    split = []
    start = 0
    while start < len(tag):
        word = best[start][1]
        split.append(word)
        start += len(word)
    return split
