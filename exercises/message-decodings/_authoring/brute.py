"""Slow but obviously correct. It must time out on the large cases."""


def message_decodings(message):
    if not message:
        return 1
    ways = 0
    for number in range(26):
        if message.startswith(str(number)):
            ways += message_decodings(message[len(str(number)) :])
    return ways
