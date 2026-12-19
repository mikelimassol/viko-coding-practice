# Time O(2^n * n) in the worst case, space O(n) besides the result.
def mirror_segments(beads, shortest):
    ways = []
    pieces = []

    def cut(start):
        if start == len(beads):
            ways.append(pieces[:])
            return
        # Shorter pieces first gives the ways in sorted order.
        for end in range(start + shortest, len(beads) + 1):
            piece = beads[start:end]
            if piece == piece[::-1]:
                pieces.append(piece)
                cut(end)
                pieces.pop()

    cut(0)
    return ways
