## Idea

An account has a small state: open or closed, and a balance. Every method first checks that the action is allowed in this state, then changes it. A lock makes sure that two threads can't change the balance at the same moment.

## How the code works

1. `is_open` and `balance` hold the state, and `lock` protects it.
2. `with self.lock:` takes the lock and always gives it back, even if an error is raised.
3. `deposit` and `withdraw` check that the account is open, then the amount, then (for a withdrawal) the balance.
4. `open` sets the balance to 0, so an account that is opened again starts empty.

## Why it is correct

`balance += amount` is really three steps: read, add, write. If two threads both read before either writes, one deposit is lost. With the lock, only one thread can be between the check and the change, so the balance that was checked is the one that is changed.

## Complexity

- **Time:** O(1) for every method, apart from waiting for the lock.
- **Space:** O(1).

## Edge cases and easy mistakes

- **The order of the checks** decides which error is raised, for example for a deposit of a negative amount to a closed account.
- **Withdrawing everything** is allowed, so the check is `amount > balance`.
- **An amount of 0** is refused.
- In this solution, `open` and `close` **don't take the lock**. Closing an account during a deposit is then possible. Using `with self.lock` there as well would be safer.

## Other approaches

- **A property or helper for the open check** avoids repeating it in every method.
- **An `RLock`** is needed if one locked method calls another. A plain `Lock` would wait for itself forever.
- **Storing all the transactions** and adding them up gives a history and easier checks, at the cost of slower balances.
