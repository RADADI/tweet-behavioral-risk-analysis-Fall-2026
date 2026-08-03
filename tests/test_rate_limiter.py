from src.tweet_risk_pipeline.rate_limiter import SlidingWindowRateLimiter


class FakeTime:
    def __init__(self):
        self.value = 0.0

    def clock(self):
        return self.value

    def sleep(self, seconds):
        self.value += seconds


def test_limiter_waits_after_reaching_limit():
    fake_time = FakeTime()
    limiter = SlidingWindowRateLimiter(
        requests_per_second=2,
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )

    limiter.acquire()
    limiter.acquire()
    assert fake_time.value == 0.0

    limiter.acquire()
    assert fake_time.value == 1.0
