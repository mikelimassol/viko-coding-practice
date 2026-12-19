"""Slow but obviously correct. It must time out on the large cases."""


def grid_word_hunt(grid, words):
    rows, columns = len(grid), len(grid[0])

    def fits(word, row, column, used):
        if not (0 <= row < rows and 0 <= column < columns):
            return False
        if (row, column) in used or grid[row][column] != word[0]:
            return False
        if len(word) == 1:
            return True
        return any(
            fits(word[1:], row + down, column + right, used | {(row, column)})
            for down in (-1, 0, 1)
            for right in (-1, 0, 1)
        )

    return [
        word
        for word in words
        if any(
            fits(word, row, column, frozenset())
            for row in range(rows)
            for column in range(columns)
        )
    ]
