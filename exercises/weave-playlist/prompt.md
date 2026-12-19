A radio station keeps its songs in a linked list, with the newest hits at the front and the oldest classics at the back. Listeners should hear a mix of both: always **two songs from the front**, and then **one from the back**.

## Your task

`songs` is the first node of the list, and the value of each node is a song number. Put the songs in the new order and return the first node:

1. Take the **first two** of the songs that are left, in their order.
2. Take the **last one** of the songs that are left.
3. Start again, until no song is left.

- If only one or two songs are left, they come from the front, so their order doesn't change.
- An empty list is `None`.
