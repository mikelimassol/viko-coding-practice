## Idea

For each length, remember only the lowest price with which a trend of that length can end. A low end is always better, because more prices can follow it. This list is sorted, so a binary search finds the place for each new price.

## How the code works

1. `ends[i]` is the lowest last price of a trend with `i + 1` days.
2. `bisect_right` counts how many of these ends are at most the new price. The price can follow the longest of them.
3. If that makes a new length, the price is added at the end.
4. Otherwise it replaces the end that was there, which was higher.
5. The length of the list is the answer.

## Why it is correct

After each day, `ends` is right for all trends so far. A new price can only improve one entry: it can't follow trends with a higher end, and for shorter lengths, there is already an end that is as low or lower. The list stays sorted, because a longer trend contains a shorter one that ends no higher.

## Complexity

- **Time:** O(n log n).
- **Space:** O(n).

## Edge cases and easy mistakes

- **Equal prices are allowed**, so it must be `bisect_right`. With `bisect_left`, the trend would have to rise strictly.
- **`ends` isn't a real trend.** Its entries may come from different ones, and even in an impossible order. Only its length is right.
- **No prices** give 0.
- **Days can be left out**, so this isn't the longest run of neighbours.

## Other approaches

- **For each day, look at all earlier days:** the longest trend that ends at a price that is as low or lower, plus 1. O(n²), easier to find, and a good first answer.
- **To return the trend itself**, store for each day which one came before it, and walk back.
- **Compare with the sorted prices:** the longest common subsequence of both. O(n²), but a nice connection.
