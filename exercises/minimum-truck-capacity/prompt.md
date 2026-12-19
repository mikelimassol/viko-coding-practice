A courier has to move a line of parcels with one truck, in a limited number of trips. The parcels must leave in the order in which they stand in the line. The courier wants to rent the smallest truck that can do it.

## Your task

`weights` holds the weight of each parcel, in order. The truck makes at most `trips` trips, and has room for at most `slots` parcels on each, however light they are. Return the **smallest capacity**, in kilos, with which **all parcels can be moved**.

- The total weight of a trip can't be more than the capacity.
- A trip takes the next parcels in the line. None can be skipped or split.
- If no truck can do it, because there are too many parcels for the trips and slots, return `None`.
