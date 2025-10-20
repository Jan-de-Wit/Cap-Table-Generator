from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass
class TimerResult:
    seconds: float


def time_call(fn: Callable[[], T]) -> tuple[T, TimerResult]:
    start = time.perf_counter()
    result = fn()
    end = time.perf_counter()
    return result, TimerResult(seconds=end - start)

