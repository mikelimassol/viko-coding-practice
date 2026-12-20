## Idea

Split the paths into folder names. Start with the folders of the first path, and shorten them for each other path to the part that is the same from the beginning.

## How the code works

1. `folders_of` splits a path at `/` and drops the last name, which is the file. The first name is empty, because the path starts with `/`.
2. `shared` starts with the folders of the first path.
3. For each other path, count how many names are equal from the start, and stop at the first difference.
4. Keep only that many names.
5. Join them with `/`. If only the empty name is left, the result would be empty, so `/` is returned.

## Why it is correct

After each path, `shared` is the longest list of folders that all the paths so far begin with. A folder shared by everybody must be shared by these, so shortening never removes too much. Every path starts with the empty name, so at least the top folder always remains.

## Complexity

- **Time:** O(c) for c characters in all the paths.
- **Space:** O(p) for the parts of one path at a time.

## Edge cases and easy mistakes

- **Comparing characters instead of names** is the main trap: `/home/ann` and `/home/anna` share `/home/ann` as text, but only `/home` as a folder. That is also what `os.path.commonprefix` gets wrong.
- **A single path:** the answer is the file's folder, not the file.
- **Nothing in common:** return `/`, not an empty text.
- `zip` stops at the shorter path, so a shallow file limits the depth by itself.

## Other approaches

- **Compare only the smallest and the largest list of folders:** what these two share in sorted order, all the others share too. Neat, and O(c) to find them.
- **Go name by name with `zip(*all_folders)`**, and stop when a column has more than one value.
- **`os.path.commonpath`** does this in real code. It compares whole names, but with a single path it returns the file itself.
