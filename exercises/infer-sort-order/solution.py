import heapq
from itertools import pairwise


# Time O(total length of the words), space O(letters^2).
def infer_sort_order(words):
    later = {letter: set() for word in words for letter in word}
    for word, following in pairwise(words):
        for letter, other in zip(word, following, strict=False):
            if letter != other:
                # Only the first difference says something about the order.
                later[letter].add(other)
                break
        else:
            if len(word) > len(following):
                return None

    earlier = dict.fromkeys(later, 0)
    for letters in later.values():
        for letter in letters:
            earlier[letter] += 1
    # The letters that can come next.
    ready = [letter for letter, count in earlier.items() if count == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        letter = heapq.heappop(ready)
        order.append(letter)
        for other in later[letter]:
            earlier[other] -= 1
            if earlier[other] == 0:
                heapq.heappush(ready, other)
    # The letters that go round in a circle are never ready.
    return "".join(order) if len(order) == len(later) else None
