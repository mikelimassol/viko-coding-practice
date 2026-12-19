"""Slow but obviously correct. It must time out on the large cases."""


def find_team_structure(company, team):
    if company is None:
        return 0
    return (
        (written(company) == written(team))
        + find_team_structure(company.left, team)
        + find_team_structure(company.right, team)
    )


def written(node):
    if node is None:
        return ["nobody"]
    return [node.val, *written(node.left), *written(node.right)]
