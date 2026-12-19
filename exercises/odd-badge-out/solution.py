# Time O(n), space O(1).
def odd_badge_out(scans):
    # A number XORed in twice cancels out, whatever comes in between.
    left_over = 0
    for badge in scans:
        left_over ^= badge
    # Badge numbers start at 1, so 0 means that everything cancelled out.
    return left_over or None
