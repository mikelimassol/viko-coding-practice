A web server keeps the sessions of its users in memory, so that it doesn't have to load them from the database for every request. Memory is limited. When there is no room for another session, the one that nobody has used for the longest time has to go.

## Your task

Write the class `LruSessionCache`. `LruSessionCache(capacity)` creates an empty cache with room for `capacity` sessions.

| Method | What it does |
|---|---|
| `get(user)` | Returns the user's session, or `None` if it isn't in the cache |
| `put(user, session)` | Stores the user's session. If the user already has one, the new session replaces it. Returns the user whose session had to go to make room, or `None` if none had to |
| `end(user)` | Removes the user's session, if there is one, because the user signed out |

- Both a `get` that finds a session and every `put` count as **using** that session.
- A session only has to go when a **new user** is added to a full cache.

Every call should take the same short time, however many sessions there are.
