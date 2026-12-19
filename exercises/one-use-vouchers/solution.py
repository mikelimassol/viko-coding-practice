# Time O(2^n * n) in the worst case, space O(n) besides the result.
def one_use_vouchers(vouchers, amount):
    vouchers = sorted(vouchers)
    combinations = []
    chosen = []

    def choose(start, remaining):
        if remaining == 0:
            combinations.append(chosen[:])
            return
        for position in range(start, len(vouchers)):
            value = vouchers[position]
            if value > remaining:
                # All the vouchers after this one are too big as well.
                break
            # The same value in the same place would give the same combinations again.
            if position > start and value == vouchers[position - 1]:
                continue
            chosen.append(value)
            choose(position + 1, remaining - value)
            chosen.pop()

    choose(0, amount)
    return sorted(combinations, key=lambda values: (len(values), values))
