import time
from collections import defaultdict
from threading import Lock
from fastapi import Request, HTTPException, status

# In-memory store: IP -> list of timestamps
_request_records = defaultdict(list)
_lock = Lock()

RATE_LIMIT_PER_MINUTE = 30
WINDOW_SECONDS = 60.0


def check_rate_limit(request: Request, max_requests: int = RATE_LIMIT_PER_MINUTE) -> None:
    """Simple in-memory sliding window rate limiter per client IP."""
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        client_ip = forwarded.split(",")[0].strip()
    elif request.client and request.client.host:
        client_ip = request.client.host
    else:
        client_ip = "127.0.0.1"

    now = time.time()
    cutoff = now - WINDOW_SECONDS

    with _lock:
        timestamps = _request_records[client_ip]
        # Prune timestamps older than window
        valid_timestamps = [ts for ts in timestamps if ts > cutoff]

        if len(valid_timestamps) >= max_requests:
            _request_records[client_ip] = valid_timestamps
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Maximum 30 requests per minute allowed.",
            )

        valid_timestamps.append(now)
        _request_records[client_ip] = valid_timestamps


def reset_rate_limits_for_tests() -> None:
    with _lock:
        _request_records.clear()
