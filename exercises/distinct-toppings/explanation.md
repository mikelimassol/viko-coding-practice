## Idea

Sort the portions, so that equal ones stand together. Then build the choices from left to right. At each place of a choice, try every topping only once, and skip further portions of the same one.

## How the code works

1. `choose(start)` first stores the choice built so far, if it isn't empty.
2. If it already has `most` portions, it stops.
3. Otherwise it tries every portion from `start` on as the next one.
4. A portion that equals the one before it, in the same loop, is skipped.
5. After the call, the portion is taken back. At the end, the choices are sorted by size and then by content.

## Why it is correct

Two portions of nuts are interchangeable. If the first one has been tried at some place, the second one would lead to the same choices. Skipping it there loses nothing. It can still be used at the next place, because there it is the first one of the loop. So every choice with one or two portions of nuts is built once.

## Complexity

- **Time:** O(c log c · p) for c choices and p portions, since the choices are sorted at the end. c can be as high as 2^p.
- **Space:** O(p) besides the result.

## Edge cases and easy mistakes

- **`position > start`,** not `position > 0`: otherwise two portions of the same topping could never be chosen together.
- **Without sorting first**, equal portions aren't next to each other, and the comparison doesn't find them.
- **The empty choice** doesn't count.
- **Store a copy** with `choice[:]`.

## Other approaches

- **Count the toppings:** for each one, decide how many portions to take, from 0 up to what there is. Nothing has to be skipped, and it is easy to see that it is right.
- **`itertools.combinations` with a set:** short, and fine for small inputs. Many equal portions create the same choice many times.
- **Size by size:** build choices of size 1, then 2, and so on. Then only the order inside each size matters.
