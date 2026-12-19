A perfume maker blends essences. Every essence has the same **notes**, such as lemon, rose and cedar, each with its own strength. In a blend, the strongest one wins: each note is **as strong as in the essence that has the most of it**.

For example, `[2, 5, 1]` and `[4, 1, 3]` together give `[4, 5, 3]`.

## Your task

`essences` lists the strengths of the notes in each essence, and `spec` the strengths that a customer wants. You may blend as many of the essences as you like. **No note may become stronger** than in the spec, because nothing can make it weaker again.

Bring **as many notes as possible** to exactly the strength in the spec. Return the positions of the notes that **stay too weak**, from low to high.

- Positions start at 0. If the blend matches the whole spec, return an empty list.
- If no essence can be used, all the notes stay too weak.
