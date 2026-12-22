def dry_run(script):
    answer, rows = [], []
    reasons = {
        "BankAccount(": "A new account starts closed.",
        ".open(": "Opening sets the balance to 0, whatever it was before.",
        ".deposit(": "The account is open and the amount is above 0, so it is added.",
        ".withdraw(": "The amount is above 0 and not more than the balance, so it is taken off.",
        ".close(": "From now on nothing but `open` is allowed.",
        ".get_balance(": "The account is open, so the balance may be read.",
    }
    figures = []
    for step in play(script, answer):
        account = step.names["account"]
        why = next(text for part, text in reasons.items() if part in step.line)
        figures.append(draw.text(f"`{step.line}`: {why}"))
        figures.append(
            draw.row(
                "The account now",
                [
                    draw.cell("open" if account.is_open else "closed", "green" if account.is_open else "red", note="is_open"),
                    draw.cell(account.balance, "blue", note="balance"),
                ],
            )
        )
    return answer, [
        draw.idea(
            "The account is an **object**: it keeps its own data between calls. Two things are enough: whether it is open, and how much is in it.",
            "Every method first checks whether it is **allowed**, and raises an error if not. Only then does it change anything. So a refused action never leaves the account half changed.",
            "The `lock` is for programs with several **threads**, parts that run at the same time. `with self.lock:` lets only one of them in. Without it, two deposits at the same moment could both read the old balance, and one would be lost.",
        ),
        draw.section(
            "1. Check first, then change",
            draw.text("`deposit` shows the pattern that the other methods follow too. The picture shows the account after each line of the test."),
            *figures,
            code=draw.block("def deposit(self, amount):"),
        ),
        draw.section("2. The answer", draw.code(f"account.get_balance() = {answer[-1]}")),
        draw.cost("O(1)", "Every method does a few checks and one sum, however much money there is.", "O(1)", "The account keeps a yes or no, one number and the lock."),
        draw.remember(
            "**Check, then change.** Raise the error before touching the data.",
            "**Lock whatever reads and then writes** the same value, if threads share it.",
            "**An account opened again starts at 0,** so `open` has to set the balance.",
        ),
    ]
