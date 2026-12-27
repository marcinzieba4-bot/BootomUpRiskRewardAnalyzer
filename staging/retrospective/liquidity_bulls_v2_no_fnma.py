"""Post-hoc sensitivity (2026-12-27, BULL_SELECTION_182.md 7.4): LiquidityBulls v2 and all bulls without FNMA. HINDSIGHT; a check only.

    RETRO_UNIVERSE and RETRO_FORM are set here (wide182, first7). Usage: python3 staging/retrospective/liquidity_bulls_v2_no_fnma.py OUT.json
"""
import os, sys, json, contextlib, io
os.environ["RETRO_UNIVERSE"] = "wide182"; os.environ["RETRO_FORM"] = "first7"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):
    import net_liquidity_gate as G
    import pattern_search_24 as PS
NLS, DG, RS, B, RG = G.NLS, G.DG, G.RS, G.B, G.RG
import liquidity_bulls_wide as LW
ALL = tuple(sorted(B.TICKERS)); U = tuple(t for t in ALL if t != "FNMA"); assert len(U) == 181
meas = NLS.MEAS
def eps(m, t):
    return PS.ROWS[(m, t)].get("eps_q_g") if (m, t) in PS.ROWS else None
def pick(m, u, n=10, cap=3):
    names = [t for t in DG.listed(m, u) if t in meas[m]]
    bulls = [t for t in names if meas[m][t]["FUND"] >= NLS.LABEL_CUT]
    if len(bulls) < 3:
        return NLS.bull_pick(meas[m], names, "LABEL") or {}
    sc = {t: eps(m, t) for t in bulls}
    ranked = sorted(bulls, key=lambda t: (sc[t] is None, -(sc[t] or 0), -meas[m][t]["FUND"], t))
    ch, cnt = [], {}
    for t in ranked:
        s = RG.SECTOR_OF[t]
        if cnt.get(s, 0) >= cap: continue
        ch.append(t); cnt[s] = cnt.get(s, 0) + 1
        if len(ch) == n: break
    return {t: 1 / len(ch) for t in ch}
out = {}
for lab, u in (("ALL182", ALL), ("NO_FNMA", U)):
    v2 = RS.daily(DG.cohorts({m: pick(m, u) for m in G.MONTHS}, u, 3), "FIX10")
    ab = RS.daily(G.bull_book(u), "FIX10")
    for k, r in (("v2", v2), ("allbulls", ab)):
        for g in ("ungated", "both"):
            rr = r if g == "ungated" else G.gate(r, "trend")
            for era, lo, hi in (("2008-2018", None, "2018"), ("2019-2026", "2019", None), ("2008-2026", None, None)):
                s = LW.stats(G.DAYS, rr, lo, hi)
                out[f"{lab}|{k}|{g}|{era}"] = s
json.dump(out, open(sys.argv[1], "w"), default=str)
for k, s in out.items():
    print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in s.items()} if isinstance(s, dict) else s)
