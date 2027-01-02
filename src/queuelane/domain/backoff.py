"""retry backoff calculation with injectable jitter"""

import random
from collections.abc import Callable

Jitter = Callable[[float, float], float]


def calculate_backoff(
    attempts: int,
    *,
    base_seconds: int = 5,
    max_seconds: int = 300,
    jitter: Jitter = random.uniform,
) -> float:
    """return exponential backoff with jitter for a failed attempt"""

    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    if base_seconds <= 0:
        raise ValueError("base_seconds must be positive")
    if max_seconds <= 0:
        raise ValueError("max_seconds must be positive")

    delay = min(base_seconds * 2 ** (attempts - 1), max_seconds)
    return float(delay) + jitter(0.0, float(base_seconds))
