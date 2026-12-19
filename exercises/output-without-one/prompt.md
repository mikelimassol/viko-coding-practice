In a factory, a batch of parts goes through a row of machines. Each machine cuts every part into a number of smaller ones, so the number of parts is **multiplied** by the machine's factor. A machine with factor 0 is broken and destroys everything.

A counter at the end of the row shows how many parts come out. It has only **four digits**, so it shows the last four digits of the number.

The manager wants to know what would happen if a machine were taken out of the row.

## Your task

`start` is the number of parts that go in, and `factors` lists the factors of the machines. Return a list with one number for each machine: what the counter shows if **only that machine** is taken out.

- The counter shows 0042 for 420,042 parts. Return that as the number 42.
- If there is only one machine, nothing is left to change the number of parts without it.
