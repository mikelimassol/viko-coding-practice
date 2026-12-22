def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        school = step.names["school"]
        if "add_student" in step.line:
            new = school.add[-1]
            figures.append(draw.text(f"`{step.line}`: " + ("a new name, so the student is added." if new else "this name is in the school already, so nothing changes, and we note `False`.")))
            figures.append(draw.row("db, from name to grade", [draw.cell(name, "blue" if new and at == len(school.db) - 1 else "plain", note=f"grade {grade}") for at, (name, grade) in enumerate(school.db.items())]))
    last = script[-1]["run"]
    if "added" in last:
        code, why = "def added(self):", "`added` returns one yes or no for each attempt, and starts a new list for the next time. `[:]` makes a copy, so the returned list stays as it is."
        final = [draw.row("add: did it work?", draw.cells(answer[0], green=[i for i, ok in enumerate(answer[0]) if ok], red=[i for i, ok in enumerate(answer[0]) if not ok]))]
    else:
        code = "def roster(self, grade=0):"
        groups = {}
        for name, grade in school.db.items():
            groups.setdefault(grade, []).append(name)
        why = "First, the names are collected by grade. A `defaultdict(list)` makes an empty list whenever a new grade comes up. Then " + (
            "the names of the one grade we asked for are sorted." if "grade(" in last else "the grades are taken in order, and the names within each grade are sorted."
        )
        final = [draw.table(["Grade", "Names, sorted"], [[grade, ", ".join(sorted(groups[grade]))] for grade in sorted(groups)])]
    return answer, [
        draw.idea(
            "A **dictionary** from name to grade is the natural way to store this. A key can exist only once, so a student can't be in the school twice, and looking up a name is fast.",
            "Order doesn't matter while we store. We sort only when somebody asks for a list.",
        ),
        draw.section("1. Add the students", *figures, draw.legend(blue="Just added", plain="Was there before"), code=draw.block("def add_student(self, name, grade):")),
        draw.section("2. Answer the question", draw.text(why), *final, draw.code(f"{last} = {answer[-1]}"), code=draw.block(code)),
        draw.cost("O(n log n)", "`n` is the number of students. Adding one takes about one step. Asking for the list has to sort the names, and that is the slow part.", "O(n)", "The dictionary holds every student once."),
        draw.remember(
            "**Something may exist only once?** Make it the key of a dictionary.",
            "**`defaultdict(list)`** is made for collecting things in groups.",
            "**Sort when you read, not when you write,** if you write more often than you read.",
        ),
    ]
