In a raffle, everybody can buy as many tickets as they like, so a player with twice as many tickets is twice as likely to win. The numbers on the tickets go up without a gap: the first player gets numbers 1, 2, 3 and so on, and the next player carries on from there. A machine draws a number, and the raffle has to say who wins.

## Your task

Write the class `RaffleDraw`.

| Method | What it does |
|---|---|
| `RaffleDraw(players)` | Starts a raffle. Each player is `[name, tickets]`, in the order in which they got their numbers |
| `winner(number)` | Returns the name of the player who has the ticket with this number |

- A player with 0 tickets has no number, and can never win.
- If no player has the number, `winner` raises `ValueError("no such ticket")`.
- The ticket stays in the raffle, so the same number can be drawn again.
