A sports hall has let its customers book whatever they wanted, without checking whether the hall was free. Now some of the bookings have to be cancelled, but as few as possible.

## Your task

Each booking `[start, end]` takes the hall from minute `start` to minute `end`. After each booking, the hall has to be cleaned for `cleaning` minutes before the **next booking** can start. Return the **lowest number of bookings to cancel** so that all others can take place.

- A booking can start in the very minute in which the cleaning is done.
- The bookings are in no particular order, and there may be several for the same time.
- Bookings can't be moved or shortened.
