import heapq
from collections import Counter


# Time O(t + d log k) for t tags in total and d different ones, space O(d).
def top_k_tags(posts, k):
    counts = Counter(tag for post in posts for tag in set(post))
    return heapq.nsmallest(k, counts, key=lambda tag: (-counts[tag], tag))
