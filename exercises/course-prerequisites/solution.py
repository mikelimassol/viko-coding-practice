import heapq


# Time O((c + p) log c) for c courses and p prerequisites, space O(c + p).
def course_prerequisites(courses, prerequisites):
    unlocks = {course: [] for course in courses}
    missing = dict.fromkeys(courses, 0)
    for course, needed in prerequisites:
        unlocks[needed].append(course)
        missing[course] += 1
    available = [course for course in courses if missing[course] == 0]
    heapq.heapify(available)
    order = []
    while available:
        done = heapq.heappop(available)
        order.append(done)
        for course in unlocks[done]:
            missing[course] -= 1
            if missing[course] == 0:
                heapq.heappush(available, course)
    # Courses in a cycle never become available.
    return order if len(order) == len(courses) else []
