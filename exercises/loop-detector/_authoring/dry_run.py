def dry_run(route):
    nodes, node = [], route
    while node and node not in nodes:
        nodes.append(node)
        node = node.next
    back = nodes.index(node) if node else None
    names = [n.val for n in nodes]
    place = {id(n): i for i, n in enumerate(nodes)}

    def picture(label, result="", **pointers):
        notes, tones = {}, {}
        for name, (at, tone) in pointers.items():
            if at is None:
                continue
            notes[at] = f"{notes[at]}, {name}" if at in notes else name
            tones.setdefault(tone, []).append(at)
        return draw.row(label, draw.cells(names, "grey", notes, **tones), joiner="→", result=result)

    answer = loop_detector(route)
    slow = fast = route
    steps = [picture("Both start at the first stop", slow=(0, "blue"), fast=(0, "amber"))]
    number = 0
    while fast is not None and fast.next is not None:
        number += 1
        slow, fast = slow.next, fast.next.next
        met = slow is fast
        steps.append(
            picture(
                f"Round {number}: slow moves 1 step, fast moves 2" + ("" if fast else ", and falls off the end"),
                "they meet, so there is a loop" if met else "",
                slow=(place[id(slow)], "green" if met else "blue"),
                fast=(place[id(fast)] if fast else None, "green" if met else "amber"),
            )
        )
        if met:
            break
    wrap = draw.text(f"After the last stop, the route goes back to position {back}.") if back is not None else draw.text("After the last stop, the route ends.")
    parts = [draw.section("1. Let them run", wrap, *steps, draw.legend(blue="slow", amber="fast", green="Both"), code=draw.block("while fast is not None and fast.next is not None:"))]
    if answer:
        one, two, walk, at = route, slow, [], 0
        while True:
            same = one is two
            walk.append(picture(f"position = {at}" + (": both are at the start of the loop" if same else ""), route=(place[id(one)], "green" if same else "blue"), meeting=(place[id(two)], "green" if same else "amber")))
            if same:
                break
            one, two, at = one.next, two.next, at + 1
        parts += [
            draw.section(
                "2. Find the start of the loop",
                draw.text("Start again from the first stop, and also from where they met, now at the **same** speed. They come together exactly at the start of the loop. Why? `fast` made twice as many steps as `slow`, so the steps of `slow` are a whole number of rounds. The second walker is always that many steps ahead, which means: at the same place, once both are in the loop."),
                *walk,
                code=draw.block("while route is not meeting:"),
            ),
            draw.section(
                "3. Measure the loop",
                draw.text("Walk once around, until the same stop comes up again, and count."),
                draw.row(f"The loop has {answer[1]} stop{'s' if answer[1] > 1 else ''}", draw.cells(names, "grey", green=range(back, len(names))), joiner="→"),
                draw.code(f"return {answer}"),
                code=draw.block("while node is not stop:"),
            ),
        ]
    else:
        parts.append(draw.section("2. The answer", draw.text("`fast` reached the end, so there is no loop. The two stops have the same number, but they are different stops. That is why the code compares with `is` and not with `==`."), draw.code("return None")))
    return answer, [
        draw.idea(
            "Does the route end, or does it go round for ever? We could write down every stop we have seen, but that needs a lot of memory.",
            "Instead, let **two walkers** run: one makes 1 step at a time, the other 2. Without a loop, the fast one reaches the end. In a loop, it comes closer to the slow one by one step in each round, so it must catch up. This is known as **the tortoise and the hare**.",
        ),
        *parts,
        draw.cost("O(n)", "`n` is the number of stops. The walkers meet before the slow one has finished its first round, and the other two walks are no longer than the route.", "O(1)", "There are only a few pointers. A set of all the stops seen would be `O(n)`."),
        draw.remember(
            "**Is there a loop? One slow and one fast pointer.**",
            "**Where does it start? Walk again from the start and from the meeting point,** both at the same speed.",
            "**`is` asks for the same object,** `==` for the same value.",
        ),
    ]
