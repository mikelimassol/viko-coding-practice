def dry_run(number):
    answer = square_root(number)

    def picture(target):
        root = square_root(target)
        return [draw.row(f"n = {n}: " + ("found" if n == root else "too small, so try the next number"), draw.cells(range(root + 1), "grey", **{"green" if n == root else "amber": [n]}), result=f"{n} × {n} = {n * n}") for n in range(root + 1)]

    low, high, target, halves = 0, 144, 144, []
    while low <= high:
        middle = (low + high) // 2
        halves.append([f"{low} to {high}", middle, middle * middle, "too large" if middle * middle > target else "too small" if middle * middle < target else "found"])
        if middle * middle > target:
            high = middle - 1
        elif middle * middle < target:
            low = middle + 1
        else:
            break
    return answer, [
        draw.idea(
            f"The square root of {number} is the number that gives {number} when multiplied by itself. This solution simply tries 0, 1, 2 and so on until it fits.",
            "The task promises a number that has a whole root. For any other number, this loop would never end.",
        ),
        draw.section(
            "1. Try one number after another",
            *picture(number),
            draw.legend(green="The root", amber="Tried", grey="Not this one"),
            draw.code(f"return {answer}"),
            code=draw.block("while n ** 2 != number:"),
        ),
        draw.section(
            "2. A faster way: halve the range",
            draw.text("Squares only get larger, so **binary search** works: try the middle, and forget the half that can't be right. Here is 144, a number of our own. Counting up takes 12 steps:"),
            draw.table(["Range", "Middle", "Its square", "Result"], halves),
        ),
        draw.cost("O(√n)", "The loop runs once for each number up to the root of `n`. For a million, that is 1,000 steps. Binary search needs only `O(log n)`, about 20 steps.", "O(1)", "There is only one number to keep."),
        draw.remember(
            "**Trying everything is a fine start,** and often good enough.",
            "**Do larger inputs always give larger results? Then binary search works.**",
        ),
    ]
