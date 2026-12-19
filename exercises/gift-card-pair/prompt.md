You have a gift card that can be used only once, for exactly **two items**. Whatever is left on the card afterwards is lost, so you want to spend all of it.

You walk past the shelves once, from the first item to the last, and stop as soon as you have seen two items that use up the card.

## Your task

`prices` lists the prices of the items in the order in which you see them, and `card` is the amount on the card. Return the **positions** of the two items, the earlier one first. Positions start at 0.

- The two prices have to add up to **exactly** `card`.
- The same item can't be bought twice, but two items may have the same price.
- If several pairs are possible, return the one that you have **seen completely first**. If there is still a choice for the earlier item, take the one that you saw first.
- If there is no such pair, return `None`.
