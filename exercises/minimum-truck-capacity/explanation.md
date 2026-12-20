## Idea

Don't work out the capacity directly: guess one and check it. Checking is easy, because you just load each trip as full as possible. If a capacity is enough, every larger one is too, so the smallest can be found with a binary search over the capacities.

## How the code works

1. If there are more parcels than `trips * slots`, no truck can do it, so return `None`.
2. The capacity is at least the heaviest parcel, and never needs to be more than the total weight.
3. Check the middle capacity with `trips_needed`. If it is enough, the answer is this or a smaller one. Otherwise it is larger.
4. `trips_needed` starts a new trip when the next parcel is too heavy for the load, or when all the slots are taken.

## Why it is correct

Filling each trip as far as possible is best: at every point, the trips made so far have moved at least as many parcels as with any other plan. So `trips_needed` gives the true minimum for a capacity.

A larger capacity never needs more trips. So the capacities are "not enough" up to some value and "enough" from there on, and the search ends at the first one that is enough. The upper limit works, because with all the weight allowed only the slots matter, and step 1 checked those.

## Complexity

- **Time:** O(n log S), where S is the sum of the weights. Each check is O(n), and the range of capacities is halved every time.
- **Space:** O(1).

## Edge cases and easy mistakes

- **`low` must start at the heaviest parcel.** With less, a parcel wouldn't fit even into an empty truck.
- **The slot limit** can make more trips necessary although there is weight to spare, and it can make the task impossible.
- Use `high = middle`, not `middle - 1`, because the middle capacity itself may be the answer.
- Sorting the parcels isn't allowed: they must leave in order.

## Other approaches

- **Try the capacities one by one:** O(n · S), far too slow for heavy parcels.
- **Dynamic programming** over the parcels and trips: O(n² · trips). It works, but is slower and longer.
- The same "guess and check" idea fits many tasks that ask for the smallest possible maximum.
