def dry_run(courses, prerequisites):
    figures = []

    def picture(label, missing, available, done, now=None):
        def tone(course):
            return "amber" if course == now else "green" if course in done else "blue" if course in available else "grey"

        return draw_graph(
            label,
            {course: draw.cell(course, tone(course), note="done" if course in done or course == now else f"needs {missing[course]}") for course in courses},
            [draw_edge(needed, course, arrow=True) for course, needed in prerequisites],
        )

    def see(now):
        ready = sorted(now.available)
        first = ready[0]
        figures.append(picture(f"Can be taken: {', '.join(ready)}. Take {first}", dict(now.missing), ready, list(now.order), first))

    answer, _ = trace(lambda: course_prerequisites(courses, prerequisites), "done = heapq.heappop(available)", see=see)
    counts = {course: sum(1 for one, _ in prerequisites if one == course) for course in courses}
    start = [course for course in courses if not counts[course]]
    return answer, [
        draw.idea(
            "A course can be taken when all the courses it needs are done. So count, for each course, **how many are still missing**. The ones with 0 can be taken now.",
            "After taking a course, everything that needs it has one less missing. When a count reaches 0, that course can be taken too. This is called a **topological sort**.",
            "If several courses can be taken, the first one in the alphabet comes first. A **heap** gives it at once.",
        ),
        draw.section(
            "1. Count what is missing",
            picture("An arrow leads from a course to the ones that need it", counts, start, []),
            draw.legend(blue="Can be taken", grey="Has to wait"),
            code=draw.block("for course, needed in prerequisites:", "heapq.heapify(available)"),
        ),
        draw.section(
            "2. Take one course after another",
            *figures,
            draw.legend(amber="Taken now", green="Done", blue="Can be taken", grey="Has to wait"),
            code=draw.block("while available:"),
        ),
        draw.section(
            "3. The answer",
            draw.text("If some courses need each other in a circle, none of them ever gets to 0. Then the order is too short, and the answer is an empty list. Here all of them are in it."),
            draw.code(f"return {answer}"),
            code="return order if len(order) == len(courses) else []",
        ),
        draw.cost("O((c + p) log c)", "`c` is the number of courses and `p` the number of prerequisites. Each course goes through the heap once, for about `log c` steps. Each prerequisite is used once.", "O(c + p)", "The counts, and for each course the list of courses that need it."),
        draw.remember(
            "**Things that depend on each other → topological sort.**",
            "**Count what is missing, and start with 0.**",
            "**An order that is too short means a circle.**",
        ),
    ]
