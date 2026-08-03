"""Thread-safe sliding-window request rate limiter."""

from __future__ import annotations

import threading
import time
from collections import deque
from collections.abc import Callable


class SlidingWindowRateLimiter:
    """Limit request starts within a rolling one-second window."""

    def __init__(
        self,
        requests_per_second: int,
        clock: Callable[[], float] = time.monotonic,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        if requests_per_second < 1:
            raise ValueError("requests_per_second must be at least 1")

        self._limit = requests_per_second
        self._clock = clock
        self._sleeper = sleeper
        self._timestamps: deque[float] = deque()
        self._lock = threading.Lock()

    def acquire(self) -> None:
        """Wait until a new request is permitted, then reserve its timestamp."""
        while True:
            with self._lock:
                now = self._clock()
                self._remove_expired(now)

                if len(self._timestamps) < self._limit:
                    self._timestamps.append(now)
                    return

                wait_seconds = max(0.0, 1.0 - (now - self._timestamps[0]))

            self._sleeper(wait_seconds)

    def _remove_expired(self, now: float) -> None:
        while self._timestamps and now - self._timestamps[0] >= 1.0:
            self._timestamps.popleft()
