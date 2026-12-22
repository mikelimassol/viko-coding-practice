def dry_run(posts, k):
    answer = top_k_tags(posts, k)
    counts = Counter(tag for post in posts for tag in set(post))
    figures = [draw.row(f"Post {i}" + (": each tag counts once" if len(set(post)) < len(post) else ""), draw.cells(post, "blue", strike=[j for j, t in enumerate(post) if t in post[:j]])) for i, post in enumerate(posts, start=1)]
    order = sorted(counts, key=lambda tag: (-counts[tag], tag))
    return answer, [
        draw.idea(
            f"Two steps: **count** how many posts use each tag, then take the {k} largest counts.",
            "A tag that comes twice in one post counts only once. Turning the post into a **set** throws out the repeats.",
        ),
        draw.section(
            "1. Count the posts for each tag",
            *figures,
            draw.table(["Tag", "Posts"], sorted(counts.items())),
            code="counts = Counter(tag for post in posts for tag in set(post))",
        ),
        draw.section(
            f"2. Take the best {k}",
            draw.row("Most posts first, then by the alphabet", draw.cells(order, "grey", {i: f"(-{counts[t]}, {t!r})" for i, t in enumerate(order)}, green=range(k))),
            draw.legend(green="Taken", grey="Left out"),
            draw.text("`nsmallest` looks for the *smallest* keys. With a minus in front, the largest count becomes the smallest number. If the counts are equal, the tag itself decides."),
            draw.code(f"return {answer}"),
            code="return heapq.nsmallest(k, counts, key=lambda tag: (-counts[tag], tag))",
        ),
        draw.cost("O(t + d log k)", "`t` is the number of tags in all the posts and `d` the number of different ones. Counting takes one step for each tag. Then each different tag may go into a **heap** of k items, for `log k` steps.", "O(d)", "The counter has one entry for each different tag."),
        draw.remember(
            "**The k most frequent → `Counter`, then a heap.**",
            "**Sort by `(-count, name)`:** the highest count first, then by name.",
            "**Read carefully what is counted.** Posts, not uses.",
        ),
    ]
