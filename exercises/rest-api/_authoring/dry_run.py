def dry_run(script):
    answer = []
    for step in play(script, answer):
        names = step.names
    if "/add" in script[-2]["run"]:
        code = draw.block("if user is None:")
        parts = [
            draw.section(
                "1. Look whether Adam exists",
                draw.text("`json.loads(payload)` turns the text into a dictionary: `{'user': 'Adam'}`. The loop looks for that name among the users. There are none yet, so `user` stays `None`."),
                code=draw.block("for idx in users:"),
            ),
            draw.section(
                "2. Add him",
                draw.table(["Field", "Value", "Meaning"], [["name", "Adam", "who it is"], ["owes", "{}", "whom he owes money, and how much"], ["owed_by", "{}", "who owes him money"], ["balance", 0, "what he is owed minus what he owes"]]),
                code=code,
            ),
        ]
    else:
        parts = [
            draw.section(
                "1. Find the answer for this address",
                draw.table(["Question", "Here"], [["Is there a payload?", "no, so it stays None"], ["Is the url '/users'?", "yes"], ["Without a payload: which users?", "all of them, and there are none"]]),
                draw.text("With a payload such as `{'users': ['Adam']}`, only those users would be returned."),
                code=draw.block("if payload is None:"),
            )
        ]
    show = RestAPI({"users": [{"name": n, "owes": {}, "owed_by": {}, "balance": 0} for n in ("Adam", "Bob")]})
    rows = []
    for lender, borrower, amount in [("Adam", "Bob", 5), ("Bob", "Adam", 3)]:
        show.post("/iou", json.dumps({"lender": lender, "borrower": borrower, "amount": amount}))
        for user in show.database["users"]:
            rows.append([f"{lender} lends {borrower} {amount}", user["name"], str(user["owes"]), str(user["owed_by"]), user["balance"]])
    return answer, [
        draw.idea(
            "A REST API answers requests to addresses such as `/users`. Data travels as **JSON**, which is text. So every request does the same three steps: text to Python data (`json.loads`), do the work, and Python data to text (`json.dumps`).",
        ),
        *parts,
        draw.section(f"{len(parts) + 1}. The answer", draw.code(f"json.loads(response) = {answer[-1]}")),
        draw.section(
            f"{len(parts) + 2}. The hard part: debts in both directions",
            draw.text("The sample has no loans, so here are two of our own. If Bob owes Adam 5 and Adam then owes Bob 3, only the **difference** should be left: Bob owes Adam 2."),
            draw.table(["After", "User", "owes", "owed_by", "balance"], rows),
            code=draw.block("for debtor in list(owed_by.keys()):"),
        ),
        draw.cost("O(u + d)", "`u` is the number of users and `d` the number of debts between them. After each change, `update` goes through all of them.", "O(u + d)", "The database holds every user and every debt, on both sides."),
        draw.remember(
            "**JSON is text.** `loads` reads it, `dumps` writes it.",
            "**A debt has two sides,** so change both users.",
            "**`list(d.keys())` before you delete:** a dictionary may not change while you loop over it.",
        ),
    ]
