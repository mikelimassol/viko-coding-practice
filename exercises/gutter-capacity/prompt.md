After heavy rain, water stays behind in the low parts of an uneven roof. Seen from the side, the roof is a row of sections, each one metre wide, with its own height. The owner wants to know how much water the roof has to carry, and where to put a depth sensor.

## Your task

Given the `heights` of the sections from left to right, return `[total, section]` for a roof that is completely full:

- `total` is the **depth of the water added up over all sections**;
- `section` is the position, counted from 0, of the section with the **deepest water**. If several are equally deep, it is the first of them. If no water stays on the roof, it is `None`.

Water runs off at both ends of the roof, and it never flows through a section.
