# Time O(n * m), space O(n + m), for numbers with n and m digits.
def long_multiplication(first, second, digits):
    worth = {digit: value for value, digit in enumerate(digits)}
    base = len(digits)
    # The lowest place comes first, so that places[i + j] takes the product of the
    # digits in the places i and j.
    places = [0] * (len(first) + len(second))
    for i, digit in enumerate(reversed(first)):
        carry = 0
        for j, other in enumerate(reversed(second)):
            carry += places[i + j] + worth[digit] * worth[other]
            places[i + j] = carry % base
            carry //= base
        places[i + len(second)] = carry

    while len(places) > 1 and places[-1] == 0:
        places.pop()
    return "".join(digits[value] for value in reversed(places))
