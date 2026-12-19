A delivery car starts in the **south-west** corner of a city and has to get to the **north-east** corner. To save fuel, it only ever drives **north** or **east**, never back.

## Your task

`city` is a map with one string per row. The **first row is the northern edge** of the city, and the first square of each row is the western edge. A `.` is open, and a `#` is closed because of road works. Return **how many different routes** there are from the bottom left square to the top right one.

- Each move goes one square up or one square to the right on the map.
- The car can't enter a closed square. If the first or the last square is closed, there is no route.
- If the city has only one square and it is open, there is one route: the car is already there.
