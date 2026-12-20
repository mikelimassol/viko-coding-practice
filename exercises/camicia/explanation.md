## Idea

Simulate the game exactly as it is played. The only question is how to notice a game that never ends: if the same situation comes up twice, everything after it repeats as well.

## How the code works

1. Each card becomes a number: how many cards the other player has to pay for it, or 0 for a number card.
2. At the start of every trick, the hands and the player whose turn it is are stored in `seen`. If they were there before, the game is a loop.
3. The active player puts down their first card. A payment card sets a new debt and passes the turn.
4. A number card pays off one unit of the debt. When the debt is paid, the other player takes the pile and leads the next trick.
5. Without a debt, the turn simply passes.
6. The game ends when a player has no cards left.

## Why it is correct

There is no chance in the game after the cards are dealt. So a situation, meaning both hands and whose turn it is, fully decides what follows. The same situation twice means the game goes round in circles. There are only finitely many situations, so every game either ends or repeats.

Checking only when the pile is empty is enough, because every loop passes through the start of a trick again.

## Complexity

- **Time:** O(t · c) for t tricks and c cards, since each stored situation copies both hands, and `pop(0)` moves the rest of a hand. The number of tricks can't be known beforehand.
- **Space:** O(t · c) for the situations seen.

## Edge cases and easy mistakes

- **Only the payment cards matter.** The suits and number values are dropped, so situations are equal whenever the game would go on in the same way.
- **The turn belongs to the situation.** Without it, two different situations look the same.
- **A player who runs out of cards** in the middle of a trick loses the pile, which counts as one more trick.
- The pile goes to the **bottom** of the winner's hand, in the order in which it was played.

## Other approaches

- **`deque`** for the hands makes taking the first card O(1).
- **Tortoise and hare:** run two games, one at double speed, and compare them. No memory for the situations, but three times the work.
- **A limit on the number of cards** is simple, but only a guess.
