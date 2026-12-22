def dry_run(limit, multiples):
    def picture(until, kinds):
        hits = [value for value in range(until) if any(value % one == 0 for one in kinds if one > 0)]
        notes = {value: " and ".join(str(one) for one in kinds if one > 0 and value % one == 0) for value in hits if value}
        return draw.row(f"The numbers below {until}", draw.cells(range(until), "grey", {value: f"by {note}" for value, note in notes.items()}, green=hits), result=f"= {sum(hits)}")

    answer = sum_of_multiples(limit, multiples)
    own, kinds = 13, [3, 4]
    return answer, [
        draw.idea(
            "Which numbers below the limit can be divided by **at least one** of the given numbers? Add them up. A number that fits twice, such as 12 for 3 and 4, may only **count once**.",
            "That works by itself if we go through the numbers, and not through the multiples: each number is looked at once and gets a yes or a no. `any` says yes as soon as one of the divisions has the rest 0.",
        ),
        draw.section(
            "1. This sample",
            picture(limit, multiples),
            draw.text("0 can be divided by everything, but it adds nothing."),
            draw.code(f"return {answer}"),
            code="if any(value % multiple == 0",
        ),
        draw.section(
            f"2. A longer example of our own: below {own}, with {kinds[0]} and {kinds[1]}",
            picture(own, kinds),
            draw.text("12 fits both, but it is in the sum only once."),
            draw.code(f"return {sum_of_multiples(own, kinds)}"),
            code=draw.block("return sum(value for value in range(limit)"),
        ),
        draw.cost("O(n × m)", "`n` is the limit and `m` how many numbers are given. In the worst case, each number is divided by all of them.", "O(1)", "The values are made one by one and added at once. No list is stored."),
        draw.remember(
            "**Count once, even if it fits twice → ask `any` for each number,** or collect in a set.",
            "**Leave out 0 as a divisor.** Dividing by 0 is an error.",
            "**`range(limit)` stops before the limit,** just as the task says.",
        ),
    ]
