## Idea

Add up the columns from the right, as on paper. In every column, only the letters that are new there have to be tried. If the last digit of the sum is wrong, give up at once, long before all the letters have a digit.

## How the code works

1. `solve` splits the puzzle into words, and turns them round so that the ones come first.
2. For each column, it counts how often every letter appears: plus on the left side, minus on the right. So the total of each column, with the carry, has to end in 0.
3. It also lists which letters are new in each column, and which can't be 0 because they begin a word.
4. `check_rec` handles one column. It tries all digits for the new letters with `dig_perms`.
5. If the sum can be divided by 10, the rest is carried to the next column. After the last one, the carry has to be 0.

## Why it is correct

A puzzle is right exactly when every column is right, including its carry. The function checks the columns one after the other, and tries all the remaining digits for the new letters. So it finds a solution if there is one. A column that doesn't work can't be saved by later letters, because they don't appear in it.

## Complexity

- **Time:** at most 10! = 3.6 million ways to give digits to ten letters. Checking column by column leaves far fewer.
- **Space:** O(l) for l letters, plus the columns.

## Edge cases and easy mistakes

- **The first letter of a word** can't be 0, even in short words.
- **Different letters** need different digits, so used ones are taken out of the set.
- **More than ten letters** can't work.
- **No solution** gives `None`.

## Other approaches

- **All permutations:** give digits to all letters, and compare the sums. Ten lines with `itertools.permutations`, but slow for ten letters. Adding up one factor per letter (its places in the number) instead of building the words makes it much faster.
- **Letter by letter** with backtracking, in the order of the columns: the same idea as here, usually much shorter and easier to read.
