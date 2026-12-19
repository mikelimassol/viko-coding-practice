Archaeologists study the clay tablets of different peoples. Each people counted in its own way: some in tens, as we do, some in twenties, and some in sixties. The numbers on the tablets can be thousands of digits long, so each one is stored as a linked list with one digit per node.

## Your task

`first` and `second` are the first nodes of two numbers, written in the same `base`. Return the first node of their **sum**, written in the same way.

- The **lowest digit comes first**. The first node counts ones, the second one counts `base`, the third one `base * base`, and so on.
- A digit is a whole number, so in base 60, a single node can hold 59.
- The sum has no zeros at its high end. The number 0 is one node with a 0.
