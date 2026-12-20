## Idea

Compare the code from both ends. As long as the characters match, they can stay. At the first pair that differs, one of those two characters must be the extra one, so there are only two possible repairs to try.

## How the code works

1. `left` and `right` move inwards while their characters are equal.
2. If they meet, the code already reads the same both ways and is returned unchanged.
3. Otherwise, try removing the character at `left`, and then the one at `right`.
4. Each attempt is compared with its reverse (`fixed[::-1]`). The first one that works is returned, or `None` if neither does.

## Why it is correct

Say the characters at `left` and `right` are the first to differ. If both stayed, with the removed character somewhere between them, they would still face each other and still differ. If a character outside them were removed, the result would only be a palindrome if it equals one that comes from removing at `left` or `right`: the matching outer part would have to consist of shifted, equal characters. So trying these two is enough.

`left` is tried first, so the earlier character wins when both work.

## Complexity

- **Time:** O(n). The walk and the two attempts each read the code once.
- **Space:** O(n) for the repaired copies.

## Edge cases and easy mistakes

- **Already a palindrome:** return it as it is, even though removing the middle character might also work.
- **Runs of equal characters**, as in `"aab"`: removing any of them gives the same text, so only the result matters.
- Empty codes and single characters are palindromes.
- Trying only one side is the classic mistake: `"abca"` and similar codes may need the other one.

## Other approaches

- **Check the rest with pointers** instead of building copies. This needs O(1) space apart from the result, at the price of a small helper function.
- **Remove every character in turn** and test the result. This is clearly correct, but O(n²).
- **Allowing k removals** needs dynamic programming (the longest palindromic subsequence), because the choices multiply.
