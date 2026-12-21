## Idea

Count on how many posts each tag is used, then pick the `k` best. The rule for ties goes into the sort key.

## How the code works

1. `set(post)` removes repeats within one post, so that a tag counts once per post.
2. `Counter` adds up the tags of all the posts.
3. `nsmallest` with the key `(-count, tag)` returns the `k` best tags in the right order.

## Why it is correct

With the minus sign, the highest count becomes the smallest key, so it comes first. Equal counts are decided by the tag, in alphabetical order. The key is different for every tag, so there is only one right order.

## Complexity

- **Time:** O(t + d log k) for t tags in total and d different ones.
- **Space:** O(d).

## Edge cases and easy mistakes

- **A tag repeated on a post** counts once. `Counter` on the plain list would count it several times.
- **`Counter.most_common(k)`** puts equal counts in the order in which they were first seen, not in alphabetical order. That is wrong here, and easy to miss.
- **Fewer than `k` tags:** all of them are returned.
- **`nlargest` with `(count, tag)`** would reverse the alphabet as well.

## Other approaches

- **Sort all the tags:** `sorted(counts, key=...)[:k]` in O(d log d). Shorter to explain, and fine for most sizes.
- **Buckets:** put the tags into lists by their count, and collect from the highest. O(t) to build, plus sorting the tags inside each bucket.
- **A heap of size `k` by hand** needs a key in which the worst tag is on top, and reversing the alphabet for strings is awkward.
