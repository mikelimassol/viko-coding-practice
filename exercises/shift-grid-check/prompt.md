A hospital plans one day in a grid. Each **row** is a ward, each **column** is an hour, and each square holds the name of the nurse who works in that ward in that hour. An empty string is a shift that nobody has taken yet.

The grid is also divided into **zones**: blocks of `height` wards by `width` hours, side by side, starting from the top left corner.

## The rules

Nobody may be

- more than once in the same **ward**,
- more than once in the same **hour**, or
- more than once in the same **zone**.

## Your task

Return the **names of everyone who breaks a rule**, in alphabetical order and each name once. If the plan is fine, return an empty list.

- Empty shifts never break a rule.
- The number of wards and the number of hours may be different.
