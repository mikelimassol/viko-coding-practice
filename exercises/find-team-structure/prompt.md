A large company has found out that one of its teams works especially well. Now it wants to know **how often the same team** already exists.

In the organisation chart, every manager has at most two people reporting directly to them, one on the left side and one on the right. The value of each node is not a person but a **job code**, so the same value can be in the chart many times. The team of a person is that person with **everybody below them**, down to the last one.

## Your task

`company` is the top of the whole chart, and `team` is the top of the team that works so well. Return **how many people in the company have exactly this team**: the same jobs in the same positions, with nobody missing and nobody extra.

- Left and right are different positions.
- The team may be in the chart many times, or not at all.
- An empty company is `None`. The team has at least one person.
