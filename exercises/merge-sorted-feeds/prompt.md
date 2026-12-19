A news app follows many sources. Each source delivers its own feed, a linked list of post numbers. A higher number means a newer post. The app shows all of them as one feed.

## Your task

`feeds` is a list with the first node of each feed. Every feed is in order, from the lowest post number to the highest. Join them into **one linked list in the same order**, and return its first node.

- A post may be in several feeds, or more than once in the same feed. Show it **only once**.
- An empty feed is `None`, also when you return one.
