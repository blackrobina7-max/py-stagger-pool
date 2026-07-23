# -*- coding: utf-8 -*-
"""stagger-pool — run many tasks concurrently, but politely.

A thin wrapper over ``ThreadPoolExecutor`` that adds the two things you usually
bolt on by hand when hitting an external service from a pool of workers:

* a **concurrency cap** (never more than N in flight), and
* a **staggered, jittered start** so the workers don't all fire in the same
  millisecond and trip rate limits.

    from py_stagger_pool import run_pool

    results = run_pool(fetch, urls, workers=3, stagger=0.5, jitter=0.3)

Each result keeps the item's original order. Failures are captured, not raised,
so one bad item doesn't sink the batch.
"""
from __future__ import annotations

import random
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Sequence

__all__ = ["run_pool", "Result"]


@dataclass
class Result:
    index: int
    item: Any
    value: Any = None
    error: BaseException | None = None

    @property
    def ok(self) -> bool:
        return self.error is None


def run_pool(func: Callable[[Any], Any], items: Iterable[Any], *,
             workers: int = 4, stagger: float = 0.0, jitter: float = 0.0,
             sleep: Callable[[float], None] = time.sleep,
             rng: random.Random | None = None) -> list[Result]:
    """Apply ``func`` to each item across ``workers`` threads.

    Worker *i* waits ``i*stagger (+ jitter)`` seconds before its first call, so
    starts are spread out. Results come back in the original item order; a task
    that raises is captured in ``Result.error`` rather than propagated.
    """
    seq: Sequence[Any] = list(items)
    r = rng or random
    results: list[Result] = [Result(i, it) for i, it in enumerate(seq)]

    def work(idx: int) -> None:
        delay = (idx % max(1, workers)) * stagger + (r.random() * jitter if jitter else 0.0)
        if delay:
            sleep(delay)
        try:
            results[idx].value = func(seq[idx])
        except BaseException as e:  # noqa: BLE001
            results[idx].error = e

    if seq:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            list(ex.map(work, range(len(seq))))
    return results
