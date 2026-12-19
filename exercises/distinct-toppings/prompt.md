At the end of the day, an ice cream van has a few portions of toppings left. Some of them are the same. The last customer wants to see **every choice** that is still possible before deciding.

## Your task

`portions` lists the toppings that are left, with one entry for each portion. Return all the **different** ways to choose **at least one and at most `most`** of these portions.

- Each portion can be used only once. So there can be two lots of nuts on an ice cream only if there are two portions of nuts.
- Two choices with the same toppings, each the same number of times, are the same choice. List it once.
- Write each choice in alphabetical order.
- List **smaller choices first**. Choices of the same size are sorted the way Python sorts lists.
