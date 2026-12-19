A museum has a square hall, divided into squares. At night, every row of the hall needs its own guard. The guards are easily distracted: they start chatting as soon as they can see each other. A guard looks along the row, the column and both diagonals, all the way to the walls.

## Your task

`hall` holds one string per row, where `.` is a free square and `#` is a square with a low statue. Return **in how many ways** the guards can be placed, with one in every row, so that no guard can see another one.

- A guard can't stand on a square with a statue.
- The statues are low, so the guards **see over them**.
- Two ways that mirror each other are still two different ways.
