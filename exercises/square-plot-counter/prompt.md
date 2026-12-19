A farmer marks out plots of land with posts. A plot is always a **square**, with a post on each corner, and its sides run exactly from north to south and from east to west. The farmer keeps putting posts in and pulling them out again, and often asks how many plots there are at a certain place.

## Your task

Write the class `SquarePlotCounter`. At first, there are no posts in the field.

| Method | What it does |
|---|---|
| `add_post(x, y)` | Puts a post in at `(x, y)`. If there is one already, nothing changes |
| `remove_post(x, y)` | Pulls out the post at `(x, y)`. If there is none, nothing changes |
| `count_plots(x, y)` | Returns the number of plots that have **a corner at `(x, y)`**, as if there was a post |

- For `count_plots`, it doesn't matter whether there really is a post at `(x, y)`. The **other three corners** need one.
- Plots may overlap, and a plot may have more posts inside it or on its sides. Every plot counts.
- A plot has sides of at least 1.
