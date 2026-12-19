from collections import Counter


# Time O(n), space O(n) for both charts together.
def find_team_structure(company, team):
    numbers = {}
    counts = Counter()

    def number_of(node):
        # Equal teams get the same number, and different ones never do.
        if node is None:
            return 0
        structure = (node.val, number_of(node.left), number_of(node.right))
        number = numbers.setdefault(structure, len(numbers) + 1)
        counts[number] += 1
        return number

    wanted = number_of(team)
    # Count only the teams in the company.
    counts.clear()
    number_of(company)
    return counts[wanted]
