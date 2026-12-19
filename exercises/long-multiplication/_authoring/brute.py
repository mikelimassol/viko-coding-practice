"""Slow but obviously correct. It must time out on the large cases."""


def long_multiplication(first, second, digits):
    total = 0
    for _ in range(value(second, digits)):
        total += value(first, digits)
    written = ""
    while total > 0:
        written = digits[total % len(digits)] + written
        total //= len(digits)
    return written or digits[0]


def value(number, digits):
    total = 0
    for digit in number:
        total = total * len(digits) + digits.index(digit)
    return total
