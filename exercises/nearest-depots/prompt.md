A delivery company needs to send a van to restock. The dispatcher wants a short list of the closest depots, so that there is a fallback if the first one is closed.

## Your task

Each depot is given as `[x, y]`, and a depot's **number** is its position in the `depots` list, starting at 0. Given the `van`'s position `[x, y]`, return the numbers of the `k` nearest depots, **nearest first**.

- Distance is measured in a straight line.
- If two depots are equally far away, the lower number comes first.
