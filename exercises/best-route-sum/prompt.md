A railway network starts at a central station. From every station, at most two lines lead on to other stations, and there are no other connections. The railway company wants to open a tourist train and looks for the most profitable route.

## Your task

`centre` is the central station, and the value of each node is the profit that a stop there brings, which may be negative. A route runs along the lines from one station to another, and stops at **every station on the way**. Return the **highest total profit** of any route.

- A route has **at least two stations**.
- It never visits a station twice.
- It may start and end anywhere, and doesn't have to pass the central station.
- If there are fewer than two stations, return `None`. An empty network is `None` as well.
