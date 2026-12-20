A company gives its servers short names. Because of an old monitoring tool, a server can't simply get a completely different name. It has to be renamed in small steps, and the tool has to know every name on the way.

## Your task

In one step, a name can change in one of two ways:

- **one letter** becomes another letter;
- **two letters next to each other** swap their places.

Return the smallest number of steps from the name `start` to the name `target`. After each step, the server must have a name that is in `allowed`, and that includes `target`.

- `start` doesn't have to be in `allowed`, because the server already has that name.
- If `start` and `target` are the same, there is nothing to do, so return 0, whatever is in `allowed`.
- If there is no way to `target`, return `None`.
- `allowed` is in no particular order, and a name can be in it more than once.
