#!/usr/bin/env python3
"""Extend retro/facts/BNY.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_bny.py: each figure from its own row by label (the row is kept), every rate computed, every quoted
sentence asserted present in its own filing, a verbatim checklist written. Only filings accepted on or before 2013-12-31 are read.
Run (the downloads, CIK 1390777):

    edgar.py index 1390777 <dir>/bny
    edgar.py fetch 1390777 <dir>/bny --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A

    python3 -I retro/generators/bny/gen_bny_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/BNY.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bny_2010.json

--facts-in is the 2008-2009 sheet gen_bny.py writes (default: retro/facts/BNY.json, which must then hold 2008-2009 only). A year or a
figure no 2010-2013 filing reports keeps the last earlier vintage's figure and source.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))       # retro/generators/bny -> the repository
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True, help="folder holding bny/ as edgar.py wrote it; keep it outside the repo")
_ap.add_argument("--facts-in", help="the 2008-2009 fact sheet to extend (default retro/facts/BNY.json)")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/BNY.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_bny_2010.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
START, CUT = "2010-01-01", "2013-12-31"
CIK = 1390777
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "bny", "allrows.json")))}
chart = retro_tool.chart("BNY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
TDAYS = sorted(PX)
CHECK = {}          # verbatim checklist: file -> strings
TEXT = {}
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "BNY.json"), encoding="utf-8"))
assert max(p["published"] for p in old["prints"]) < START, "--facts-in must hold 2008-2009 only"
f = copy.deepcopy(old)
PREV = old["history_vintages"][-1]
assert PREV["fy_label"] == "FY08"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def doc(acc, prefix):
    for sub in ("tenk", "tenq", "eightk"):
        d = os.path.join(SP, "bny", sub, acc)
        if os.path.isdir(d):
            hits = [x for x in os.listdir(d) if x.startswith(prefix) and x.endswith(".rows.txt")]
            assert len(hits) == 1, (acc, prefix, hits)
            return os.path.join(d, hits[0])
    raise AssertionError(acc)


def lines(path):
    if path not in TEXT:
        with open(path, encoding="utf-8", errors="replace") as fh:
            TEXT[path] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[path]


def quote(path, s):
    """Assert a sentence or fragment is in its filing, word for word; add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(path))), (path, s[:120])
    CHECK.setdefault(path, []).append(s)
    return s


def numbers(rest):
    """The numbers of a row after its label; dashes are zero, footnote marks and percent signs are dropped."""
    out = []
    for t in rest.split("|"):
        t = t.strip().replace("$", "").replace("*", "").replace(" ", "").rstrip("%")
        if t in ("—", "-", "–", "--"):
            out.append(0.0)
        elif re.fullmatch(r"\(?(\d[\d,]*\.?\d*|\.\d+)\)?", t):
            v = float(t.strip("()").replace(",", ""))
            out.append(-v if t.startswith("(") else v)
    return out


def row(path, label, n, start=0, stop=None, exact=True):
    """The first line in [start, stop) that starts with `label` (a regex) followed by exactly `n` numbers (at least, if not exact)."""
    L = lines(path)
    rx = re.compile(r"(?:%s)(?=\s*\|)" % label, re.I)
    for i in range(start, len(L) if stop is None else stop):
        m = rx.match(L[i])
        if m:
            v = numbers(L[i][m.end():])
            if (len(v) == n) if exact else (len(v) >= n):
                CHECK.setdefault(path, []).append(L[i])
                return L[i], v[:n]
    raise AssertionError((path, label, n, start, stop))


def first(path, pattern, start=0):
    rx = re.compile(pattern, re.I)
    for i, x in enumerate(lines(path)):
        if i >= start and rx.search(x):
            return i
    raise AssertionError((path, pattern))


def published(acc):
    """Publication date from EDGAR's acceptance time (UTC -> ET); after the 16:00 ET close, the next trading day."""
    t = dt.datetime.fromisoformat(FILINGS[acc][1].replace("Z", "+00:00")).astimezone(ET)
    d, hm = t.date().isoformat(), t.strftime("%H:%M")
    assert START <= d <= CUT, acc
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    if hm < "09:30":
        return min(x for x in TDAYS if x >= d), f"accepted {d} {hm} ET (before the open)"
    return d, f"accepted {d} {hm} ET (during market hours)"


SRC = {}


def source(i, acc, path, title, supports):
    p, filed = published(acc)
    assert f"BNY{i}" not in f["sources"] and f"BNY{i}" not in SRC
    fn = os.path.basename(path).split("__", 1)[1].replace(".rows.txt", ".htm")
    SRC[f"BNY{i}"] = dict(published=p, filed=filed, title=title, url=f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{fn}",
                          supports=supports)
    return f"BNY{i}"


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
SN = lambda s: int(s[3:])
BNYM = "The Bank of New York Mellon Corporation"

# ── filings ─────────────────────────────────────────────────────────────────────
K = {2009: "0001193125-10-042948", 2010: "0001193125-11-049932", 2011: "0001193125-12-085349", 2012: "0001193125-13-084562"}
F = {y: doc(a, "EX-13.1__") for y, a in K.items()}
F10K = {y: doc(a, "10-K__") for y, a in K.items()}
REL = {"Q4 2009": "0001193125-10-008502", "Q1 2010": "0001193125-10-087207", "Q2 2010": "0001193125-10-161360",
       "Q3 2010": "0001193125-10-231357", "Q4 2010": "0001193125-11-009771", "Q1 2011": "0001193125-11-101598",
       "Q2 2011": "0001193125-11-190676", "Q3 2011": "0001193125-11-274326", "Q4 2011": "0001193125-12-014663",
       "Q1 2012": "0001193125-12-167153", "Q2 2012": "0001193125-12-305277", "Q3 2012": "0001193125-12-425261",
       "Q4 2012": "0001193125-13-013834", "Q1 2013": "0001193125-13-157750", "Q2 2013": "0001193125-13-292320",
       "Q3 2013": "0001193125-13-400533"}
AGAIN = {"Q4 2010": "0001193125-11-013766", "Q2 2011": "0001193125-11-193152", "Q4 2011": "0001193125-12-054793",
         "Q3 2012": "0001193125-12-426743", "Q2 2013": "0001193125-13-301592"}      # the same releases filed a second time
TENQ = {"Q1 2010": "0001193125-10-112944", "Q2 2010": "0001193125-10-181371", "Q3 2010": "0001193125-10-252141",
        "Q1 2011": "0001193125-11-132389", "Q2 2011": "0001193125-11-214307", "Q3 2011": "0001193125-11-302242",
        "Q1 2012": "0001193125-12-222178", "Q2 2012": "0001193125-12-344134", "Q3 2012": "0001193125-12-460557",
        "Q1 2013": "0001445305-13-001220", "Q2 2013": "0001445305-13-002040", "Q3 2013": "0001445305-13-002897"}
FREL = {q: doc(a, "EX-99.1__") for q, a in REL.items()}
FTENQ = {q: doc(a, "10-Q__") for q, a in TENQ.items()}
EV = {"gis": ("0001193125-10-020743", "8-K__"), "bhf": ("0001193125-10-052649", "8-K__"), "forward": ("0001193125-10-133999", "8-K__"),
      "div11": ("0001193125-11-073856", "8-K__"), "sos": ("0001193125-11-194786", "EX-99.1__"), "jobs": ("0001193125-11-217937", "8-K__"),
      "doj": (TENQ["Q3 2011"], "10-Q__"), "plan12": (TENQ["Q1 2012"], "10-Q__"), "sigma": ("0001193125-12-295644", "8-K__"),
      "tax": ("0001193125-13-050250", "8-K__"), "plan13": ("0001193125-13-107597", "8-K__"), "div13": ("0001193125-13-147685", "8-K__")}
FEV = {k: doc(a, p) for k, (a, p) in EV.items()}
EVT = {"gis": ("8-K (Items 1.01 and 8.01): agreement to acquire a servicing business", "the stock purchase agreement of 2010-02-02 for $2.31 billion"),
       "bhf": ("8-K (Item 8.01): agreement to acquire BHF Asset Servicing GmbH", "the agreement of 2010-03-08 for EUR253 million"),
       "forward": ("8-K (Items 1.01 and 8.01): forward sale of common stock", "the forward sale of 25,925,925 common shares"),
       "div11": ("8-K (Item 8.01): dividend raised, share repurchases authorized", "the quarterly dividend raised to 13 cents; 46.8 million shares available for repurchase"),
       "sos": ("Quarterly Earnings Review for Q2 2011 (8-K exhibit 99.1)", "the agreement to sell the Shareowner Services business"),
       "jobs": ("8-K (Item 8.01): expense reduction plans", "about 1,500 positions"),
       "doj": ("Q3 2011 10-Q", "the lawsuits over foreign exchange transactions"),
       "plan12": ("Q1 2012 10-Q", "the 2012 capital plan: repurchases of up to $1.16 billion"),
       "sigma": ("8-K (Items 1.01, 2.02): settlement of a securities lending class action", "the $280 million settlement and the charge of the second quarter of 2012"),
       "tax": ("8-K (Item 8.01): U.S. Tax Court ruling", "the expected after-tax charge of about $850 million"),
       "plan13": ("8-K (Item 8.01): share repurchase of up to $1.35 billion", "the 2013 capital plan"),
       "div13": ("8-K (Item 8.01): dividend raised", "the quarterly dividend raised to $0.15")}
S, n = {}, 28                                # BNY1-BNY27 are the 2008-2009 sources; numbered in filing order from here
QS = "statement of income, assets under custody and administration, Tier 1 ratio and diluted EPS"
order = sorted([(FILINGS[a][1], "rel", q, a) for q, a in REL.items()] + [(FILINGS[a][1], "10-K", y, a) for y, a in K.items()]
               + [(FILINGS[a][1], "ev", k, a) for k, (a, _) in EV.items()] + [(FILINGS[TENQ["Q1 2010"]][1], "10-Q", "Q1 2010 10-Q", TENQ["Q1 2010"])])
for _, kind, x, a in order:
    if kind == "rel":
        S[x] = source(n, a, FREL[x], f"{BNYM} {x} earnings release (8-K exhibit 99.1)", f"{x} {QS}" + (f"; FY{x[3:]} actuals" if x.startswith("Q4") else ""))
    elif kind == "10-K":
        S[x] = source(n, a, F[x], f"{BNYM} FY{x} 10-K (annual report, exhibit 13.1)",
                      f"the financial summary ({x - 4}-{x}), the statement of income: the FY{x % 100:02d} history vintage; the price table; with the "
                      "10-K's business description and risk factors")
    elif kind == "10-Q":
        S[x] = source(n, a, FTENQ["Q1 2010"], f"{BNYM} Q1 2010 10-Q", "the Q1 2010 statement of income as restated from the release")
    else:
        S[x] = source(n, a, FEV[x], f"{BNYM} {EVT[x][0]}", EVT[x][1])
    n += 1
PUB = {y: SRC[S[y]]["published"] for y in K}

# ── annual tables ─────────────────────────────────────────────────────────────────
FUND = r"Income( \(loss\))? (of|from) consolidated (asset|investment) management funds( \([a-g]\))?"
SEL, STM = {}, {}
for y in K:
    fl, ys = F[y], list(range(y, y - 5, -1))
    a = first(fl, r"^Fee revenue \|(.*\d){5}")
    d = {}
    for m, lab in {"fee_rev": "Fee revenue", "sec": r"(Investment|Net) securities gains( \(losses\))?", "nii": "Net interest revenue",
                   "rev": "Total revenue", "provision": "Provision for credit losses", "expense": "Noninterest expense",
                   "pretax": r"Income (\(loss\) )?from continuing operations before ?income taxes"}.items():
        d[m] = row(fl, lab, 5, a, a + 14)
    d["fund"] = row(fl, FUND, 5, a, a + 14) if y >= 2010 else ("", [0.0] * 5)
    j = first(fl, r"^(Earnings per diluted common share|Diluted earnings per common share|Earnings per common share)", a)
    d["eps"] = row(fl, r"(Net )?income (\(loss\) )?from continuing operations", 5, j, j + 6)
    d = {m: (r, dict(zip(ys, v))) for m, (r, v) in d.items()}
    for z in ys:                              # the filing's own arithmetic (rounding to $ millions)
        g = {m: d[m][1][z] for m in d}
        assert abs(g["fee_rev"] + g["sec"] + g["fund"] + g["nii"] - g["rev"]) <= 1, (y, z, g)
        assert abs(g["rev"] - g["provision"] - g["expense"] - g["pretax"]) <= 1, (y, z, g)
    SEL[y] = d
    ys3 = [y, y - 1, y - 2]                                      # the three-year statement of income
    a = lines(fl).index("Consolidated Income Statement", a + 900)
    d = {"as": row(fl, "Asset servicing", 3, a, a + 20), "is": row(fl, "Issuer services", 3, a, a + 20), "cs": row(fl, "Clearing services", 3, a, a + 20),
         "am": row(fl, "(Asset and wealth management|Investment management and performance) fees", 3, a, a + 20),
         "pretax": row(fl, r"Income (\(loss\) )?(from continuing operations )?before income taxes", 3, a, a + 70),
         "tax": row(fl, r"Provision (\(benefit\) )?for income taxes", 3, a, a + 70), "shares": row(fl, "Diluted", 3, a, a + 110)}
    d = {m: (r, dict(zip(ys3, v))) for m, (r, v) in d.items()}
    d["shares"] = (d["shares"][0], {z: v / 1000 for z, v in d["shares"][1].items()})             # thousands -> millions
    d["fees"] = ([d[m][0] for m in ("as", "is", "cs")], {z: sum(d[m][1][z] for m in ("as", "is", "cs")) for z in ys3})
    if y <= 2010:                            # the total the statement prints is the sum of the three lines
        rt, vt = row(fl, "Total securities servicing fees", 3, a, a + 20)
        assert vt == [d["fees"][1][z] for z in ys3], (y, vt)
        d["fees"][0].append(rt)
    assert all(abs(d["pretax"][1][z] - SEL[y]["pretax"][1][z]) <= 1 for z in ys3), y
    assert 900 < d["shares"][1][y] < 1300, y
    STM[y] = d

# ── EPS: the company's figures excluding merger and integration expense stop with the FY2008 10-K. The later five-year summaries reprint
# those years at GAAP only, so the published figures stay (the JPM 2010-2013 rule: first published, never republished) ─────────────
REPRINT = {z: SEL[2009]["eps"][1][z] for z in range(2005, 2009)}
assert REPRINT == {2005: 1.84, 2006: 2.04, 2007: 2.35, 2008: 1.21} and PREV["eps_normalized"]["2005"] == 1.84
for y in K:
    for z, v in SEL[y]["eps"][1].items():
        assert v == {**REPRINT, 2009: -0.93, 2010: 2.11, 2011: 2.03, 2012: 2.03}[z], (y, z, v)
    assert not re.search(r"excluding (merger and integration|M&I) expenses? \|( \$?\d\.\d\d \|){3}", " ".join(lines(F[y]))), y
X09R = ("a loss of $(0.93) in the Q4 2009 release, which prints no EPS for the year without one-off items: its net income without them also "
        "leaves out securities losses and intangible amortization")
X09K = ("a loss of $(0.93), and the 10-K prints no EPS for the year without one-off items")
quote(FREL["Q4 2009"], "The net loss from continuing operations applicable to common shareholders totaled $1.097 billion, or $0.93 per common share, for the full year 2009")
quote(FREL["Q4 2009"], "Net income (loss) from continuing operations excluding investment securities (gains) losses, SILO/LILO/tax settlements, support "
                       "agreement charges, FDIC special assessment, M&I expenses, restructuring charges, discrete tax benefits and the benefit of tax settlements "
                       "and intangible amortization – Non-GAAP | 730 | 712 | 1,134 | 2,540 | 4,011")

BUS = {2009: "BNY Mellon is a global leader in providing a comprehensive array of services that enable institutions and individuals to manage and "
             "service their financial assets in more than 100 markets worldwide.",
       2010: "BNY Mellon is a leading manager and servicer of global financial assets, operating in 36 countries and serving more than 100 markets.",
       2011: "BNY Mellon is a global financial services company focused on helping clients manage and service their financial assets, operating in 36 "
             "countries and serving more than 100 markets.",
       2012: "BNY Mellon is a global investments company dedicated to helping its clients manage and service their financial assets throughout the "
             "investment lifecycle."}
_fee = ("We are dependent on fee-based business for a substantial majority of our revenue and our fee-based revenues could be adversely affected by a "
        "slowing in capital market activity, {} or negative trends in savings rates or in individual investment preferences.")
FEE = {2009: _fee.format("significant declines in market values"), 2010: _fee.format("significant declines in market values"),
       2011: _fee.format("weak financial markets"), 2012: _fee.format("weak financial markets")}
CMP = "Many businesses in which we operate are intensely competitive around the world."
DUR = PREV["why"][PREV["why"].index("DURABLE, risk 2:"):]      # the FY2008 vintage's reading, word for word
for y in K:
    rf = F10K[y] if y < 2012 else F[y]                          # the FY2012 10-K carries its risk factors in the annual report
    quote(rf, FEE[y])
    quote(rf, CMP)
    quote(F[y], BUS[y])
    quote(F[y], "The Bank of New York Mellon Corporation (NYSE symbol: BK).")
    t = " ".join(lines(F10K[y]) + lines(F[y]))
    assert not re.search(r"\bcyclical|\bcloud", t, re.I), y      # neither word; "countercyclical" names a capital buffer


def norm_text(y):
    y0 = y - 9
    t = (f"diluted EPS from continuing operations before extraordinary items, on the merged company's share: the company's figures excluding merger and "
         f"integration expense stand for {max(2003, y0)}-2008 as its 10-Ks of FY2007 and FY2008 first printed them (the FY{y} 10-K prints GAAP only for the "
         "years it repeats: " if y < 2012 else
         f"diluted EPS from continuing operations, on the merged company's share: the company's figures excluding merger and integration expense stand for "
         f"{y0}-2008 as its 10-Ks of FY2007 and FY2008 first printed them (the FY{y} 10-K prints GAAP only for the years it repeats: ")
    t += ", ".join(f"{z} ${REPRINT[z]:.2f}" for z in range(2006, 2009) if z >= y - 4) + ")"
    if y > 2009:
        t += "; " + ("2010" if y == 2010 else f"2010-{y}") + " GAAP, no filing prints the year without one-off items"
    t += f"; 2009 is excluded, {X09K}"
    if y0 <= 2002:
        t += f"; {str(y0) + '-' if y0 < 2002 else ''}2002 {'are' if y0 < 2002 else 'is'} The Bank of New York Company, Inc.'s over the exchange ratio of 0.9434"
    if y0 <= 2001:
        t += (f"; {str(y0) + '-' if y0 < 2001 else ''}2001 include{'s' if y0 == 2001 else ''} the retail business, discontinued from 2002 on in the FY2006 10-K; 2001 GAAP: "
              "the company's normalized figure also adjusts the provision for credit losses")
    return t + "; no year in the history meets the AAPL FY2002 test or its mirror"


def vintage(y):
    """A 10-K vintage: the ten fiscal years to the latest one, each figure from the latest filing that reports it."""
    by = PUB[y]
    eps, rev, sh, esrc, rsrc, ssrc, comp_ = {}, {}, {}, {}, {}, {}, {}
    for z in range(y - 9, y + 1):
        zs = str(z)
        k5 = [k for k in K if k <= y and z in SEL[k]["rev"][1]]
        k3 = [k for k in K if k <= y and z in STM[k]["shares"][1]]
        rev[zs], rsrc[zs] = (round(SEL[k5[-1]]["rev"][1][z] / 1000, 4), S[k5[-1]]) if k5 else (PREV["revenue_usd_b"][zs], PREV["revenue_sources"][zs])
        sh[zs], ssrc[zs] = (round(STM[k3[-1]]["shares"][1][z], 3), S[k3[-1]]) if k3 else (PREV["diluted_shares_m"][zs], PREV["shares_sources"][zs])
        if z <= 2008:
            eps[zs], esrc[zs] = PREV["eps_normalized"][zs], PREV["eps_sources"][zs]
            if zs in PREV["eps_company"]:
                comp_[zs] = PREV["eps_company"][zs]
        elif z != 2009:
            eps[zs], esrc[zs] = SEL[k5[-1]]["eps"][1][z], S[k5[-1]]
    a, st = SEL[y], STM[y]
    revy, rev0, pt = a["rev"][1][y], a["rev"][1][y - 1], a["pretax"][1][y]
    margin, lab = r2(pt / revy * 100), f"FY{y % 100:02d}"
    am = "Asset and wealth management fees" if y <= 2010 else "Investment management and performance fees"
    comp = {"Securities servicing fees": st["fees"][1], am: st["am"][1], "Net interest revenue": a["nii"][1]}
    oth = {z: a["rev"][1][z] - sum(c[z] for c in comp.values()) for z in (y, y - 1)}
    comp["Other fee revenue, securities gains and losses" + (", consolidated funds" if y >= 2010 else "")] = oth
    # a line that is negative in either year has no growth rate (the AIG rule)
    groups = [[g, round(c[y] / 1000, 3), r1(pct(c[y - 1], c[y])) if c[y - 1] > 0 and c[y] > 0 else None] for g, c in comp.items()]
    groups.sort(key=lambda x: -x[1])
    neg = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    mnote = f"{lab} income from continuing operations before income taxes {neg(pt)} / revenue ${revy:,.0f}M"
    used = sorted(set(esrc.values()) | set(rsrc.values()) | set(ssrc.values()), key=SN)
    return dict(
        published=by, sources=[S[y]] + [s for s in used if s != S[y]], fy_label=lab, kind="DURABLE",
        why=f"'{BUS[y]}' '{FEE[y]}' '{CMP}' (FY{y} 10-K, business description and risk factors): " + DUR,
        eps_normalized=eps, eps_sources=esrc, eps_excluded={"2009": X09K}, eps_first_excluded={}, eps_company=comp_, revenue_usd_b=rev, revenue_sources=rsrc,
        diluted_shares_m=sh, shares_sources=ssrc, margin_signal_name="Pre-tax margin change", prev_fy_op_margin=margin, prev_fy_op_margin_note=mnote,
        prev_fy_pretax_margin=margin, prev_fy_pretax_margin_note=mnote, prev_fy_sales_growth=r1(pct(rev0, revy)),
        tax_rate=round(st["tax"][1][y] / pt, 4), tax_note=f"{lab} income taxes {neg(st['tax'][1][y])} on pre-tax {neg(pt)}",
        business_line=PREV["business_line"], groups=groups, groups_basis=f"{lab} revenue by component ({lab} growth)", company=BNYM, exchange="NYSE", symbol="BK",
        pe_window_start=None, fiscal_year="the calendar year",
        rows=[a[m][0] for m in a if a[m][0]] + st["fees"][0] + [st[m][0] for m in ("am", "pretax", "tax", "shares")],
        normalization=norm_text(y), cloud_note=f"the FY{y} 10-K and its annual report do not contain the word cloud")


V = [vintage(y) for y in K]

# ── prints: each release's own condensed statement of income (the quarter, the quarter before, the year-ago quarter[, year to date, prior]) ──
Q_END = {1: "March", 2: "June", 3: "September", 4: "December"}
PE = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
STMT = {"as": "Asset servicing", "is": "Issuer services", "cs": "Clearing services", "nonint": r"Total fee and other revenue( \(loss\))?",
        "nii": "Net interest revenue", "provision": "Provision for credit losses", "expense": "Total noninterest expense",
        "pretax": r"Income (\(loss\) )?(from continuing operations )?before income taxes", "tax": r"(Provision|\(Benefit\) provision|Provision \(benefit\)) ?(\(benefit\) )?for income taxes"}


def statement(fl, n):
    a = first(fl, r"^(Condensed )?Consolidated Income Statement( \(unaudited\))?$")
    d = {}
    for m, lab in STMT.items():
        try:
            d[m] = row(fl, lab, n, a, a + 62)
        except AssertionError:
            assert m == "tax", (fl, m)
            d[m] = row(fl, r"\(?(Benefit|Provision)\)?.*income taxes", n, a, a + 62)
    try:
        d["fund"] = row(fl, FUND, n, a, a + 62)
    except AssertionError:
        d["fund"] = ("", [0.0] * n)
    if any(re.match(r"Total securities servicing fees \|", x) for x in lines(fl)[a:a + 20]):
        r_, v_ = row(fl, "Total securities servicing fees", n, a, a + 20)
        assert v_ == [sum(d[m][1][j] for m in ("as", "is", "cs")) for j in range(n)], (fl, v_)
        d["fees"] = ([r_], v_)
    else:                                    # from Q1 2011 the statement totals "investment services fees", treasury services in: the same three lines are summed
        row(fl, "Total investment services fees", n, a, a + 20)
        d["fees"] = ([d[m][0] for m in ("as", "is", "cs")], [sum(d[m][1][j] for m in ("as", "is", "cs")) for j in range(n)])
    j = first(fl, r"^Diluted( \([a-c]\))?( \(\w\))?(:|( \|).*\d\.\d\d)", a)
    assert j < a + 90, fl
    d["eps"] = (row(fl, r"Diluted( \(a\))?", n, j, j + 1) if "|" in lines(fl)[j] else
                row(fl, r"(Net )?income (\(loss\) )?from continuing operations( \([a-g]\))?", n, j, j + 3))
    return d


def derived(r):
    """Growth rates, margins and gaps from the raw figures. A ratio needs a positive base (the RCL, MS and AIG rule): over negative revenue a
    margin, and against a negative quarter a growth rate, has no value (None)."""
    g = lambda m: pct(r[f"{m}_prior"], r[m]) if r[f"{m}_prior"] > 0 else None
    pm = lambda i, v: i / v * 100 if v > 0 else None
    rnd = lambda x: None if x is None else r1(x)
    m1, m0, rg = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_m_prior"], r["revenue_m_prior"]), g("revenue_m")
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=rnd(rg), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])) if r["revenue_prev_q_m"] > 0 else None,
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=None if rg is None else r1(g("expense_m") - rg),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=None if m0 is None else r1((m1 - m0) * 100))


SUM = "securities servicing fees are the sum of asset, issuer and clearing services, the three lines of the total the releases printed before"
SOLD = "the year-ago quarter holds the Shareowner Services business"
NOTES = {
    "Q4 2009": ("the quarter before had negative revenue, so the sequential growth has no value",
                ["a reduction in money market related fees due to outflows in money market products and higher fee waivers"]),
    "Q1 2010": ("income of consolidated asset management funds enters revenue this quarter with no restatement of the earlier ones, as published; the "
                "increased litigation reserves are in expense, as published",
                ["Both are expected to be immediately accretive to earnings and close in the third quarter"]),
    "Q2 2010": ("the servicing acquisition closed after the quarter's end", ["We just completed our Global Investment Servicing acquisition"]),
    "Q3 2010": ("the year-ago quarter's revenue is negative, so the quarter's growth rate, the expense gap and the margin change have no value (n/r, scored BASE), "
                "and the same release's nine-month growth stands in for the forward rate; the acquisitions are in growth, as published",
                ["During the quarter, we successfully completed the GIS and BHF Asset Servicing acquisitions."]),
    "Q4 2010": ("the acquisitions of July and August 2010 are in growth, as published", ["reflects the impact of the Acquisitions, higher volume driven costs and new business"]),
    "Q1 2011": (SUM + "; the acquisitions of July and August 2010 are in growth, as published", []),
    "Q2 2011": (SUM + "; the acquisitions of July and August 2010 are in growth, as published", ["partially offset by higher money market fee waivers"]),
    "Q3 2011": (SUM, ["partially offset by higher money market fee waivers"]),
    "Q4 2011": (SUM + "; the gain and the restructuring charge are in, as published",
                ["RESTRUCTURING CHARGES RELATED TO EFFICIENCY INITIATIVES OF $0.06 PER SHARE",
                 "a pre-tax gain of $98 million (after-tax gain of $4 million) on the sale of the Shareowner Services business"]),
    "Q1 2012": (SUM + "; " + SOLD, ["The Shareowner Services business was sold on Dec. 31, 2011."]),
    "Q2 2012": (SUM + "; " + SOLD + "; the litigation charge is in, as published", ["INCLUDING THE PREVIOUSLY ANNOUNCED LITIGATION CHARGE OF $0.18"]),
    "Q3 2012": (SUM + "; " + SOLD, ["Including a $0.04 per common share benefit from a lower than expected effective tax rate"]),
    "Q4 2012": (SUM + "; " + SOLD + "; assets under custody are on the release's restated basis in both years",
                ["Prior periods have been restated to reflect a correction of a double-count of a portion of legacy Mellon’s assets under custody/administration."]),
    "Q1 2013": (SUM + "; the tax charge makes the quarter a loss, GAAP as published",
                ["which included a previously announced charge of $854 million, or $0.73 per common share, related to the U.S. Tax Court’s disallowance of certain foreign tax credits."]),
    "Q2 2013": (SUM, ["partially offset by the stronger U.S. dollar and higher money market fee waivers"]),
    "Q3 2013": (SUM + "; the tax benefit is in, GAAP as published",
                ["a benefit of $261 million related to the U.S. Tax Court’s partial reconsideration of its original tax decision on Feb. 11, 2013 disallowing certain foreign tax credits"]),
}
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
negm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
AUC_LAB = r"(Market value of )?assets under custody(/| and | and/or )administration ?(at period end )?\(in trillions\)( ?\([a-g]\))*"
AUM_LAB = r"(Market value of )?assets under management (at period end )?\(in billions\)( ?\([a-g]\))*"
prints, moved, last = [], [], {p["quarter"]: p for p in old["prints"]}
for q, fl in FREL.items():
    qn, fy = int(q[1]), int(q[3:])
    st = statement(fl, 3 if qn == 1 else 5)
    v = {m: st[m][1] for m in st}
    rev = [v["nonint"][j] + v["fund"][j] + v["nii"][j] for j in range(len(v["nii"]))]
    for j in range(len(rev)):
        assert abs(rev[j] - v["provision"][j] - v["expense"][j] - v["pretax"][j]) <= 1, (q, j, rev[j], v)
    if q in AGAIN:                           # the version filed again prints the same statement
        s2 = statement(doc(AGAIN[q], "EX-99.1__"), 5)
        assert {m: x[1] for m, x in s2.items()} == v, q
    ih = first(fl, r"^Financial Highlights$")
    ra, va = row(fl, AUC_LAB, 3, ih, ih + 60, exact=False)
    rm, vm = row(fl, AUM_LAB, 3, ih, ih + 60, exact=False)
    rd, vd = row(fl, r"Diluted( \([a-g]\))?", 3, ih, ih + 60, exact=False)      # average diluted shares of the quarter, thousands
    assert vd[0] > 500000, (q, rd)
    rt = [x for x in lines(fl) if re.match(r"(Basel I )?Tier 1 capital ratio( \([a-g]\))? \|", x)][0]
    t1 = float(re.search(r"\| (\d+\.\d+)", rt).group(1))
    CHECK.setdefault(fl, []).append(rt)
    raw = dict(revenue_m=rev[0], revenue_m_prior=rev[2], revenue_prev_q_m=rev[1], custody_t=va[0], custody_t_prior=va[2], aum_b=vm[0])
    for m, k in (("expense", "expense_m"), ("fees", "fees_m"), ("pretax", "pretax_m"), ("provision", "provision_m")):
        raw[k], raw[k + "_prior"] = v[m][0], v[m][2]
    if q in FTENQ:                           # the 10-Q's own rows match the release
        for m in ("as", "is", "cs", "expense", "pretax", "nii"):
            rx = re.compile(r"(?:%s)(?=\s*\|)" % STMT[m], re.I)
            hit = [numbers(x[rx.match(x).end():])[:1] for x in lines(FTENQ[q]) if rx.match(x)]
            if q == "Q1 2010" and m in ("expense", "pretax"):      # restated by the quarter's own 10-Q (below)
                continue
            assert [v[m][0]] in hit, (q, m, v[m][0])
    yp = last[f"Q{qn} {fy - 1}"]
    for m in ("revenue_m", "expense_m", "fees_m", "pretax_m", "custody_t"):
        if yp["raw"][m] != raw[m + "_prior"]:
            moved.append((q, m, yp["raw"][m], raw[m + "_prior"]))
    if yp["eps_q"] != v["eps"][2]:
        moved.append((q, "eps", yp["eps_q"], v["eps"][2]))
    head = " ".join(lines(fl)[:25])
    dl = re.search(r"(Jan\.|January|April|July|Oct\.|October) (\d+), (20\d\d) ?(?:—|--|–)", head)
    CHECK.setdefault(fl, []).append(dl.group(0))
    issued = f"{dl.group(1)[:3]} {dl.group(2)}"
    pub, filed = SRC[S[q]]["published"], SRC[S[q]]["filed"]
    assert "before the open" in filed and dt.date.fromisoformat(pub).day == int(dl.group(2)), q      # from January 2010 each release is filed the morning it is issued
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=S[q], raw=raw, **derived(raw), eps_q=v["eps"][0], eps_q_prior=v["eps"][2], tier1=t1,
             diluted_shares_m=round(vd[0] / 1000, 3), rows=dict({m: st[m][0] for m in st if st[m][0]}, custody=ra, aum=rm, tier1=rt, shares=rd),
             release=issued, period_end=f"{fy}-{PE[qn]}", release_time=f"before the open on {issued}, {pub[:4]}: 8-K {filed}")
    if p["sales_pct"] is None:               # the AIG year-to-date rule
        raw.update(ytd_revenue_m=rev[3], ytd_revenue_m_prior=rev[4])
        assert rev[4] > 0 and q == "Q3 2010"
        p["ytd_sales_pct"] = r1(pct(rev[4], rev[3]))
    parts = "fee and other revenue, income of consolidated investment management funds and net interest revenue" if fy >= 2010 else "fee and other revenue plus net interest revenue"
    if q in ("Q1 2010", "Q2 2010", "Q3 2010", "Q4 2010"):
        parts = parts.replace("investment management", "asset management")
    p.update(
        sales_note=(f"revenue ({parts}) {negm(raw['revenue_m'])} vs {negm(raw['revenue_m_prior'])} a year earlier, {negm(raw['revenue_prev_q_m'])} the quarter before"
                    + (f"; nine months {negm(rev[3])} vs {negm(rev[4])}" if p["sales_pct"] is None else "")),
        custody_note=(f"assets under custody and administration ${raw['custody_t']:.1f} trillion vs ${raw['custody_t_prior']:.1f} trillion a year earlier; "
                      f"assets under management ${raw['aum_b']:,.0f} billion; securities servicing fees ${raw['fees_m']:,.0f}M vs ${raw['fees_m_prior']:,.0f}M"),
        eps_note=f"diluted EPS{' from continuing operations' if fy <= 2011 else ''} {usd(p['eps_q'])} vs {usd(p['eps_q_prior'])}, GAAP",
        shares_note=(f"provision for credit losses {negm(raw['provision_m'])} vs {negm(raw['provision_m_prior'])}; Tier 1 capital ratio {t1:.1f}%; diluted shares "
                     f"{p['diluted_shares_m']:,.0f}M; noninterest expense ${raw['expense_m']:,.0f}M vs ${raw['expense_m_prior']:,.0f}M"),
        next_print=f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print (the quarter ends in {Q_END[qn % 4 + 1]})")
    note, qs = NOTES[q]
    for x in qs:
        quote(fl, x)
    p["note"] = note + (" (" + " ".join(f"'{x}'" for x in qs) + ")" if qs else "")
    if qn == 4:
        lab, e_ = f"FY{fy % 100:02d}", v["eps"][3]
        m = r2(v["pretax"][3] / rev[3] * 100)
        mnote = f"{lab} income {'from continuing operations ' if fy <= 2011 else ''}before income taxes {negm(v['pretax'][3])} / revenue ${rev[3]:,.0f}M ({q} release)"
        rs_, vs_ = row(fl, r"Diluted( \([a-g]\))?", 5, ih, ih + 60)
        assert e_ == {2009: -0.93, 2010: 2.11, 2011: 2.03, 2012: 2.03}[fy] and v["eps"][4] == {2009: 1.21, 2010: -0.93, 2011: 2.11, 2012: 2.03}[fy], (q, v["eps"])
        fa = dict(fy=fy, fy_label=lab, eps_normalized=None if e_ < 0 else e_, eps_gaap=e_, revenue_usd_b=round(rev[3] / 1000, 3), diluted_shares_m=round(vs_[3] / 1000, 3),
                  normalization_note=(f"{lab} is excluded, {X09R}" if e_ < 0 else f"{lab} ${e_:.2f}, GAAP: the {q} release prints no figure for the year without one-off items"),
                  op_margin=m, op_margin_note=mnote, pretax_margin=m, pretax_margin_note=mnote, sales_growth=r1(pct(rev[4], rev[3])),
                  tax_rate=round(v["tax"][3] / v["pretax"][3], 4), tax_note=f"{lab} income taxes {negm(v['tax'][3])} on pre-tax {negm(v['pretax'][3])}",
                  rows=[st["eps"][0], rs_])
        if e_ < 0:
            fa["excluded_note"] = X09R
        pv = {2009: PREV, 2010: V[0], 2011: V[1], 2012: V[2]}[fy]
        y0 = str(fy - 1)
        if abs(pv["revenue_usd_b"][y0] - rev[4] / 1000) > 1e-9:
            fa["restates_revenue"] = {y0: round(rev[4] / 1000, 3)}
            fa["restates_revenue_note"] = (f"FY{y0[2:]} revenue ${rev[4] / 1000:.3f}B as the {q} release prints it (the FY{y0} 10-K's ${pv['revenue_usd_b'][y0]:.3f}B)")
        nv = [x for x in V if x["fy_label"] == lab][0]
        same = (nv["revenue_usd_b"][str(fy)], nv["diluted_shares_m"][str(fy)]) == (fa["revenue_usd_b"], fa["diluted_shares_m"])
        print(q, "full year equals its 10-K:", same)
        p["fy_actual"] = fa
    if q == "Q1 2010":                       # its own 10-Q restates the quarter (consolidated asset management funds; EPS unchanged): the JPM Q1 2012 encoding
        tq = FTENQ[q]
        t2 = statement(tq, 3)
        w = {m: x[1] for m, x in t2.items()}
        rv = [w["nonint"][j] + w["fund"][j] + w["nii"][j] for j in range(3)]
        assert all(abs(rv[j] - w["provision"][j] - w["expense"][j] - w["pretax"][j]) <= 1 for j in range(3)) and rv[1:] == rev[1:] and w["eps"] == v["eps"]
        assert w["fees"] == v["fees"] and rv[0] == 3379 and rev[0] == 3385
        i_ = S["Q1 2010 10-Q"]
        raw2 = {**raw, "revenue_m": rv[0], "expense_m": w["expense"][0], "pretax_m": w["pretax"][0]}
        rs = dict(published=SRC[i_]["published"], source=i_, raw=raw2, **derived(raw2), eps_q=v["eps"][0], eps_q_prior=v["eps"][2],
                  rows={m: x[0] for m, x in t2.items() if x[0]})
        rs["sales_note"] = p["sales_note"].replace(negm(rev[0]), negm(rv[0]), 1)
        rs["shares_note"] = p["shares_note"].replace(f"${raw['expense_m']:,.0f}M", f"${raw2['expense_m']:,.0f}M", 1)
        rs["note"] = p["note"] + f"; revenue, expense and pre-tax income as the 10-Q restates them (the release printed {negm(rev[0])}, {negm(raw['expense_m'])} and {negm(raw['pretax_m'])})"
        assert rs["sales_note"] != p["sales_note"] and rs["shares_note"] != p["shares_note"]
        p["restated"] = [rs]
    prints.append(p)
    last[q] = {**p, **(p.get("restated") or [{}])[-1]}

# ── dividends: the latest declared quarterly rate, each from the first filing that states it as declared or authorized ─────────────────
D1 = quote(FEV["div11"], "its Board of Directors authorized an increase in the quarterly dividend from the current nine cents per share of the Company’s common stock, "
                         "par value $0.01 per share (the “Common Stock”) to 13 cents per share of Common Stock")
D2 = quote(FEV["div13"], "its Board of Directors has approved a 15 percent increase in its quarterly common stock dividend from $0.13 per share to $0.15 per share.")
for q, fl in FREL.items():                   # every release's declared dividend is the rate in force
    r_, v_ = row(fl, r"(Cash )?dividends per common share", 3, exact=False)
    assert v_[0] == (0.09 if q <= "Q4 2009" and q[3:] == "2009" or q[3:] == "2010" or q == "Q1 2011" else 0.13 if q[3:] in ("2011", "2012") or q == "Q1 2013" else 0.15), (q, r_)
DIVS = [dict(published=SRC[S["div11"]]["published"], quarterly=0.13, source=S["div11"], note=f"$0.13 a quarter: '{D1}' (8-K of 2011-03-22)"),
        dict(published=SRC[S["div13"]]["published"], quarterly=0.15, source=S["div13"], note=f"$0.15 a quarter: '{D2}' (8-K of 2013-04-09)")]
CQ = {"forward": "relating to the public offering of 25,925,925 shares of its common stock (par value $0.01 per share).",
      "div11": "approved an increase to the current share repurchase program authorization, that brings the total number of shares of Common Stock available for repurchase to 46.8 million.",
      "plan12": "Our 2012 capital plan includes the repurchase of up to $1.16 billion of outstanding common stock and the continuation of the 13 cents per share quarterly cash dividend.",
      "plan13": "its Board of Directors approved the repurchase of up to $1.35 billion of the Company’s common stock, par value $0.01 per share (the “Common Stock”), beginning in the "
                "second quarter of 2013 and continuing through the first quarter of 2014"}
CT = {"forward": "a forward sale agreement and an underwriting agreement of June 3, 2010 "}
KIND = lambda k: "10-Q" if k in ("doj", "plan12") else "8-K"
CAPS = [dict(published=SRC[S[k]]["published"], source=S[k], text=CT.get(k, "") + f"'{quote(FEV[k], x)}' ({KIND(k)}, {SRC[S[k]]['published']})") for k, x in CQ.items()]

# ── notices: company filings on deals, litigation and tax, text only; a model shows those published since its latest 10-K ───────────────
FXI = "In January 2011, the Virginia Attorney General filed a Notice of Intervention in a lawsuit filed in Virginia Circuit Court, Fairfax County by a private party under the Virginia Fraud Against Taxpayers Act."
NQ = [("gis", "gis", "PNC will sell to BNY Mellon (the “Stock Sale”) 100% of the issued and outstanding shares of PNC Global Investment Servicing Inc."),
      ("bhf", "bhf", "announced an agreement to acquire BHF Asset Servicing GmbH (“BHF Asset Servicing”) from BHF-BANK Altiengesellschaft and Sal. Oppenheim jr. & Cie, S.C.A. for "
                     "EUR253 million (US$343 million), subject to regulatory approval."),
      (2010, 2010, FXI + " The plaintiff in that action alleges that BNY Mellon improperly charged and reported prices for foreign exchange transactions in connection with custody services "
                         "BNY Mellon provides to certain Virginia pension funds."),
      ("sos", "sos", "Announced agreement to sell our Shareowner Services business."),
      ("jobs", "jobs", "issued a press release outlining expense reduction plans impacting approximately 1,500 positions or approximately 3 percent of the company’s global workforce of 48,900."),
      ("doj", "doj", "Also, on Oct. 4, 2011, the United States Department of Justice filed a civil lawsuit whereby, among other things, it seeks injunctive relief under 18 U.S.C. Section 1345 based "
                     "on alleged ongoing violations of 18 U.S.C. Sections 1341 and 1343 (mail and wire fraud)."),
      (2011, 2011, "all allege that the prices BNY Mellon charged and reported for standing instruction foreign exchange transactions executed in connection with custody services provided by "
                   "BNY Mellon were improper."),
      ("sigma", "sigma", "BNY Mellon recorded an after-tax charge in the second quarter of 2012 of approximately $210 million ($350 million pre-tax) primarily related to claims involving Sigma investments"),
      ("tax", "tax", "As a result of the ruling, BNY Mellon expects to take an after-tax charge of approximately $850 million during the first quarter of 2013."),
      (2012, 2012, "all allege that the prices BNY Mellon charged for standing instruction foreign exchange transactions executed in connection with custody services provided by BNY Mellon were improper."),
      ("tax10k", 2012, "BNY Mellon expects to record an after-tax charge of approximately $850 million during the first quarter of 2013.")]
NT = {2010: "currency pricing litigation: ", 2011: "currency pricing litigation: the class actions ", 2012: "currency pricing litigation: the class actions ", "doj": "currency pricing litigation: ",
      "tax": "the U.S. Tax Court's ruling on foreign tax credits of 2001 and 2002: ", "tax10k": "the U.S. Tax Court's ruling of Feb. 11, 2013: "}
NOTICES = []
for tag, k, x in NQ:
    fl = F[k] if isinstance(k, int) else FEV[k]
    where = f"FY{k} 10-K" if isinstance(k, int) else {"sos": "Q2 2011 Quarterly Earnings Review", "doj": "Q3 2011 10-Q"}.get(k, f"8-K, {SRC[S[k]]['published']}")
    NOTICES.append(dict(published=SRC[S[k]]["published"], source=S[k], text=NT.get(tag, "") + f"'{quote(fl, x)}' ({where})"))
assert [x["published"] for x in NOTICES] == sorted(x["published"] for x in NOTICES)

# ── the priced share: Yahoo's series against the 10-Ks' quarterly high, low and close of 2008-2012 (asserted) ────────────────────────
proof, odd = 0, []
for y in K:
    a = first(F[y], r"^Market price per share range")
    hi, lo, cl = (row(F[y], m, 8, a, a + 6)[1] for m in ("High", "Low", "Period end close"))
    for j in range(8):
        yy, n_ = (y, 4 - j) if j < 4 else (y - 1, 8 - j)
        ds = [d for d in TDAYS if d[:4] == str(yy) and (int(d[5:7]) - 1) // 3 == n_ - 1]
        for lab, got, want in (("high", max(PX[d][0] for d in ds), hi[j]), ("low", min(PX[d][1] for d in ds), lo[j]), ("close", PX[ds[-1]][2], cl[j])):
            if abs(got - want) <= 0.02:
                proof += 1
            else:
                odd.append((f"FY{y} 10-K", yy, n_, lab, round(got, 2), want))

f["sources"].update(SRC)
f["history_vintages"] += V
f["prints"] += prints
f["dividends"] += DIVS
f["capital"] += CAPS
f["notices"] = NOTICES
assert [x[:4] for x in odd] == [("FY2009 10-K", 2008, 3, "high"), ("FY2012 10-K", 2012, 3, "high")], odd    # the 43.00 of the FY2008 10-K, repeated; 24.95 printed, 23.92 the highest trade Yahoo keeps
f["price_basis"] += f" The FY2009-FY2012 10-Ks' tables (the quarterly high, low and close of 2008-2012) match it too: {proof} more printed prices."
f["_doc"] = f["_doc"].replace("generated by retro/generators/bny/gen_bny.py from", "generated by retro/generators/bny/gen_bny.py and gen_bny_2010.py (2010-2013) from")
assert "gen_bny_2010" in f["_doc"]
for key, val in old.items():                 # every earlier fact is unchanged
    if key in ("_doc", "price_basis"):
        continue
    new = f[key]
    if isinstance(val, list):
        assert new[:len(val)] == val, key
    elif key == "sources":
        assert {i: new[i] for i in val} == val, key
    else:
        assert new == val, key
out = A.out or os.path.join(REPO, "retro", "facts", "BNY.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
with open(A.checklist or os.path.join(SP, "checklist_bny_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(out, len(prints), "new prints;", sum(len(v) for v in CHECK.values()), "checklist strings;", proof, "printed prices matched; not matched", odd)
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["tax_rate"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], *(p[k] for k in ("sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_gap_pp", "fee_pct", "pretax_margin", "pretax_margin_bp",
          "eps_q", "eps_q_prior", "tier1", "diluted_shares_m")), p.get("ytd_sales_pct"), p.get("fy_actual", {}).get("eps_normalized"), p.get("fy_actual", {}).get("restates_revenue"))
for x in moved:
    print("year-ago column differs from the first print:", *x)
for s_, v in SRC.items():
    print(s_, v["published"], v["filed"], v["title"])
