A chain of lights hangs over a market square. The bulbs have all kinds of colours, because broken ones were replaced with whatever was at hand. For the town's festival, a stretch of the chain that is as long as possible should have **one single colour**.

## Your task

`bulbs` is a string with one letter for the colour of each bulb, such as `"r"` for red. You can swap at most `spares` bulbs for bulbs of **any colour** you like. Return the **longest stretch** that can then have a single colour, as `[start, length]`.

- Positions start at 0.
- The stretch can have any colour, and you don't have to use all the spare bulbs.
- If several stretches are the longest, return the one that **starts first**.
