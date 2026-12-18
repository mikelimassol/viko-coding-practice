"""Limit how often one key, such as an email, may fail a request."""

import math
import time
from collections import deque
from collections.abc import Callable
from threading import Lock

from exceptions import RateLimitedError


class SlidingWindowLimiter:
    """Allow at most ``limit`` counted requests per key in any ``window`` seconds.

    A request reserves a slot before its slow work and gives it back if it turns out
    not to count, so a burst of parallel requests cannot overshoot the limit. State
    lives in this process only, which suits the single app container. Routes run in
    worker threads, so a lock guards it.
    """

    def __init__(
        self,
        *,
        limit: int,
        window: float,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        """Set the limit.

        Args:
            limit: Requests allowed per key in one window.
            window: Length of the window in seconds.
            clock: Returns the current time in seconds; tests pass a fake.
        """
        self._limit = limit
        self._window = window
        self._clock = clock
        self._requests: dict[str, deque[float]] = {}
        self._last_sweep = -math.inf
        self._lock = Lock()

    def acquire(self, key: str) -> float:
        """Reserve a slot for a key, or refuse it if the key is over the limit.

        Args:
            key: Who is making the request, such as "ada@example.com".

        Returns:
            The reservation, to pass to ``release`` if the request does not count.

        Raises:
            RateLimitedError: If the key already holds ``limit`` slots in the window;
                refused requests take no slot.
        """
        now = self._clock()
        with self._lock:
            self._sweep(now=now)
            requests = self._requests.setdefault(key, deque())
            while requests and requests[0] <= now - self._window:
                requests.popleft()
            if len(requests) >= self._limit:
                raise RateLimitedError(
                    retry_after=max(
                        1,
                        math.ceil(requests[0] + self._window - now),
                    )
                )
            requests.append(now)
            return now

    def release(
        self,
        key: str,
        reservation: float,
    ) -> None:
        """Give back a slot for a request that does not count.

        Args:
            key: The key the slot was reserved for.
            reservation: What ``acquire`` returned.
        """
        with self._lock:
            requests = self._requests.get(key)
            if requests is not None and reservation in requests:
                requests.remove(reservation)

    def _sweep(self, *, now: float) -> None:
        """Forget keys with no slots in the window, at most once per window.

        Call with the lock held.

        Args:
            now: The current time in seconds.
        """
        if now - self._last_sweep < self._window:
            return
        self._last_sweep = now
        self._requests = {
            key: requests
            for key, requests in self._requests.items()
            if requests and requests[-1] > now - self._window
        }
