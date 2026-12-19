# Introduction

Bessie the cow has wandered onto an alien spaceship.
Guess the secret door code to bring her home before the ship blasts off.

# Instructions

Implement the logic for a word-guessing game.

A player tries to solve a secret word by guessing individual letters.
They win if they reveal all the letters in the secret word.
They lose if they make ten incorrect guesses before revealing the word.

# Instructions append

## Enum

This exercise expects you to use an [Enum][enum] to track the game state.
For more about enumerations, see the [Basic Tutorial][basic-tutorial] in the Python documentation.


## Customizing and Raising Exceptions

Sometimes it is necessary to both [customize] and [`raise`][raise-tutorial] exceptions in your code.
When you do this, you should always include a **meaningful error message** to indicate what the source of the error is.
This makes your code more readable and helps significantly with debugging.

Custom exceptions can be created through new exception classes (see [`classes`][classes]) for more detail.) that are typically subclasses of [`Exception`][exception].

For situations where you know the error source will be a derivative of a certain exception type, you can choose to inherit from one of the [`built in error types`][builtin-exceptions] under the _Exception_ class.
When raising the error, you should still include a meaningful message.

This particular exercise requires that you create a _custom exception_ to be [raised][raise-statement]/"thrown" when the game has ended but the player tries to continue playing.
The tests will only pass if you customize appropriate exceptions, `raise` those exceptions, and include appropriate error messages.
Check the test file carefully for the expected message.

To customize a `built-in exception`, create a `class` that inherits from that exception.
When raising the custom exception with a message, write the message as an argument to the `exception` type:

```python
# subclassing the built-in RuntimeError to create GameOverError
class GameOverError(RuntimeError):
    """Exception raised when you try to guess but the game is over.

    message: explanation of the error.

    """


# raising a GameOverError
raise GameOverError("You cannot guess after the game is over.")
```

[builtin-exceptions]: https://docs.python.org/3/library/exceptions.html#base-classes
[basic-tutorial]: https://docs.python.org/3/howto/enum.html#enum-basic-tutorial
[classes]: https://docs.python.org/3/tutorial/classes.html#tut-classes
[customize]: https://docs.python.org/3/tutorial/errors.html#user-defined-exceptions
[enum]: https://docs.python.org/3/library/enum.html
[exception]: https://docs.python.org/3/library/exceptions.html#Exception
[raise-tutorial]: https://docs.python.org/3/tutorial/errors.html#raising-exceptions
[raise-statement]: https://docs.python.org/3/reference/simple_stmts.html#the-raise-statement

## What the tests expect

- `remaining_guesses` starts at 9. A wrong letter costs one, and so does a letter that was already guessed.
- A wrong guess with none remaining loses the game, and `remaining_guesses` stays at 0.
- `get_masked_word()` shows `_` for each letter still to be guessed.
- A guess after the end raises `GameOverError("You cannot guess after the game is over.")`.
