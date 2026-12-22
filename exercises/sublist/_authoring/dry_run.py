def dry_run(script):
    answer, rows = [], []
    for step in play(script, answer):
        pass
    call = script[0]["run"]
    one, two = eval(call.split("sublist(")[1].join(["[", ""]).split(") ==")[0] + "]")
    names = {SUBLIST: "SUBLIST", SUPERLIST: "SUPERLIST", EQUAL: "EQUAL", UNEQUAL: "UNEQUAL"}
    result = sublist(one, two)
    checks = [
        ("Are the lists equal?", one == two, EQUAL),
        ("Does list one contain list two?", contains(one, two), SUPERLIST),
        ("Does list two contain list one?", contains(two, one), SUBLIST),
    ]
    for question, yes, outcome in checks:
        rows.append([question, "yes" if yes else "no", names[outcome] if yes else "go on"])
        if yes:
            break
    return answer, [
        draw.idea(
            "Two lists can be equal, one can be part of the other, or neither. `contains(a, b)` answers one question: do the items of `b` stand next to each other somewhere in `a`? Asking it in both directions covers every case.",
            "The names `SUBLIST`, `SUPERLIST`, `EQUAL` and `UNEQUAL` are **constants**: fixed numbers with a name, so that the code reads like a sentence.",
        ),
        draw.section(
            "1. The two lists",
            draw.row("list_one", draw.cells(one, "blue")),
            draw.row("list_two", draw.cells(two, "green")),
            code="def sublist(list_one, list_two):",
        ),
        draw.section(
            "2. Ask one question after another",
            draw.text("The first question with the answer yes decides. Equality has to come first, because two equal lists also contain each other."),
            draw.table(["Question", "Answer", "Result"], rows),
            code=draw.block("if list_one == list_two:", "return UNEQUAL"),
        ),
        draw.section(
            "3. Why the empty list needs no search",
            draw.text("The empty list is part of every list, so `contains` answers yes at once. For lists with items, it tries every start position and compares item by item." if one != two else "Two empty lists are equal, so `contains` isn't even called."),
            code=draw.block("def contains(list_one, list_two):"),
        ),
        draw.section("4. The answer", draw.code(f"return {names[result]}")),
        draw.cost(
            'O(n × m)',
            '`n` and `m` are the lengths of the two lists. In the worst case, we compare almost m items at each of n start positions. That happens only for lists with many repeats.',
            'O(1)',
            'Items are compared in place. No list is copied.',
        ),
        draw.remember(
            "**Check for equal lists first.**",
            "**One helper, used in both directions,** saves writing the search twice.",
            "**The `else` of a `for` loop** runs only if the loop was not left with `break`: here, if every item matched.",
        ),
    ]
