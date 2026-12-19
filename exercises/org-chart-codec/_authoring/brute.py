"""Slow but obviously correct. It must time out on the large cases."""


import json


class OrgChartCodec:
    def encode(self, boss):
        people = []
        waiting = [(boss, "top")]
        while waiting:
            node, place = waiting.pop()
            if node is not None:
                people.append([place, node.val])
                waiting += [(node.left, place + "L"), (node.right, place + "R")]
        return json.dumps(people)

    def decode(self, text):
        people = json.loads(text)

        def find(place):
            for other, name in people:
                if other == place:
                    return TreeNode(name, find(place + "L"), find(place + "R"))
            return None

        return find("top")
