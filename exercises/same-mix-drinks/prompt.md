The menu of a café has grown over the years, and the new owner suspects that some drinks are on it twice, under different names.

## Your task

Each drink on the `menu` is `[name, portions]`, where `portions` lists its ingredients in the order in which they go into the glass. An ingredient that is used twice is in the list twice. Two drinks are **the same** if they have the same ingredients with the same number of portions of each. The order doesn't matter, but upper and lower case do: `Lime` and `lime` are two ingredients.

Return the drinks that are the same in groups, as a list of lists of names.

- A drink that isn't the same as any other is **left out**.
- In a group, the names are in the order of the menu.
- The groups are in the order in which their **first** drink is on the menu.
