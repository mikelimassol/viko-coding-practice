# Time O(n), space O(1).
def message_decodings(message):
    # In how many ways the message can be read up to the digit before, and up to here.
    before, ways = 0, 1
    previous = ""
    for digit in message:
        # Any digit is a letter on its own. Two digits are one from 10 to 25.
        pairs = before if "10" <= previous + digit <= "25" else 0
        before, ways = ways, ways + pairs
        previous = digit
    return ways
