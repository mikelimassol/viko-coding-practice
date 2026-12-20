## Idea

Each digit is a picture of 4 rows by 3 columns. Cut the input into such pictures, and look each one up in a list of the ten known ones. Building that list by cutting up a picture of all the digits avoids writing them out one by one.

## How the code works

1. `split_ocr` cuts a line of digits into blocks: 3 characters from each of the 4 rows.
2. `ALL` shows the digits 1 to 9 and then 0. After cutting, the last is moved to the front, so that the position in `OCR_LIST` is the digit itself.
3. `convert` splits the input into groups of four rows, converts each, and joins the results with commas.
4. `convert_one_line` checks the size, and looks every block up with `index`. An unknown picture becomes `?`.

## Why it is correct

The same function cuts the known digits and the input, so equal pictures give equal lists of strings. A block is then found in the list exactly when it is one of the ten digits, and its position is its value.

## Complexity

- **Time:** O(n) for n characters, because each block is compared with at most ten pictures.
- **Space:** O(n) for the blocks.

## Edge cases and easy mistakes

- **The size:** the number of rows must be a multiple of 4 and the number of columns a multiple of 3. A leftover group of rows has the wrong length and raises the error.
- **Spaces at the end of a row** are part of the picture. Editors and `strip()` like to remove them.
- **The fourth row** of every digit is empty, but has to be there.
- A picture that can't be read is a `?`, not an error.

## Other approaches

- **A dictionary from picture to digit:** join the four pieces into one string and use it as the key. One lookup instead of up to ten comparisons, and `get(picture, "?")` replaces the `try`.
- **Read the segments as bits** (top, middle, left and so on). More compact, but harder to follow.
