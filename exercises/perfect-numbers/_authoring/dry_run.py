def dry_run(number):
    answer = classify(number)
    root = int(math.sqrt(number))
    rows = []
    for index in range(2, root + 1):
        if number % index == 0:
            rows.append([index, f"{number} = {index} × {number // index}", f"{index}" if index * index == number else f"{index} and {number // index}"])
        else:
            rows.append([index, f"rest {number % index}", "–"])
    divisors = [1, *divisor_generator(number)]
    total = sum(divisors)
    return answer, [
        draw.idea(
            "Add up all the divisors of a number, but not the number itself. If the sum is the same as the number, it is *perfect*. If it is larger, the number is *abundant*, if it is smaller, *deficient*.",
            "Divisors come in **pairs**: if 28 can be divided by 4, then also by 7, because 4 × 7 = 28. One of the two is never larger than the **square root**. So it is enough to test the numbers up to the root and take both of each pair.",
        ),
        draw.section(
            f"1. Test the numbers from 2 to the root of {number}, which is about {math.sqrt(number):.1f}",
            draw.table(["Number", "Division", "Divisors"], rows),
            draw.text("If both numbers of a pair are the same, as in 5 × 5, it may only count once. That is what the second `if` is for."),
            code=draw.block("for index in range(2, int(math.sqrt(number)) + 1):"),
        ),
        draw.section(
            "2. Add up and compare",
            draw.row("The divisors, with the 1", draw.cells(sorted(divisors), "green"), joiner="+", result=f"= {total}"),
            draw.text(f"{total} is {'the same as' if total == number else 'more than' if total > number else 'less than'} {number}."),
            draw.code(f"return {answer!r}"),
            code=draw.block("aliquot_sum = sum(divisor_generator(number)) + (1 if number > 1 else 0)", "return 'abundant'"),
        ),
        draw.cost("O(√n)", "`n` is the number. Only the numbers up to the square root are tested. For a million, that is 1,000 tests and not a million.", "O(1)", "The divisors are made one by one and added at once."),
        draw.remember(
            "**All the divisors → only up to the square root,** and take both of each pair.",
            "**Don't count the root twice** in a square number.",
            "**1 is a special case:** it has no divisor but itself.",
        ),
    ]
