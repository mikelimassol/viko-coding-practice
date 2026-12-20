## Idea

Write the chart in a fixed order: the person, then their left part, then their right part, with a mark for each empty place. Then the text can be read back in the same order. To be safe with any name, write its length in front of it.

## How the code works

1. `encode` writes a dash for an empty place. A person is written as `length:name`, followed by both parts.
2. The pieces are collected in a list and joined at the end.
3. `decode` keeps the current `position` in the text.
4. `read` returns `None` for a dash. Otherwise it finds the colon, reads the length, and takes exactly that many characters as the name.
5. Then it reads the left part and the right part in the same way.

## Why it is correct

Both functions follow the same order. After a name, `read` is called once for the left and once for the right, and each call uses up exactly the part that `write` has written. The empty places are marked, so it is always clear where a part ends.

A name is cut out by its length and never searched, so it can contain dashes, colons or digits.

## Complexity

- **Time:** O(c) for c characters in the text.
- **Space:** O(c), and the depth of the chart for the nested calls.

## Edge cases and easy mistakes

- **An empty name** is written as `0:`, and an empty place as `-`. They can't be mixed up.
- **Separating names with a comma** fails as soon as a name contains one.
- **`text.index(":", position)`** finds the colon after the length, because only digits stand in between.
- **The order of `read(), read()`:** Python works out arguments from left to right, so the left part is read first.
- **Adding to one string** in a loop can be slow. A list and `join` avoids that.

## Other approaches

- **`json.dumps`** of a list of names in level order, with `null` for empty places: JSON takes care of all the special characters. Short and safe, and the best choice in real code.
- **Nested lists as JSON** `[name, left, right]`: even simpler, but the depth of nesting is limited.
- **Two orders**, such as preorder and inorder, only work if all the names are different.
