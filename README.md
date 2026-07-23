# py-stagger-pool

Run many tasks concurrently, **but politely**. A thin wrapper over `ThreadPoolExecutor` that adds the two things you usually bolt on by hand when hitting an external service from a pool of workers:

- a **concurrency cap** (never more than N in flight), and
- a **staggered, jittered start** so workers don't all fire in the same millisecond and trip rate limits.

## Usage

```python
from py_stagger_pool import run_pool

results = run_pool(fetch, urls, workers=3, stagger=0.5, jitter=0.3)

for r in results:                 # original item order preserved
    if r.ok:  use(r.value)
    else:     log(r.item, r.error)
```

Failures are **captured** in `Result.error`, not raised — one bad item doesn't sink the batch. `sleep` and `rng` are injectable for deterministic tests.

## License
MIT — see [LICENSE](LICENSE).
