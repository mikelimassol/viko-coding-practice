A railway sends signals with a row of lamps. Each signal is sent as a number: written in **binary**, with one digit for each lamp, a 1 is a lamp that is on and a 0 is a lamp that is off. One day, a worker hangs up the whole row **the wrong way round**, so that the first lamp is the last one now.

## Your task

`signals` holds the numbers that were sent, and `lamps` is the number of lamps in the row. Return a list with the numbers that the train drivers **see now**, which means with the lamps in the opposite order.

- Every signal uses **all the lamps**. With 4 lamps, the number 1 is sent as `0001`, and the zeros at the front count.
