"""Use the existing BlackRock engine with unavailable quarterly signal values.

Render the adjusted text only for the GAAP filing cohorts. Earlier frozen
models continue to use their original engine bytes.
"""


def render_gaap_engine(engine):
    substitutions = {
        'float(LATEST["ca_pct"])': 'LATEST["ca_pct"]',
        'float(LATEST["fee_pct"])': 'LATEST["fee_pct"]',
        'f"BASE floor (vs {s[6]:+.0f} now)"': 'f"BASE floor (vs {_now(s[6], \'\')} now)"',
        'f"assets under management ${L[\'ca_b\']:,.1f}B {L[\'ca_pct\']:+.1f}%; advisory and administration fees ${L[\'fee_b\']:.3f}B {L[\'fee_pct\']:+.1f}%;")': (
            'f"assets under management YoY {_now(L[\'ca_pct\'], \'%\')}, advisory and administration fees YoY {_now(L[\'fee_pct\'], \'%\')}.")'
        ),
        '_now(bv - cv, u)': '_now(bv - cv if cv is not None else None, u)',
        "  the bear case needs assets under management ({L['ca_pct']:+.1f}% YoY now) shrinking further\n"
        "  and advisory fees ({L['fee_pct']:+.1f}% YoY) falling with them. {KEY_TRIGGER_TAIL}": (
            "  Bear scenario drivers include lower client assets and weaker advisory fees.\n"
            "  Latest AUM growth is {_now(L['ca_pct'], '%')} YoY and advisory fee growth is {_now(L['fee_pct'], '%')} YoY."
        ),
        '{sval-sig[6]:>+9.1f}': "{_now(sval - sig[6] if sig[6] is not None else None, ''):>9}",
        "print(f\"  (2) Client assets — ${L['ca_b']:,.1f}B at the end of {L['quarter']} ({L['ca_pct']:+.1f}% YoY): asset-based revenue follows them\")": (
            "print(f\"  (2) Client assets — {_now(L['ca_pct'], '%')} YoY in {L['quarter']}: asset-based revenue follows them\")"
        ),
        'print("═" * W)\n\nprint(f"\\n  SEGMENT REVENUE BRIDGE': (
            'print("═" * W)\nprint(f"  {METHODOLOGY}")\n\nprint(f"\\n  SEGMENT REVENUE BRIDGE'
        ),
    }
    for before, after in substitutions.items():
        if engine.count(before) != 1:
            raise ValueError(f'BlackRock engine changed at GAAP-only text boundary {before!r}')
        engine = engine.replace(before, after)
    return engine
