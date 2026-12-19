A company sends a security alert to all its servers. It starts at one server, and every server that gets the alert passes it on over all its links. The company wants to know when each server hears about it.

## Your task

- `delays[i]` is the time that server `i` needs to **check** an alert before passing it on;
- a link `[a, b, time]` carries the alert from `a` to `b`, in this direction only, and takes `time`;
- `start` is the server where the alert starts, at time 0.

All times are in milliseconds. Return a list with the time at which each server **first gets** the alert, or `None` for a server that never gets it.

- The time a server needs for its own check does **not** count towards the moment when it gets the alert, but it does for all servers after it. That includes the `start` server.
- A server passes the alert on over all its links at once.
- There may be several links between the same two servers.
