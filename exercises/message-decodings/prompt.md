Two friends send each other secret messages. They replace each letter by its number: `A` is 0, `B` is 1, and so on up to `Z`, which is 25. They forgot one thing: there are no gaps between the numbers, so some messages can be read in several ways.

## Your task

`message` is a string of digits. Return **in how many ways** it can be split into numbers that all stand for a letter.

- `A` is written as `0`, so a 0 **can stand alone**.
- No number is written with a 0 in front. `05` is not `F`, but `0` and `5` can be `A` and `F`.
- The whole message has to be used. It doesn't have to make sense.
