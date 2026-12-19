# Time O(n log n), space O(n).
def cancel_fewest_bookings(bookings, cleaning):
    cancelled = 0
    free_from = 0
    # The booking that ends first leaves the most time for all the others.
    for start, end in sorted(bookings, key=lambda booking: booking[1]):
        if start >= free_from:
            free_from = end + cleaning
        else:
            cancelled += 1
    return cancelled
