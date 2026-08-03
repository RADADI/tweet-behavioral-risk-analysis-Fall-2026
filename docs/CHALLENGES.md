# Challenge and Resolution

## Challenge: strict throughput control across model calls

A simple approach is to sleep for `1 / rate` seconds after every call. That works
under ideal conditions, but model latency, retries, and concurrent execution can
produce uneven request timing.

I implemented a sliding-window rate limiter. It tracks the timestamps of recently
started requests and permits a new request only when fewer than the configured
limit remain inside the last second. The limiter is covered by unit tests with a
fake clock so the tests run quickly and deterministically.

For a distributed production deployment, an in-memory limiter is not sufficient
because each Lambda container has its own memory. I would move the token state to
DynamoDB or place requests behind a queue with controlled consumers.
