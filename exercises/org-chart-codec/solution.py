# Time O(length of the text) and space O(length of the text) for both.
class OrgChartCodec:
    # A person is written as the length of the name, a colon and the name, then their
    # left part and their right part. A missing person is a dash: "3:Ann-3:Bob--".
    # With the length, no character in a name can be mistaken for something else.
    def encode(self, boss):
        parts = []

        def write(node):
            if node is None:
                parts.append("-")
                return
            parts.append(f"{len(node.val)}:{node.val}")
            write(node.left)
            write(node.right)

        write(boss)
        return "".join(parts)

    def decode(self, text):
        position = 0

        def read():
            nonlocal position
            if text[position] == "-":
                position += 1
                return None
            colon = text.index(":", position)
            start = colon + 1
            end = start + int(text[position:colon])
            position = end
            return TreeNode(text[start:end], read(), read())

        return read()
