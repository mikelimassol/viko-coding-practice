A jeweller has a long string of beads and wants to cut it into pieces for bracelets. A piece only looks good if its colours are **the same from left to right as from right to left**. Very short pieces are of no use.

## Your task

`beads` has one letter for the colour of each bead. Return **every way to cut the whole string** into pieces that look the same from both sides and have **at least `shortest` beads** each.

- Every bead belongs to a piece, and the order of the beads can't be changed.
- Not cutting at all is fine too, if the whole string is such a piece.
- Write each way as a list of the pieces from left to right. Sort the ways like Python sorts lists of strings.
- If there is no way, return an empty list.
