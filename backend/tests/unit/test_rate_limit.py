"""Sliding-window rate limiting, with a fake clock."""

import pytest

from exceptions import RateLimitedError
from services.rate_limit import SlidingWindowLimiter
from tests.helpers import FakeClock


def _limiter(clock: FakeClock) -> SlidingWindowLimiter:
    """Allow two counted requests a minute per key.

    Args:
        clock: The clock the limiter reads.

    Returns:
        The limiter.
    """
    return SlidingWindowLimiter(
        limit=2,
        window=60,
        clock=clock,
    )


def test_refuses_once_the_limit_is_reached_and_says_how_long_to_wait() -> None:
    clock = FakeClock()
    limiter = _limiter(clock=clock)
    limiter.acquire(key="a")
    clock.now += 10
    limiter.acquire(key="a")
    with pytest.raises(expected_exception=RateLimitedError) as caught:
        limiter.acquire(key="a")
    # The first request leaves the window 50 seconds from now.
    assert caught.value.retry_after == 50


def test_released_slots_do_not_count() -> None:
    limiter = _limiter(clock=FakeClock())
    for _ in range(5):
        limiter.release(
            key="a",
            reservation=limiter.acquire(key="a"),
        )
    limiter.acquire(key="a")
    limiter.acquire(key="a")


def test_slots_held_in_parallel_count_before_they_finish() -> None:
    limiter = _limiter(clock=FakeClock())
    limiter.acquire(key="a")
    limiter.acquire(key="a")
    with pytest.raises(expected_exception=RateLimitedError):
        limiter.acquire(key="a")


def test_refused_requests_are_not_counted() -> None:
    clock = FakeClock()
    limiter = _limiter(clock=clock)
    limiter.acquire(key="a")
    limiter.acquire(key="a")
    for _ in range(5):
        with pytest.raises(expected_exception=RateLimitedError):
            limiter.acquire(key="a")
    clock.now += 60
    limiter.acquire(key="a")
    limiter.acquire(key="a")


def test_keys_are_limited_separately() -> None:
    limiter = _limiter(clock=FakeClock())
    limiter.acquire(key="a")
    limiter.acquire(key="a")
    limiter.acquire(key="b")


def test_idle_keys_are_forgotten_once_a_window_passes() -> None:
    clock = FakeClock()
    limiter = _limiter(clock=clock)
    limiter.acquire(key="a")
    clock.now += 60
    limiter.acquire(key="b")
    assert list(limiter._requests) == ["b"]
