A monitoring dashboard shows how slow a service has been lately. Each time a new reading comes in, the dashboard shows the worst latency of the last few seconds. Readings don't come at regular times.

## Your task

Each reading is `[second, latency]`. For **every reading**, find the **highest latency among the readings that are less than `window` seconds old** at that moment, the new reading included. Return the results in the order of the readings.

- A reading that is exactly `window` seconds old no longer counts.
- Later readings never count, because they have not happened yet.
