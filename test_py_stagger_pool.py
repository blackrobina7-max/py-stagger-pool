from py_stagger_pool import run_pool

def test_maps_and_keeps_order():
    res = run_pool(lambda x: x * 2, [1, 2, 3], workers=2, sleep=lambda d: None)
    assert [r.value for r in res] == [2, 4, 6]
    assert [r.index for r in res] == [0, 1, 2]

def test_captures_errors():
    def f(x):
        if x == 2: raise ValueError("boom")
        return x
    res = run_pool(f, [1, 2, 3], workers=3, sleep=lambda d: None)
    assert res[1].ok is False and isinstance(res[1].error, ValueError)
    assert res[0].ok and res[2].ok

def test_empty():
    assert run_pool(lambda x: x, [], workers=2) == []

def test_stagger_delay_computed():
    slept = []
    run_pool(lambda x: x, [0, 1, 2], workers=3, stagger=2, sleep=slept.append)
    assert max(slept) >= 2   # later workers waited
