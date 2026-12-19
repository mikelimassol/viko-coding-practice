# Time O(n), space O(n) for the result.
def output_without_one(start, factors):
    # First only what comes out of the machines before each one.
    shown = []
    product = start
    for factor in factors:
        shown.append(product % 10_000)
        product = product * factor % 10_000
    # Then multiply by the factors of the machines after it.
    product = 1
    for machine in reversed(range(len(factors))):
        shown[machine] = shown[machine] * product % 10_000
        product = product * factors[machine] % 10_000
    return shown
