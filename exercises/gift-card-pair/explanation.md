## Idea

When you reach an item, you know exactly which price the other item must have: `card - price`. Remember the prices you have passed in a dictionary, and you can check at once whether it was among them.

## How the code works

1. `positions` maps each price to the first position where it was seen.
2. For each item, look up the missing price. If it is there, return that position and the current one.
3. Otherwise store the current price, but only if it isn't there yet. `setdefault` does exactly that.
4. If the loop ends without a pair, return `None`.

## Why it is correct

The loop stops at the first item that completes any pair, which is the pair that was "seen completely first". Its partner is the earliest item with the right price, because `positions` never replaces an entry.

The lookup comes before the item is stored, so an item is never paired with itself.

## Complexity

- **Time:** O(n), with one lookup per item.
- **Space:** O(n) for the dictionary.

## Edge cases and easy mistakes

- **Two items with the same price**, such as 5 and 5 for a card of 10, work, because the first one is already stored when the second is reached.
- **Storing before looking up** would pair an item with itself when its price is half the amount.
- **`positions[price] = position`** would keep the last position instead of the first, which is wrong for ties.
- Position 0 counts as false, so test with `in`, and not with the value itself.

## Other approaches

- **Two pointers on sorted prices:** O(n log n), and the positions have to be carried along. The rule for ties makes it awkward. It is the better choice when the list is already sorted.
- **All pairs:** O(n²), too slow for long lists.
