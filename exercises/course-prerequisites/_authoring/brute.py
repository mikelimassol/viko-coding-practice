"""Slow but obviously correct. It must time out on the large cases."""


def course_prerequisites(courses, prerequisites):
    order = []
    while len(order) < len(courses):
        available = [
            course
            for course in courses
            if course not in order
            and all(needed in order for other, needed in prerequisites if other == course)
        ]
        if not available:
            return []
        order.append(min(available))
    return order
