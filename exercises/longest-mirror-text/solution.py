MIRROR = dict(zip("ilmotuvwxbdpq", "ilmotuvwxdbqp", strict=True))


# Time O(n^2), space O(1).
def longest_mirror_text(text):
    longest = ""
    for middle in range(len(text)):
        # The middle is a letter, or the gap before it.
        for left, right in ((middle, middle), (middle - 1, middle)):
            while (
                left >= 0
                and right < len(text)
                and MIRROR.get(text[left]) == text[right]
            ):
                left -= 1
                right += 1
            # Both ends have gone one step too far.
            if right - left - 1 > len(longest):
                longest = text[left + 1 : right]
    return longest
