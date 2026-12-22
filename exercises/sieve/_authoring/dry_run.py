def dry_run(limit):
    answer = primes(limit)
    own = 30
    result, notes = trace(lambda: primes(own), "if prime[idx]:", see=lambda now: (now.idx, list(now.prime)))
    figures, crossed = [], set()

    def picture(label, now=None, fresh=(), done=False):
        def cell(number):
            if number == now:
                return draw.cell(number, "amber")
            if number in fresh:
                return draw.cell(number, "red", True)
            if number in crossed:
                return draw.cell(number, "grey", True)
            return draw.cell(number, "green" if done else "plain")

        return draw.grid(label, [[cell(number) for number in range(line, line + 10) if 2 <= number <= own] for line in (1, 11, 21)])

    for idx, prime in notes:
        if not prime[idx]:
            figures.append(draw.text(f"{idx} is crossed out already, so its multiples are too. Go on."))
            continue
        many = set(range(idx * idx, own + 1, idx))
        figures.append(picture(f"{idx} is a prime: cross out {idx * idx}, {idx * idx + idx}, {idx * idx + 2 * idx} …" if len(many) > 2 else f"{idx} is a prime: cross out {', '.join(map(str, sorted(many)))}", idx, many))
        crossed |= many
    figures.append(picture("What is left are the primes", done=True))
    return answer, [
        draw.idea(
            "Testing each number by itself takes long. The **sieve** works the other way round: write down all the numbers, take the first one that is left, and cross out **all its multiples**. They can't be primes. Then take the next one that is left.",
            "Two things save work. Start crossing out at the **square** of the number, because smaller multiples have a smaller factor and are gone already. And stop at the square root of the limit, for the same reason.",
        ),
        draw.section("1. This sample", draw.text(f"There is no prime up to {limit}, because the first one is 2." if limit < 2 else "2 is the only prime up to 2. There is nothing to cross out."), draw.code(f"return {answer}"), code="prime[0] = prime[1] = False"),
        draw.section(
            f"2. A larger example of our own: up to {own}",
            *figures,
            draw.legend(amber="Its multiples are crossed out", red="Crossed out now", grey="Crossed out before", green="A prime"),
            draw.text(f"The square root of {own} is about 5.5, so after 5 we are done."),
            draw.code(f"return {result}"),
            code=draw.block("for idx in range(2, int(limit ** 0.5) + 1):"),
        ),
        draw.cost("O(n log log n)", "`n` is the limit. That is hardly more than `n`: for each prime, only its multiples are crossed out, and large primes have few of them.", "O(n)", "One yes or no for each number."),
        draw.remember(
            "**All the primes up to a limit → the sieve.** One single number: divide up to the root.",
            "**Start at the square, stop at the root.**",
            "**The list needs `limit + 1` places,** because it begins at 0.",
        ),
    ]
