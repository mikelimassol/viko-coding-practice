# Instructions

In a word search puzzle, you find specific words hidden in a rectangular grid of letters.

For example:

```text
jefblpepre
camdcimgtc
oivokprjsm
pbwasqroua
rixilelhrs
wolcqlirpc
screeaumgr
alxhpburyi
jalaycalmp
clojurermt
```

There are several programming languages hidden in the above square.

Words can be hidden in all kinds of directions: left-to-right, right-to-left, vertical and diagonal.

Given a puzzle and a list of words return the location of the first and last letter of each word.

## What the tests expect

- `search` returns the `Point` of the first letter and the `Point` of the last one, or `None` when the word is not there.
- Points are compared with `==`, so keep `Point.__eq__` working. `x` is the column and `y` the row, both from 0.
