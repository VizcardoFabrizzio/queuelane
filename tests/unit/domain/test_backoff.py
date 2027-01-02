"""backoff calculation tests"""

import pytest

from queuelane.domain.backoff import calculate_backoff

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("attempts", "expected"),
    [(1, 5.0), (2, 10.0), (3, 20.0), (4, 40.0), (5, 80.0)],
)
def test_backoff_doubles_each_attempt(attempts: int, expected: float) -> None:
    assert calculate_backoff(attempts, jitter=lambda _low, _high: 0.0) == expected


def test_backoff_caps_exponential_delay() -> None:
    assert calculate_backoff(20, jitter=lambda _low, _high: 0.0) == 300.0


def test_backoff_adds_jitter_after_the_cap() -> None:
    assert calculate_backoff(20, jitter=lambda _low, _high: 4.5) == 304.5


def test_backoff_uses_custom_base_and_jitter_range() -> None:
    calls: list[tuple[float, float]] = []

    def jitter(low: float, high: float) -> float:
        calls.append((low, high))
        return 2.5

    assert calculate_backoff(2, base_seconds=7, jitter=jitter) == 16.5
    assert calls == [(0.0, 7.0)]


@pytest.mark.parametrize(
    ("attempts", "base_seconds", "max_seconds"),
    [(0, 5, 300), (1, 0, 300), (1, 5, 0)],
)
def test_backoff_rejects_invalid_arguments(
    attempts: int,
    base_seconds: int,
    max_seconds: int,
) -> None:
    def jitter(_low: float, _high: float) -> float:
        return 0.0

    with pytest.raises(ValueError):
        calculate_backoff(
            attempts,
            base_seconds=base_seconds,
            max_seconds=max_seconds,
            jitter=jitter,
        )
