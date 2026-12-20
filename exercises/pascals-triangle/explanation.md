## Idea

Each number in the triangle is the sum of the two above it. Put the row above next to a copy of itself that is shifted by one place, with a 0 in the gap, and add both.

## How the code works

1. A negative number of rows is an error. With 0 rows left, the result is an empty list.
2. `temp_row` is the previous row with a 0 at the end.
3. Read backwards, the same list has its 0 at the front. Adding both, place by place, gives the new row.
4. The result is the previous row, followed by the rows that the next call returns.

## Why it is correct

Every row is the same from both sides. So the reversed list is simply the row shifted by one place. At each place, the sum therefore adds the two neighbours in the row above. At the ends, one of them is the 0, which leaves the 1.

## Complexity

- **Time:** O(n²) for the numbers in n rows. The added lists of rows copy at most O(n²) entries more.
- **Space:** O(n²) for the result.

## Edge cases and easy mistakes

- **0 rows** give an empty list, and a negative number raises a `ValueError`.
- **Recursion reaches Python's limit** at about 1,000 rows. A loop doesn't.
- **`previous_row=[1]`** is a default list that all calls share. It does no harm here only because it is never changed. It does appear in the result, though, so a caller who changes the first row also changes the default. `None` would be safer.

## Other approaches

- **A loop:** start with `[1]`, and build each row from the last one. No limit, and just as short. This is the better version.
- **`math.comb(row, place)`** gives each number directly.
- **From left to right inside a row:** each number is the one before it times `(row - place + 1) / place`. No row above is needed.
