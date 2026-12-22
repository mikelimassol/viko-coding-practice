def dry_run(number):
    answer = prime(number)

    def table(count_to):
        value, notes = trace(lambda: prime(count_to), "if is_prime(next_one):", see=lambda now: (now.next_one, list(now.known)))
        rows = []
        for candidate, known in notes:
            tries, verdict = [], "a prime"
            for item in known:
                if item > sqrt(candidate):
                    break
                tries.append(str(item))
                if candidate % item == 0:
                    verdict = f"no: {item} × {candidate // item}"
                    break
            rows.append([candidate, ", ".join(tries) or "nothing", verdict, f"no. {len(known) + 1}" if verdict == "a prime" else ""])
        return value, draw.table(["Candidate", "Divided by", "Result", ""], rows)

    own = 10
    value, longer = table(own)
    _, this = table(number)
    return answer, [
        draw.idea(
            "A prime can only be divided by 1 and itself. To find the prime with a given number, go through the candidates and count the primes.",
            "Two tricks save work. First: apart from 2 and 3, every prime stands **right next to a multiple of 6**. All the other numbers can be divided by 2 or 3. Second: it is enough to divide by the **primes found so far**, and only up to the **square root**. If a number has a divisor larger than its root, it also has one that is smaller.",
        ),
        draw.section("1. This sample", this, draw.code(f"return {answer}"), code=draw.block("while len(known) < number:")),
        draw.section(
            f"2. A longer example of our own: prime number {own}",
            longer,
            draw.text("25 is next to 24, but it is no prime. Dividing by 2, 3 and 5 finds that out. Numbers such as 9, 15 or 21 never come up."),
            draw.code(f"return {value}"),
            code=draw.block("def is_prime(candidate):") + "\n...\n" + draw.block("for number in count(6, 6):"),
        ),
        draw.cost("O(p × √p)", "Roughly, where `p` is the prime we look for. There are about p / 3 candidates, and for each one we divide by primes up to √p. In truth it is less, because most candidates fail early.", "O(n)", "The `n` primes found so far."),
        draw.remember(
            "**Is it a prime? → divide only up to the square root.**",
            "**A generator (`yield`)** gives the candidates one by one, as many as are needed.",
            "**1 is not a prime.** The first one is 2.",
        ),
    ]
