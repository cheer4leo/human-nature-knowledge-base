#!/usr/bin/env python3
from __future__ import annotations


def simulate(limit_per_minute: int, refill_window_seconds: int, requests_per_second: int, duration_seconds: int):
    refill_tokens = max(1, limit_per_minute // (60 // refill_window_seconds))
    tokens = limit_per_minute
    last_refill = 0

    allowed = 0
    blocked = 0

    for t in range(duration_seconds):
        elapsed = t - last_refill
        if elapsed >= refill_window_seconds:
            windows = elapsed // refill_window_seconds
            tokens = min(limit_per_minute, tokens + windows * refill_tokens)
            last_refill += windows * refill_window_seconds

        for _ in range(requests_per_second):
            if tokens > 0:
                tokens -= 1
                allowed += 1
            else:
                blocked += 1

    return allowed, blocked


def main() -> None:
    # 10x burst over anonymous baseline: 600 requests/min equivalent.
    allowed, blocked = simulate(
        limit_per_minute=60,
        refill_window_seconds=10,
        requests_per_second=10,
        duration_seconds=60,
    )

    if blocked <= 0:
        raise SystemExit("Expected blocked requests under 10x burst, got none")
    if allowed <= 0:
        raise SystemExit("Expected some allowed requests, got none")

    print(f"OK: rate-limit simulation passed (allowed={allowed}, blocked={blocked})")


if __name__ == "__main__":
    main()
