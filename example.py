"""Run: python example.py"""
from py_stagger_pool import run_pool

def work(n):
    if n == 3:
        raise ValueError("three is unlucky")
    return n * n

results = run_pool(work, [1, 2, 3, 4], workers=2, stagger=0, jitter=0)
for r in results:
    print(f"  item={r.item} ok={r.ok} value={r.value} error={r.error}")
