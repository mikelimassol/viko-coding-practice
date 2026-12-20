## Idea

Forth works with a stack: numbers go on top, and words take their inputs from the top. Evaluating is one loop over the words. User definitions are stored as lists of simpler words, and replace the word when it is used.

## How the code works

1. Lines that start with `:` are definitions. The name is stored in lower case, and may not be a number.
2. Each word of a definition is **replaced at once** by its own current definition, if it has one.
3. The last line is split into words, and the loop takes them from the front.
4. A number is pushed. A defined word puts its definition in front of the remaining input. A built-in word works on the stack.
5. Reading from a stack that is too small raises an `IndexError`, which is turned into a `StackUnderflowError`.

## Why it is correct

The stack always holds exactly the state that the language describes, because each built-in does what its definition says. Expanding definitions when they are made is what gives the right meaning: a later change to `foo` must not affect a word that was defined with the old `foo`.

Defined words are looked up before the built-ins, so a user can redefine even `+` or `dup`.

## Complexity

- **Time:** each step takes O(w) for w words of input, because `pop(0)` and adding in front move the whole list. For the short programs here that doesn't matter.
- **Space:** O(w + s) for the input and a stack of s numbers. Definitions built on definitions can grow exponentially, because they are fully expanded.

## Edge cases and easy mistakes

- **Order for `-` and `/`:** the top of the stack is the **second** operand. `-stack.pop() + stack.pop()` gives `a - b`.
- **Division cuts off towards zero**, while Python's `//` rounds down, so `int(a / b)` is used. For very large numbers the float in between loses digits, and whole-number division of the absolute values would be safer.
- Words ignore upper and lower case.
- Division by zero needs its own error, and an unknown word gives `undefined operation`.

## Other approaches

- **A dictionary of functions** for the built-ins replaces the long `elif` chain, and makes new words easy to add. This is the better design for a larger interpreter.
- **A `deque`** for the input makes taking from and adding to the front fast.
- **Expand definitions when they are used:** saves memory, but then the old meaning has to be kept in another way.
