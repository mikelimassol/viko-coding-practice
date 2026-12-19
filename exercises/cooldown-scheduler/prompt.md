A cook prepares one order per minute. Each dish needs its own pan, and after it has been used, the pan has to cool down before the same dish can be made again.

## Your task

`orders` holds the dish of each order, and the cook may prepare them in any order. After a dish, at least `cooldown` **other minutes must pass** before the same dish is made again. In those minutes, the cook makes other dishes or waits.

The cook decides every minute in the same way:

- Of the dishes that can be made now, take the one with the **most orders left**.
- On a tie, take the one that comes first in the alphabet.
- If no dish can be made now but there are orders left, wait for a minute.

Return **what the cook does each minute**, until the last order is done: the name of a dish, or `None` for a minute of waiting.
