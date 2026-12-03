"""Helpers shared by BMW's sensitivity scripts (sens_bmw_1821.py): class differences and the signals-at-a-threshold engine."""


def diff(dates, a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def signals_at(engine, col):
    """Every scored signal at one of its thresholds (BEAR or XBULL), from the engine's own SIGNALS table."""
    vals = {"deliveries_pct": (-29.0, 14.0), "fs_pbt_pct": (-31.0, 15.0), "sales_pct": (-22.0, 19.0), "pretax_margin_bp": (-1270.0, 720.0)}
    e = engine
    for k, (bear, xbull) in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(bear if col == 2 else xbull))
    old = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["auto_ebit_margin_bp"])'
    assert e.count(old) == 1
    return e.replace(old, repr(-210.0 if col == 2 else 20.0))
