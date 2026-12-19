A goods train has to be put in a new order, but the side track of the station is short. It only holds `size` wagons at a time. So the workers start **at the back of the train**: they push the last `size` wagons onto the side track, which turns their order around, then the `size` wagons before those, and so on. Each batch goes back to the place it came from.

## Your task

The train is a linked list. `wagons` is its first node, and the value of each node is the number of a wagon. Reverse the wagons **within each batch** and return the first node of the train.

- Batches are counted **from the end** of the train, and each one has exactly `size` wagons.
- If there are fewer than `size` wagons left at the **front**, they stay as they are.
- An empty train is `None`.
