# Time O(n!) at worst, but a row is given up at the first bad pair.
# Space O(n^2) besides the result.
def team_seating(people, apart):
    people = sorted(people)
    neighbours = {person: [] for person in people}
    kept_apart = {frozenset(pair) for pair in apart}
    for person in people:
        for other in people:
            if other != person and frozenset((person, other)) not in kept_apart:
                neighbours[person].append(other)

    seatings = []
    row = []
    seated = set()

    def seat(person):
        row.append(person)
        seated.add(person)
        if len(row) == len(people):
            # The other way round, the row would start with its last name.
            if row[0] <= row[-1]:
                seatings.append(row.copy())
        else:
            for other in neighbours[person]:
                if other not in seated:
                    seat(other)
        row.pop()
        seated.remove(person)

    for person in people:
        seat(person)
    return seatings
