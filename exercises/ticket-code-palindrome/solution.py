# Time O(n), space O(n).
def ticket_code_palindrome(code):
    left, right = 0, len(code) - 1
    while left < right and code[left] == code[right]:
        left += 1
        right -= 1
    if left >= right:
        return code
    # One of the first two characters that differ must go.
    for extra in (left, right):
        fixed = code[:extra] + code[extra + 1 :]
        if fixed == fixed[::-1]:
            return fixed
    return None
