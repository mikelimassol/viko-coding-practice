An office is moving to a new building and wants to rent as few meeting rooms as possible. It also wants to know when the rooms first fill up, so that the cleaners can finish before then.

## Your task

Each meeting is `[start, end]`, in minutes since the start of the day. Return `[rooms, time]`:

- `rooms` is the smallest number of rooms that can hold every meeting;
- `time` is the **earliest** minute at which that many rooms are in use.

A meeting that starts exactly when another one ends can use the same room.
