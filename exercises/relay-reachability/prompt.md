A chain of radio relays stands along a desert road. The signal starts at the first one. Every relay that gets it can send it on, but some of them are stronger than others.

## Your task

The relays are numbered from 0. `ranges[i]` says **how many relays further** relay `i` can send the signal: with a range of 3, it can send it to any one of the next three relays. Return `[last, hops]`:

- `last` is the number of the **furthest relay** that the signal can get to;
- `hops` is the **lowest number of times** that the signal has to be sent to get there.

A range of 0 means that the relay can't send at all. A range may be longer than the rest of the chain. The signal is at relay 0 from the start, with 0 hops.
