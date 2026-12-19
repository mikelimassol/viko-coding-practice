# The end of a word, as a key that is not a letter.
END = ""


# Time O(cells * 8^length) at worst, but only prefixes of words are followed.
# Space O(total length of the words).
def grid_word_hunt(grid, words):
    prefixes = {}
    for word in words:
        node = prefixes
        for letter in word:
            node = node.setdefault(letter, {})
        node[END] = word

    cells = {
        (row, column): letter
        for row, line in enumerate(grid)
        for column, letter in enumerate(line)
    }
    found = set()

    def follow(cell, node):
        # node holds what may come after the letters before this cell.
        letter = cells.get(cell)
        if letter not in node:
            return
        after = node[letter]
        if END in after:
            found.add(after.pop(END))
        # The cell is taken while the rest of the word is looked for.
        cells[cell] = None
        row, column = cell
        for next_row in (row - 1, row, row + 1):
            for next_column in (column - 1, column, column + 1):
                follow((next_row, next_column), after)
        cells[cell] = letter
        if not after:
            # Every word that starts this way has been found.
            del node[letter]

    for cell in list(cells):
        follow(cell, prefixes)
    return [word for word in words if word in found]
