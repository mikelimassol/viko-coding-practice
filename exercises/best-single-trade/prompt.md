A farmer has one empty silo. This year, they want to fill it with grain **once** and sell all of it again on a later day. Looking back at last year's prices, they wonder what the perfect days would have been.

## Your task

`prices` lists the price of a full silo on each day, and the first entry is **day 1**. Return the day to buy and the day to sell, as `[buy, sell]`, that earn the **most money**.

- The grain has to be bought before it can be sold.
- If several trades earn the most, return the one that **sells first**. If there is still a choice, keep the grain for the **shortest time**.
- If no trade earns any money, return `None`.
