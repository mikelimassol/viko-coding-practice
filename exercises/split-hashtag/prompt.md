A museum collects posts about its exhibitions. Hashtags have no spaces, so the museum wants to split them into words again before it counts them.

## Your task

`tag` is the text of a hashtag, without the `#`, and `words` lists the words that the museum knows. Split the whole tag into known words and return them as a list, in their order.

- The same word may be used any number of times.
- If there are several ways, return the one with the **fewest words**. If there are still several, return the one that comes first when Python sorts the lists of words.
- If the tag can't be split into known words, return `None`.
