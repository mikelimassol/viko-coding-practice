For years, an office has laid a new network cable whenever somebody asked for one. Nobody checked whether it was needed. Now the office wants to know which cables were a waste of money.

## Your task

The computers are numbered from 0 to `computers - 1`. `cables` lists the cables in the order in which they were laid, and `[a, b]` joins the computers `a` and `b` in both directions. A cable was **redundant** if, **at the moment it was laid**, data could already get from `a` to `b` over the older cables, directly or through other computers.

Return the **positions** in `cables` of all redundant cables, from low to high, counted from 0.

- Redundant cables stay in place.
- A cable from a computer to itself is always redundant.
- Some computers may have no cable at all.
