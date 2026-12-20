Passengers queue at the gate in the order of their boarding groups. Then a connecting flight lands, and its passengers have to be let into the queue at the right places.

## Your task

Each person is `[group, name]`. `queue` is sorted by group, and has one free place, `None`, **at its end** for each late arrival. `late` is sorted by group as well. Put everyone from `late` into `queue`, so that all of it is sorted by group again.

- **Change the list `queue` itself.** Nothing has to be returned, and a new list with the right order doesn't count.
- In the same group, those who were already in the queue stay **in front of** the late arrivals.
- Otherwise, people of the same group stay in the order in which they were in their own list.

Can you do it without a copy of the queue?
