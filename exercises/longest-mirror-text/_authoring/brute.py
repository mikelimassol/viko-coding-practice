"""Slow but obviously correct. It must time out on the large cases."""

MIRROR = dict(zip("ilmotuvwxbdpq", "ilmotuvwxdbqp", strict=True))


def longest_mirror_text(text):
    longest = ""
    for start in range(len(text)):
        for end in range(start + 1, len(text) + 1):
            piece = text[start:end]
            turned = "".join(MIRROR.get(letter, "-") for letter in reversed(piece))
            if piece == turned and len(piece) > len(longest):
                longest = piece
    return longest
