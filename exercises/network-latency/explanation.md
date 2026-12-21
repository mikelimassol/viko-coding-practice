## Idea

Follow the alerts in the order in which they arrive. A heap gives the next one. The first alert that gets to a server decides its time, and the server then passes it on. This is Dijkstra's algorithm.

## How the code works

1. `following` lists the links that go out from each server.
2. `coming` holds the alerts on their way as `(time, server)`, with the earliest on top.
3. If the server already has a time, this alert is too late and is skipped.
4. Otherwise the time is stored. For each link, a new alert arrives after the check and the way: `now + delays[server] + time`.

## Why it is correct

All times are 0 or more, so an alert that is sent on never arrives before the one that caused it. The heap therefore gives the alerts in order of time. When a server gets its first alert, every other one that is still coming, or will be sent later, arrives at the same time or after it. So the first time is the right one.

## Complexity

- **Time:** O((s + l) log l) for s servers and l links.
- **Space:** O(s + l).

## Edge cases and easy mistakes

- **The delay belongs to the sender.** It counts for the servers after it and not for the server itself. The `start` server has one too.
- **Servers that are never reached** keep `None`.
- **`if arrivals[other]`** would treat a time of 0 as "no time yet". Compare with `None`.
- **Old entries stay in the heap** and are skipped when they come up. That is easier than removing them.

## Other approaches

- **Put the delay on the links:** add `delays[a]` to the time of every link from `a` first. Then it is the plain standard algorithm.
- **Bellman-Ford:** go over all the links again and again until nothing changes. O(s · l), without a heap, and it also works with negative times.
- **Breadth-first search** is right only if all the links take equally long.
