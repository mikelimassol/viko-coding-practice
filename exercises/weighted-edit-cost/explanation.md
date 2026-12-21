## Idea

Compare the last letters. Either they are matched with each other, for free or by a replacement, or the last letter of the old text is deleted, or the last one of the new text is inserted. Each case leaves a smaller task, whose cost is in a table.

## How the code works

1. `costs[i]` is the cost of turning the letters of `old` so far into the first `i` letters of `new`. With nothing from `old`, all of them have to be inserted.
2. For each letter of `old`, a new row starts with one more deletion.
3. For each letter of `new`, the cheapest of three options is taken: replace or keep, delete, insert.
4. The last entry is the cost for both whole texts.

## Why it is correct

In any way to change the text, the last letter of `old` either stays in some form or is deleted. And the last letter of `new` either comes from an old one or is inserted. That leaves just the three options. What happens before doesn't depend on this last change, so its cheapest cost can be used.

## Complexity

- **Time:** O(o · n) for texts of o and n letters.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Deleting and inserting can be cheaper** than replacing. `min` finds that by itself.
- **Mixing up the directions:** `previous[position + 1]` is a deletion, and `costs[position]` an insertion. With equal costs, this mistake doesn't show.
- **An empty text** on either side needs only insertions or only deletions.
- **Equal letters** cost nothing, so never try to save by a special rule for them.

## Other approaches

- **A full table:** lets you read off the changes by walking back from the end.
- **Recursion with `cache`:** closest to the idea, limited for long texts.
- **Dijkstra over pairs of positions:** looks at fewer pairs if the texts are nearly the same.
