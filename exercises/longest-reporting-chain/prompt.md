In a strict company, people only talk to their own manager and to the people who report directly to them. There are at most two of those. If two people far apart in the chart want to share some news, it has to be passed on from person to person.

## Your task

`boss` is the top of the organisation chart. Find the two people between whom a message passes through the most hands, and return **how many people are in that chain**, with the first and the last one included.

- The message takes the direct way, so nobody gets it twice.
- The chain may go up and down again, and it doesn't have to include the boss.
- If there is only one person, the result is 1.
- An empty chart is `None`, and the result is 0.
