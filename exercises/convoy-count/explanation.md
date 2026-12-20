## Idea

A boat can only be held up by a boat in front of it. So look at the boats from the lock backwards. Each one either catches up with the slowest boat of the convoy ahead, or it doesn't and starts a convoy of its own.

## How the code works

1. Sort the boats by position, nearest to the lock first.
2. `distance` and `pace` describe the leader of the last convoy, which sets its arrival time.
3. A boat needs `remaining / speed` to arrive with a free canal. If that is more than the leader's time, it never catches up and starts a new convoy.
4. Otherwise it joins the last convoy, whose count goes up by one.
5. The times are compared by multiplying crosswise, so there is no division and no rounding.

## Why it is correct

Boats can't overtake, so a convoy arrives when its leader does. A boat behind it would arrive on its own at `remaining / speed`. If that is at or before the leader's time, the boat must catch up by the lock at the latest. If it is later, it never reaches the convoy, and it becomes the slowest so far.

Boats further back meet the last convoy first, so comparing with that one leader is enough.

## Complexity

- **Time:** O(n log n) for the sort. The walk is O(n).
- **Space:** O(n) for the sorted copy.

## Edge cases and easy mistakes

- **Arriving at exactly the same time** counts as catching up, so the comparison is a strict `>`.
- **Rounding:** comparing `remaining / speed` as floats can go wrong for times that are almost equal. Multiplying both sides by the two positive speeds avoids that.
- A boat that joins a convoy doesn't change its time, so `distance` and `pace` stay those of the leader.
- The first boat always starts a convoy, because the starting values stand for a time of 0.

## Other approaches

- **A stack of arrival times:** push each boat and remove it if it catches up with the one before. It is the same idea, and the usual way to present it as a stack problem. Only the top is ever needed, so a single variable does the job.
- **Simulate the trip** second by second: slow, and meetings between two seconds are easily missed.
