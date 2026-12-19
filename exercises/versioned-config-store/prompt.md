After an outage, engineers want to know how a service was configured at the moment it failed. So the settings are kept in a store that never forgets: it can tell what any setting was at any time in the past.

## Your task

Write the class `VersionedConfigStore`. It starts empty.

| Method | What it does |
|---|---|
| `set(key, value, time)` | Gives the setting `key` a new value from second `time` on |
| `delete(key, time)` | Removes the setting from second `time` on. A setting that does not exist is left as it is |
| `get(key, time)` | Returns the value that the setting had at second `time`, or `None` if it did not exist then |

- Changes arrive in order: the time of a `set` or `delete` is **never earlier** than that of the change before it, whatever their keys.
- Several changes may have the **same time**. Then the last one counts.
- `get` may ask for any time, in any order, and changes nothing. For a time after the last change, the latest value still holds.
- A deleted setting can be set again, and its older values can still be looked up.
