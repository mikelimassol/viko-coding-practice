"""Slow but obviously correct. It must time out on the large cases."""


def ticket_code_palindrome(code):
    if code == code[::-1]:
        return code
    for extra in range(len(code)):
        fixed = code[:extra] + code[extra + 1 :]
        if fixed == fixed[::-1]:
            return fixed
    return None
