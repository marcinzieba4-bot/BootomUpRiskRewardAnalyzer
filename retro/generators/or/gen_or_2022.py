#!/usr/bin/env python3
"""
Extend retro/facts/OR.json (L'Oréal S.A., Euronext Paris: OR) with 2022-2026: the facts public from 2022-01-01 to 2026-12-18, from the
company's releases in the register of regulated information and its documents d'enregistrement universel in the AMF's database. No reprint
is needed in this range.

    python3 retro/generators/or/fetch_or.py DIR
    for y in "" _2010 _2014 _2018; do python3 -I retro/generators/or/gen_or$y.py DIR; done
    python3 -I retro/generators/or/gen_or_2022.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_or_2022.json

Every earlier fact is asserted unchanged (BASE_SHA is the committed 2008-2021 sheet): this script only appends. Every figure is read by a
pattern in its own document, every rate is computed, every quoted French sentence is asserted with an English rendering beside it. Dates follow
the rules of 2010-2021. Nothing is restated in the range, which the script asserts.
--check compares the output with the committed sheet (cut back to its base first).
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "OR.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_or import URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2022-01-01", "2026-12-18", 136
BASE_SHA = "2aef94776ce19fb14581400193b3a259e978db7d74594a273c072849a450473f"
CHECKLIST = {}
_c = retro_tool.chart("OR.PA")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i], _q["close"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2021 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions", "theme_reads")
NEW_KEYS = ("_doc_2022_2026", "price_basis_2022_2026", "one_off_tests_2022_2026")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2021 facts differ from the committed sheet"
F = copy.deepcopy(BASE)

norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    assert norm(s) in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"([-–+]?\s?\d{1,3}(?: \d{3})*(?:[,.]\d+)?)"      # a French figure: blanks between thousands, a decimal comma
num = lambda t: float(re.sub(r"\s", "", t).replace("–", "-").replace(",", "."))


def grab(f, pat, nth=0, after=None):
    """The figures at the '#' marks of the nth match of a pattern (after an anchor); the matched text goes to the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    ms = list(re.finditer(pat.replace("#", N), t[lo:]))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
SID, PUB = {}, {}
INFO, AMF = "https://www.info-financiere.gouv.fr/", "https://bdif.amf-france.org/"


def source(f, title, supports, published, filed, register=INFO):
    sid = f"OR{BASE_SOURCES + 1 + len(SID)}"
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    F["sources"][sid] = {"published": published, "filed": filed, "title": title, "url": register, "supports": supports, "file": f + ".txt", "document_url": URLS[f]}
    return f


MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]


RELEASED = {}


def release(f, title, supports, hour):
    """a sales or results release, after the close on its day: used from the next trading day (the weekly rule sees to it), and dated that next day
    itself when the week has no later session (17 April 2025, before Good Friday; the NKE rule of 2020-12-21)"""
    day = f"{f[-8:-4]}-{f[-4:-2]}-{f[-2:]}"
    y, m, d = day.split("-")
    quote(f, f"Clichy, le {int(d)} {MOIS[int(m) - 1]} {y} à {hour}")
    assert day in PX
    h, mi = hour.split("h")
    RELEASED[f] = day
    week = lambda x: dt.date.fromisoformat(x).isocalendar()[:2]
    return source(f, f"L'Oréal {title}", supports, day if week(nxt(day)) == week(day) else nxt(day), f"released {day} {h}:{mi or '00'} Paris time, after the close, so used from the next trading day")


def deal(f, title, when, dateline, supports="the transaction as announced"):
    """a deal release: 'when' is its deposit in Paris time; dated the next trading day when it came after the close or on a day without trading"""
    quote(f, dateline)
    day, hour = when.split()
    if hour > "17:30" or day not in PX:
        return source(f, f"L'Oréal release: {title}", supports, nxt(day), f"deposited {day} {hour} Paris time, after the close, so used from the next trading day")
    assert hour < "09:00"
    return source(f, f"L'Oréal release: {title}", supports, day, f"deposited {day} {hour} Paris time, before the open")


def document(f, fy, day):
    quote(f + "-fiche", f"Fiche de dépôt n° {f} du {int(day[8:])} {MOIS[int(day[5:7]) - 1]} {day[:4]}")
    return source(f, f"L'Oréal document d'enregistrement universel {fy} (AMF {f})", "multi-year table, consolidated accounts, share prices", nxt(day),
                  f"filed with the AMF {day}, no hour given, so used from the next trading day", AMF)


# ══════════════════════════════════════════════════════════════════
# 1. Sources, in the order they came out
# ══════════════════════════════════════════════════════════════════
E21 = release("FCMKW133846_20220209", "2021 annual results release", "Q4 2021 sales, 2021 results, dividend", "18h30")
R21 = document("D.22-0118", 2021, "2022-03-17")
S122 = release("FCMKW137744_20220419", "first-quarter 2022 sales release", "Q1 2022 sales, outlook", "18h00")
H122 = release("FCMKW136989_20220728", "first-half 2022 results release", "Q2 2022 sales, H1 2022 results, outlook", "18h00")
X1 = deal("FCMKW137010_20220923", "L'Oréal agrees to acquire Skinbetter Science", "2022-09-23 08:00", "Clichy, le 23 septembre 2022")
S322 = release("FCMKW132085_20221020", "nine-month 2022 sales release", "Q3 2022 sales, outlook", "18h00")
E22 = release("FCMKW131827_20230209", "2022 annual results release", "Q4 2022 sales, 2022 results, dividend", "18h")
R22 = document("D.23-0098", 2022, "2023-03-16")
X2 = deal("FCMKW132074_20230403", "L'Oréal agrees to acquire Aesop", "2023-04-04 00:00", "Clichy, 3 avril 2023")
S123 = release("FCMKW134881_20230419", "first-quarter 2023 sales release", "Q1 2023 sales, outlook", "18h00")
H123 = release("FCMKW131926_20230727", "first-half 2023 results release", "Q2 2023 sales, H1 2023 results, outlook", "18h00")
X3 = deal("FCMKW137200_20230830", "the acquisition of Aesop is completed", "2023-08-30 23:00", "Clichy, le 30 août 2023")
S323 = release("FCMKW134974_20231019", "nine-month 2023 sales release", "Q3 2023 sales, outlook", "18h00")
E23 = release("FCMKW132823_20240208", "2023 annual results release", "Q4 2023 sales, 2023 results, dividend", "18h")
R23 = document("D.24-0139", 2023, "2024-03-19")
S124 = release("FCMKW135562_20240418", "first-quarter 2024 sales release", "Q1 2024 sales, outlook", "18h")
H124 = release("FCMKW134112_20240730", "first-half 2024 results release", "Q2 2024 sales, H1 2024 results, outlook", "18h00")
X4 = deal("FCMKW134956_20240805", "L'Oréal takes 10% of Galderma", "2024-08-05 07:15", "Clichy, le 5 août 2024")
S324 = release("FCMKW138870_20241022", "nine-month 2024 sales release", "Q3 2024 sales, outlook", "18h00")
X5 = deal("FCMKW136223_20250203", "Sanofi is to buy back 2.3% of its shares from L'Oréal", "2025-02-03 07:30", "Clichy, le 3 février 2025")
E24 = release("FCMKW137159_20250206", "2024 annual results release", "Q4 2024 sales, 2024 results, dividend", "18h")
R24 = document("D.25-0138", 2024, "2025-03-24")
S125 = release("FCMKW131019_20250417", "first-quarter 2025 sales release", "Q1 2025 sales, outlook", "18h")
H125 = release("FCMKW130301_20250729", "first-half 2025 results release", "Q2 2025 sales, H1 2025 results, outlook", "18h00")
X6 = deal("FCMKW133884_20251019", "an alliance with Kering in beauty", "2025-10-19 23:57", "Paris et Clichy, France. 19 octobre 2025.")
S325 = release("FCMKW134278_20251021", "nine-month 2025 sales release", "Q3 2025 sales, outlook", "18h00")
X7 = deal("FCMKW133482_20251208", "L'Oréal is to raise its stake in Galderma to 20%", "2025-12-08 07:05", "Clichy, le 8 décembre 2025")
E25 = release("FCMKW134530_20260212", "2025 annual results release", "Q4 2025 sales, 2025 results, dividend", "18h")
R25 = document("D.26-0105", 2025, "2026-03-18")
X8 = deal("FCMKW133480_20260331", "the acquisition of Kering Beauté is completed", "2026-03-31 18:10", "Clichy, le 31 mars 2026")
S126 = release("FCMKW137362_20260422", "first-quarter 2026 sales release", "Q1 2026 sales, outlook", "18h")
X9 = deal("FCMKW138400_20260618", "L'Oréal agrees to acquire a majority of Innovist", "2026-06-18 08:32", "Clichy, France - 18 juin 2026")
X10 = deal("FCMKW131727_20260707", "a 50-year licence for Gucci beauty", "2026-07-07 22:17", "Clichy, 07 juillet 2026")
H126 = release("FCMKW135054_20260729", "first-half 2026 results release", "Q2 2026 sales, H1 2026 results, outlook", "18h")
S326 = release("FCMKW139433_20261022", "nine-month 2026 sales release", "Q3 2026 sales, outlook", "18h")

# ══════════════════════════════════════════════════════════════════
# 2. Annual accounts: each year's own release and document
# ══════════════════════════════════════════════════════════════════
YEAR = {2021: (E21, R21), 2022: (E22, R22), 2023: (E23, R23), 2024: (E24, R24), 2025: (E25, R25)}
OLD = F["history_vintages"][-1]
assert OLD["fy_label"] == "FY20"
CH = "Chiffre d['’]affaires "
AT = r"(?i)Annexe 2 ?: comptes? de r[ée]sultat consolid[ée]s? compar[ée]s"
BNPA = r"Résultat net dilué par action hors éléments non récurrents part du groupe \(en euros\) "
REPD = r"Résultat net dilué par action part du groupe \(en euros\) "
COLS = (("sales", CH), ("gm", "Marge brute "), ("op", "Résultat d['’]exploitation "), ("eps_rep", REPD), ("eps", BNPA))
A = {2020: {"sales": 27992.1, "gm": 20459.8, "op": 5209.0, "eps_rep": 6.34, "eps": 7.30}}      # the 2020 release's figures, already in the base (asserted)
p20 = next(p for p in BASE["prints"] if p["quarter"] == "Q4 2020")["raw"]["results"]
assert [p20[k][0] for k in ("sales", "gm", "op", "eps")] == [A[2020][k] for k in ("sales", "gm", "op", "eps")] and OLD["eps_reported"]["2020"] == 6.34
for y, (e, r) in YEAR.items():
    g = {k: grab(e, p + "# #", 0, AT) for k, p in COLS}
    A[y] = {k: v[0] for k, v in g.items()}
    A[y].update(gm0=g["gm"][1], op0=g["op"][1], sales0=g["sales"][1], eps0=g["eps"][1])
    assert all(g[k][1] == A[y - 1][k] for k in g), (y, "the year before restated", g, A[y - 1])
assert [A[y]["eps"] for y in YEAR] == [8.82, 11.26, 12.08, 12.66, 12.71] and [A[y]["eps_rep"] for y in YEAR] == [8.21, 10.61, 11.52, 11.95, 11.44], A
# the documents' long tables repeat each year's EPS; their income statements repeat the share counts
for r, row in ((R21, "6,18 6,46 6,65 7,08 7,74 7,30 8,82"), (R22, "6,65 7,08 7,74 7,30 8,82 11,26"), (R23, "7,08 7,74 7,30 8,82 11,26 12,08"), (R24, "7,74 7,30 8,82 11,26 12,08 12,66"),
               (R25, "7,30 8,82 11,26 12,08 12,66 12,71")):
    quote(r, row)
S3 = r"(\d{3} \d{3} \d{3})"
before = "562 813 129 561 635 963"
for y in YEAR:
    A[y]["shares"] = grab(YEAR[y][1], f"Nombre d’actions moyen dilué {before} {S3}") / 1e6
    n_ = f"{A[y]['shares'] * 1e6:,.0f}".replace(",", " ")
    quote(YEAR[y][0], f"Nombre d’actions moyen dilué {before[12:]} {n_}")
    before = f"{before[12:]} {n_}"
assert [round(A[y]["shares"], 1) for y in YEAR] == [559.8, 537.7, 537.0, 536.1, 535.4]

ONEOFF = {}
for y in YEAR:                                     # the one-off tests of method r2, each year on its own release
    x = A[y]
    assert x["eps"] / 2 < x["eps_rep"] < 2 * x["eps"], (y, "one-off test")
    ONEOFF[str(y)] = {"eps_reported": x["eps_rep"], "eps_before_non_recurrent": x["eps"], "source": SID[YEAR[y][0]], "kept": True}

# ── detail: profit before non-recurrent items, tax, cash flow, investment, net debt, dividend ──
PRE = {y: grab(YEAR[y][0], "Résultat avant impôt hors éléments non récurrents # #")[1] for y in YEAR}
TAX = {y: grab(YEAR[y][0], "Impôt sur les résultats hors éléments non récurrents # #")[1] for y in YEAR}
assert PRE == {2021: 6478.9, 2022: 7852.1, 2023: 8450.8, 2024: 8870.6, 2025: 9007.7} and all(0.22 < -TAX[y] / PRE[y] < 0.25 for y in PRE), (TAX, PRE)
REC, last_ = {}, "4 099,0"
for y in YEAR:
    REC[y] = grab(YEAR[y][0], f"part du groupe {last_} #")
    last_ = f"{REC[y]:,.1f}".replace(",", " ").replace(".", ",")
    assert abs(REC[y] / A[y]["shares"] - A[y]["eps"]) < 0.006, (y, REC[y] / A[y]["shares"])
MBA = {y: grab(YEAR[y][0], "Marge brute d['’]auto-financement #") for y in YEAR}
CAPEX = {y: grab(YEAR[y][0], "Acquisitions d['’]immobilisations corporelles et incorporelles #") for y in YEAR}
# net debt: a headline in the 2021 release; from 2022 summed from the release's own balance sheet, leases in as before, and equal to the figure the next document prints
DEBT = {2021: grab(E21, "la dette nette du Groupe ressort à # millions d’euros")}
SHOWN = {2022: grab(R22, r"\+ 3 859,4 \(2\) - 3 586,4 \(2\) - #"), 2023: grab(R23, r"- 3 586,4 \(2\) - 3 033,2 \(2\) - #"), 2024: grab(R24, r"- 3 033,2 \(2\) - 4 404,0 \(2\) - #"),
         2025: grab(R25, r"- 4 404,0 \(2\) - 4 442,7 \(2\) - #")}
for y in SHOWN:
    e = YEAR[y][0]
    parts = [grab(e, lab + " #") for lab in ("Emprunts et dettes financières non courants", "Dettes financières de location – part non courante", "Emprunts et dettes financières courants",
                                              "Dettes financières de location – part courante")]
    cash = grab(e, "Trésorerie et équivalents de trésorerie # ", next(i for i, m in enumerate(re.finditer("Trésorerie et équivalents de trésorerie " + N + " ", text(e)))))
    DEBT[y] = round(sum(parts) - cash)
    assert abs(sum(parts) - cash - SHOWN[y]) < 0.2, (y, parts, cash, SHOWN[y])
assert DEBT == {2021: 3586, 2022: 3033, 2023: 4404, 2024: 4443, 2025: 2051}, DEBT
DV = {y: grab(YEAR[y][0], "un dividende de # euros, en augmentation") for y in YEAR}
assert DV == {2021: 4.80, 2022: 6.00, 2023: 6.60, 2024: 7.00, 2025: 7.20}, DV

DIVN = [("Professional Products", "Produits Professionnels"), ("Consumer Products", "Produits Grand Public"), ("L'Oréal Luxe", "L[’']Oréal Luxe")]
P = r"(?:- ?|\+ ?)?\d+,\d+ ?%"
G = {}
for y, (e, _) in YEAR.items():
    gs = []
    for en, frl in DIVN + [("Active Cosmetics", "Cosmétique Active") if y < 2023 else ("Dermatological Beauty", "Beauté Dermatologique")]:      # renamed in April 2023
        t = re.search(frl + rf"(?: \d)? {N} ({P}) ({P}) {N} ({P}) ({P})", text(e))
        assert t, (y, en)
        quote(e, t.group(0))
        gs.append([en, num(t.group(4)), num(t.group(5).replace("%", ""))])
    assert abs(A[y]["sales"] - sum(x[1] for x in gs)) < 0.6, (y, gs)
    G[y] = [[n, round(v / 1000, 4), lc] for n, v, lc in gs]
quote(S123, "Anciennement Division Cosmétique Active")

LINE = "hair care, hair colour, skin care, make-up and perfumes"
WHY = {}
for y, r, frs, tr in ((2021, R21, ("C’est un marché particulièrement solide", "a montré une certaine résilience pendant la crise"), "a particularly solid market, which has shown a certain resilience during the crisis"),
                      (2022, R22, ("particulièrement solide et démontrant sa forte capacité de résilience",), "particularly solid and showing its strong capacity for resilience"),
                      (2023, R23, ("prouve sa robustesse et sa capacité à s'adapter et à prospérer malgré les turbulences géopolitiques et économiques",), "proves its robustness and its capacity to adapt and prosper despite geopolitical and economic turbulence"),
                      (2024, R24, ("prouve sa robustesse et sa capacité à s’adapter et à prospérer malgré les turbulences géopolitiques et économiques",), "proves its robustness and its capacity to adapt and prosper despite geopolitical and economic turbulence"),
                      (2025, R25, ("prouve sa robustesse et sa capacité à s'adapter et à prospérer malgré les turbulences géopolitiques et économiques",), "proves its robustness and its capacity to adapt and prosper despite geopolitical and economic turbulence")):
    for s in frs:
        quote(r, s)
    assert not re.search(r"(?i)\bcycli(que|ques|cité)\b", text(r)), (r, "read the wording first")
    WHY[y] = "the cosmetics market: " + ", which ".join(f"'{s}'" for s in frs) + f" (translation: {tr}; document d'enregistrement universel {y})"


def actuals(y):
    """a year's figures as its own release prints them"""
    c, l = A[y], f"FY{y % 100:02d}"
    return {"prev_fy_op_margin": round(c["op"] / c["sales"] * 100, 2), "prev_fy_op_margin_note": f"{l} operating profit €{c['op']:,.0f}M / sales €{c['sales']:,.0f}M",
            "prev_fy_rec_margin": round(REC[y] / c["sales"] * 100, 2), "prev_fy_sales_growth": pct(c["sales"], c["sales0"]), "prev_fy_op_growth": pct(c["op"], c["op0"]),
            "prev_fy_eps_growth": pct(c["eps"], c["eps0"]), "tax_rate": round(-TAX[y] / PRE[y], 4),
            "tax_note": f"{l} income tax €{-TAX[y]:,.0f}M / pre-tax profit €{PRE[y]:,.0f}M, both before non-recurrent items",
            "fcf_label": l, "cf_b": round(MBA[y] / 1000, 4), "fcf_b": round((MBA[y] + CAPEX[y]) / 1000, 4), "net_debt_b": DEBT[y] / 1000,
            "groups": G[y], "groups_basis": f"{l} sales by division, growth at comparable structure and exchange rates"}


assert {y: pct(A[y]["sales"], A[y]["sales0"]) for y in YEAR} == {2021: 15.3, 2022: 18.5, 2023: 7.6, 2024: 5.6, 2025: 1.3}
for y, s in ((2021, "+ 15,3 %"), (2022, "+ 18,5 %"), (2023, "+ 7,6 %"), (2024, "+ 5,6 %"), (2025, "+ 1,3 %")):
    quote(YEAR[y][0], s)
hist = lambda k, y, o: A[y][k] if y in YEAR else OLD[o][str(y)] * (1000 if k == "sales" else 1)


def vintage(y, published, srcs):
    ys = range(y - 9, y + 1)
    return {"published": published, "sources": srcs, "company": "L'Oréal S.A.", "exchange": "Euronext Paris", "listed_symbol": "OR", "fy_label": f"FY{y % 100:02d}",
            "business_line": LINE, "eps_normalized": {str(x): hist("eps", x, "eps_normalized") for x in ys}, "eps_reported": {str(x): hist("eps_rep", x, "eps_reported") for x in ys},
            "revenue_eur_b": {str(x): round(hist("sales", x, "revenue_eur_b") / 1000, 6) for x in ys}, "revenue_label": "consolidated sales (chiffre d'affaires consolidé)",
            "shares_m": {str(x): round(A[x]["shares"], 3) if x in YEAR else OLD["shares_m"][str(x)] for x in ys}, "margin_signal_name": "Operating margin change", **actuals(y),
            "dividend_annual": DV[y], "dividend_note": f"the dividend for {y}", "kind": "DURABLE", "why": WHY[y], "pe_window_start": f"{y - 9}-01-01", "normalization": OLD["normalization"]}


F["history_vintages"] += [vintage(y, PUB[r], [SID[r], SID[e]]) for y, (e, r) in YEAR.items()]

# ══════════════════════════════════════════════════════════════════
# 3. Results (a half-year or a year, each against the year before as its own income statement prints it) and quarterly sales
# ══════════════════════════════════════════════════════════════════
RES = {}
for y in YEAR:
    c = A[y]
    RES[f"FY {y}"] = {"sales": [c["sales"], c["sales0"]], "gm": [c["gm"], c["gm0"]], "op": [c["op"], c["op0"]], "eps": [c["eps"], c["eps0"]], "shares_m": c["shares"]}
HALF = {2022: H122, 2023: H123, 2024: H124, 2025: H125, 2026: H126}
h21 = next(p for p in BASE["prints"] if p["quarter"] == "Q2 2021")["raw"]["results"]
half0, sh0 = {k: h21[k][0] for k in ("sales", "gm", "op", "eps")}, "561 833 554"
fr = lambda v, d=2: f"{v:,.{d}f}".replace(",", " ").replace(".", ",")
assert [f for f in RELEASED if PUB[f] != RELEASED[f]] == [S125] and PUB[S125] == "2025-04-22"
STATED = {}
for y, f in HALF.items():
    r = {k: grab(f, p + "# #", 0, AT) for k, p in COLS if k != "eps_rep"}
    assert all(r[k][1] == half0[k] for k in half0), (y, "the half before restated")
    half0 = {k: v[0] for k, v in r.items()}
    fy_ = f"{A[y - 1]['shares'] * 1e6:,.0f}".replace(",", " ")
    r["shares_m"] = grab(f, f"Nombre d’actions moyen dilué {sh0} {fy_} {S3}") / 1e6
    sh0 = f"{r['shares_m'] * 1e6:,.0f}".replace(",", " ")
    RES[f"H1 {y}"] = r
    STATED[f"H1 {y}"] = grab(f, rf"BNPA ?\d* ?\(€\) {fr(r['eps'][1])} {fr(A[y - 1]['eps'])} {fr(r['eps'][0])} # %")
for y in YEAR:
    STATED[f"FY {y}"] = grab(YEAR[y][0], rf"BNPA ?\d* ?\(€\) {fr(A[y]['eps0'])} {fr(A[y]['eps'])} # %")
for k, r in RES.items():
    r["eps_pct"] = STATED[k]
    assert abs(r["eps_pct"] - pct(*r["eps"])) < 0.6, (k, r)

Q = {p["quarter"]: p["raw"]["rev_m"] for p in BASE["prints"]}
PC = r"((?:- ?|\+ ?)?\d+,\d+) ?%"
SALES, ADJ = {}, {}
ZONE = "Par Zone(?: géographique)? Europe"          # the zone that took Western Europe's place in 2021


def quarter(q, f):
    """a quarter's own columns: euros, like-for-like growth, (from 2026 also 'adjusted' like-for-like growth,) reported growth; a first-quarter release prints both years' euros"""
    first, y, out = q[:2] == "Q1", int(q[3:]), []
    rates = f" {PC}" * (3 if y == 2026 else 2)
    for lab in ("Total Groupe", ZONE):
        m = next(re.finditer(lab + (f" {N} {N}" if first else f" {N}") + rates, text(f)), None)
        assert m, (q, f, lab)
        quote(f, m.group(0))
        out.append([num(x) for x in m.groups()])
    t, w = out
    k = 2 if first else 1
    euros, prior = t[k - 1], Q[f"{q[:2]} {y - 1}"]
    if first:
        assert abs(t[0] - prior) < 0.01, (q, t[0], prior)
    s = {"raw": [euros, prior], "pct": t[-1], "lfl": t[k], "weu": w[k]}
    if y == 2026:
        ADJ[q] = t[k + 1]
    assert abs(s["pct"] - (euros / prior - 1) * 100) < 0.0555, (q, s)
    Q[q] = euros
    SALES[q] = s


for q, f in (("Q4 2021", E21), ("Q1 2022", S122), ("Q2 2022", H122), ("Q3 2022", S322), ("Q4 2022", E22), ("Q1 2023", S123), ("Q2 2023", H123), ("Q3 2023", S323), ("Q4 2023", E23),
             ("Q1 2024", S124), ("Q2 2024", H124), ("Q3 2024", S324), ("Q4 2024", E24), ("Q1 2025", S125), ("Q2 2025", H125), ("Q3 2025", S325), ("Q4 2025", E25),
             ("Q1 2026", S126), ("Q2 2026", H126), ("Q3 2026", S326)):
    quarter(q, f)
LFL = [SALES[q]["lfl"] for q in SALES]
assert LFL == [11.2, 13.5, 13.4, 9.1, 8.1, 13.0, 13.7, 11.1, 6.9, 9.4, 5.3, 3.4, 2.5, 3.5, 2.4, 4.2, 6.0, 7.6, 6.0, 7.2], LFL
for y in YEAR:
    assert abs(sum(Q[f"Q{i} {y}"] for i in (1, 2, 3, 4)) - A[y]["sales"]) < 0.4, y
for f in (S126, H126, S326):                       # the 2026 tables' column heads: like-for-like, adjusted like-for-like, reported
    assert re.search(r"comparables .{0,40}publiées", text(f)[:text(f).index("Par Division Produits Professionnels")][-160:])
quote(S126, "Croissance à données comparables ajustée : croissance à données comparables (+ 7,6 %) ajustée de l’effet net du phasage en amont de la transformation IT")
# the quarter's growth without orders brought forward before changes of IT systems, where a quarter's own release states it
ADJ["Q1 2024"] = grab(S124, "La croissance ajustée à données comparables est forte à # %")
ADJ["Q2 2025"] = grab(H125, r"\+ 2,6 % au premier trimestre à # % au deuxième trimestre")
ADJ["Q3 2025"] = grab(S325, "la croissance à données comparables a continué d'accélérer trimestre après trimestre pour atteindre # % au troisième trimestre")
assert ADJ == {"Q1 2026": 6.7, "Q2 2026": 6.3, "Q3 2026": 7.7, "Q1 2024": 8.1, "Q2 2025": 3.7, "Q3 2025": 4.9}, ADJ

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "Q2 {y} print (first-half sales and results, July)", 2: "Q3 {y} print (nine-month sales, autumn)", 3: "Q4 {y} print (annual sales and results, February)",
        4: "Q1 {n} print (first-quarter sales, spring)"}
WHAT = [("Q4 2021", E21, "annual sales and results", "FY 2021")]
for y, s1, h1, s3, e in ((2022, S122, H122, S322, E22), (2023, S123, H123, S323, E23), (2024, S124, H124, S324, E24), (2025, S125, H125, S325, E25), (2026, S126, H126, S326, None)):
    WHAT += [(f"Q1 {y}", s1, "first-quarter sales", f"FY {y - 1}"), (f"Q2 {y}", h1, "first-half sales and results", f"H1 {y}"),
             (f"Q3 {y}", s3, "nine-month sales", f"H1 {y}")] + ([(f"Q4 {y}", e, "annual sales and results", f"FY {y}")] if e else [])
for quarter_, f, what, per in WHAT:
    qn, y, s, r = int(quarter_[1]), int(quarter_[3:]), SALES[quarter_], RES[per]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    day = RELEASED[f]
    note_ = f"like-for-like sales {s['lfl']:+.1f}% in the quarter as stated (comparable structure and exchange rates); {s['pct']:+.1f}% as reported in the quarter"
    if quarter_ in ADJ:
        note_ += f"; {ADJ[quarter_]:+.1f}% like-for-like once adjusted for orders shifted by changes of IT systems"
    p = {"quarter": quarter_, "fy": y, "q": qn, "published": PUB[f], "source": SID[f], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
         "release_time": F["sources"][SID[f]]["filed"], "raw": {"rev_m": s["raw"][0], "rev_prior_m": s["raw"][1], "results": {k: r[k] for k in ("sales", "gm", "op", "eps")}},
         "sales_b": round(s["raw"][0] / 1000, 4), "sales_pct": s["pct"], "lfl_pct": s["lfl"], "lfl_basis": "quarter", "weu_pct": s["weu"], "fwd_note": note_,
         "period": per, "results_new": qn in (2, 4), "gross_margin": round(m("gm", 0), 2),
         "gross_margin_bp": round((m("gm", 0) - m("gm", 1)) * 100, 1), "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1),
         "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": r["eps_pct"], "shares_m": r["shares_m"], "next_print": NEXT[qn].format(y=y, n=y + 1), "weu_name": "Europe (new zone)"}
    if qn == 4:
        l = f"FY{y % 100:02d}"
        p["fy_actual"] = {"fy": y, "fy_label": l, "eps_normalized": r["eps"][0], "revenue_eur_b": r["sales"][0] / 1000, "shares_m": round(r["shares_m"], 3), **actuals(y),
                          "normalization_note": f"{l} from the annual results release (€{r['eps'][0]:.2f} before non-recurrent items)"}
    F["prints"].append(p)

# ══════════════════════════════════════════════════════════════════
# 4. Objectives: every one of the range is in words, so none fills a field
# ══════════════════════════════════════════════════════════════════
def guide(fy, f, what, frw, en):
    quote(f, frw)
    assert not re.search(r"\d ?%", frw)
    F["guides"].append({"fy": fy, "published": PUB[f], "source": SID[f], "doc": what, "words": frw, "translation": en})


YET = "outperform the market and achieve another year of growth in sales and profits"
RCR = "croissance du chiffre d’affaires et des résultats"
guide(2022, E21, "annual results release 2021", f"surperformer le marché en 2022 et à réaliser une nouvelle année de {RCR}", YET)
guide(2022, S122, "first-quarter 2022 sales release", f"surperformer le marché pour réaliser, en 2022, une nouvelle année de {RCR}", YET)
guide(2022, H122, "first-half results release 2022", f"surperformer le marché pour réaliser, en 2022, une nouvelle année de {RCR}", YET)
guide(2022, S322, "nine-month 2022 sales release", f"surperformer le marché pour réaliser une nouvelle année de {RCR} en 2022", YET)
for f, what in ((E22, "annual results release 2022"), (S123, "first-quarter 2023 sales release"), (H123, "first-half results release 2023")):
    guide(2023, f, what, f"surperformer à nouveau le marché et à réaliser, en 2023, une nouvelle année de {RCR}", YET)
guide(2023, S323, "nine-month 2023 sales release", f"surperformer le marché et à réaliser en 2023 une nouvelle année de {RCR}", YET)
guide(2024, E23, "annual results release 2023", f"le surperformer pour réaliser une nouvelle année de {RCR}", YET)
guide(2024, S124, "first-quarter 2024 sales release", f"le surperformer à nouveau pour réaliser une nouvelle année de {RCR}", YET)
guide(2024, H124, "first-half results release 2024", f"continuer à le surperformer pour réaliser une nouvelle année de {RCR}", YET)
guide(2024, S324, "nine-month 2024 sales release", "réaliser une nouvelle année de croissance du chiffre d’affaires et du résultat d’exploitation", "achieve another year of growth in sales and operating profit")
guide(2025, E24, "annual results release 2024", f"le surperformer à nouveau pour réaliser une nouvelle année de {RCR}. Nous prévoyons une accélération progressive de la croissance", YET + "; a gradual acceleration of growth is expected")
guide(2025, S125, "first-quarter 2025 sales release", f"réaliser une nouvelle année de {RCR}. Nous prévoyons une accélération progressive de la croissance", "achieve another year of growth in sales and profits; a gradual acceleration of growth is expected")
guide(2025, H125, "first-half results release 2025", "réaliser une nouvelle année de croissance de notre chiffre d’affaires ainsi qu’une progression de notre rentabilité", "achieve another year of growth in sales and raise profitability")
guide(2025, S325, "nine-month 2025 sales release", "réaliser une nouvelle année de croissance du chiffre d'affaires et une progression de notre rentabilité", "achieve another year of growth in sales and raise profitability")
guide(2026, E25, "annual results release 2025", "réaliser une nouvelle année de croissance du chiffre d'affaires et des résultats", "achieve another year of growth in sales and profits")
guide(2026, S126, "first-quarter 2026 sales release", "continuer de surperformer et à réaliser une nouvelle année de croissance du chiffre d'affaires et des résultats", "keep outperforming and achieve another year of growth in sales and profits")
guide(2026, H126, "first-half results release 2026", "continuer à surperformer le marché et de réaliser malgré le contexte une nouvelle année de croissance de notre chiffre d’affaires ainsi qu’une progression de notre rentabilité",
      "keep outperforming the market and achieve another year of growth in sales and raise profitability")
guide(2026, S326, "nine-month 2026 sales release", "réaliser une nouvelle année de croissance de notre chiffre d’affaires et de progression de notre rentabilité", "achieve another year of growth in sales and raise profitability")
F["dividends"] += [{"published": PUB[e], "source": SID[e], "annual": DV[y], "note": f"the dividend for {y} the board proposed"} for y, (e, _) in YEAR.items()]

# ══════════════════════════════════════════════════════════════════
# 5. Dated notes (text only, the latest of each kind) and the readings of the live themes
# ══════════════════════════════════════════════════════════════════
def note(kind, f, en, *frs):
    for s in frs:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


for y, (e, _) in YEAR.items():
    if y < 2025:
        d_ = grab(e, "Dividendes Sanofi # #", 0, AT)[0]
        note("sanofi", e, f"Sanofi: its €{d_:,.0f}M dividend is {d_ / PRE[y] * 100:.0f}% of FY{y % 100:02d} pre-tax profit before non-recurrent items (€{PRE[y]:,.0f}M) and part of the EPS used here")
    else:                                          # the 2025 release prints all dividends received in one line
        d_ = grab(e, "Dividendes reçus # #", 0, AT)[0]
        note("sanofi", e, f"Sanofi: its dividend, printed with all dividends received (€{d_:,.0f}M, {d_ / PRE[y] * 100:.0f}% of FY25 pre-tax profit before non-recurrent items of €{PRE[y]:,.0f}M), is part of the EPS used here")
pre0 = fr(3337.0, 1)
for y, f in HALF.items():
    p_ = grab(f, rf"Résultat avant impôt et sociétés mises en (?:équivalence, )?{pre0} {fr(PRE[y - 1], 1)} #")
    pre0 = fr(p_, 1)
    if y < 2026:
        d_ = grab(f, "Dividendes Sanofi # #", 0, AT)[0]
        note("sanofi", f, f"Sanofi: its €{d_:,.0f}M dividend, received in the first half, is {d_ / p_ * 100:.0f}% of H1 {y} pre-tax profit before non-recurrent items (€{p_:,.0f}M) and part of the EPS used here")
    else:
        d_ = grab(f, "Dividendes reçus # #", 0, AT)[0]
        note("sanofi", f, f"Sanofi: its dividend, printed with all dividends received in the first half (€{d_:,.0f}M, {d_ / p_ * 100:.0f}% of H1 {y} pre-tax profit before non-recurrent items of €{p_:,.0f}M), is part of the EPS used here")
STRUCT = "Changes in structure added {v:.1f}% to {what} sales: like-for-like growth leaves them out"
for quarter_, f, _, _ in WHAT:
    qn, y = int(quarter_[1]), quarter_[3:]
    v = grab(f, r"[Ll]['’]effet net de changement de structure est de # %")
    assert v > 0
    note("ysl", f, STRUCT.format(v=v, what={1: "first-quarter ", 2: "first-half ", 3: "nine-month ", 4: ""}[qn] + y))
note("nestle", E21, "The board cancelled the 22,260,000 shares bought back from Nestlé (4% of the capital) with effect from 10 February 2022: the average share count follows only as the reports show it",
     "le Conseil d’Administration a annulé, à effet au 10 février 2022, les 22 260 000 actions L’Oréal qui avaient été rachetées auprès de Nestlé")
note("brand", E21, "L'Oréal has completed the acquisition of Youth to the People, a U.S. skin-care brand (29 December 2021)", "Le 29 décembre, L'Oréal a conclu l’acquisition de Youth to the People")
note("brand", X1, "L'Oréal has agreed to acquire Skinbetter Science, a U.S. skin-care brand sold by physicians (over $95M of sales in the twelve months to July 2022)", "un chiffre d’affaires de plus de 95 millions de dollars sur douze mois glissants au 31 juillet 2022")
note("brand", S322, "L'Oréal has completed the acquisition of Skinbetter Science, a U.S. skin-care brand sold by physicians (14 October 2022)", "Le 14 octobre, L’Oréal a finalisé l’acquisition de Skinbetter Science")
note("brand", X2, "L'Oréal has agreed to acquire the Australian luxury cosmetics brand Aesop from Natura (enterprise value $2.525B, $537M of 2022 sales)", "2,525 milliards de dollars en valeur d’entreprise", "La marque a réalisé des ventes de 537 millions de dollars en 2022")
note("brand", X3, "L'Oréal has completed the acquisition of the luxury cosmetics brand Aesop (30 August 2023)", "avoir finalisé l’acquisition d’Aesop")
note("brand", E24, "L'Oréal has agreed to acquire Gowoonsesang Cosmetics, owner of the Korean skin-care brand Dr.G, from Migros (December 2024; no price or sales given)",
     "la signature d’un accord avec le groupe de distribution suisse Migros pour l’acquisition de sa filiale Gowoonsesang Cosmetics")
note("brand", H125, "L'Oréal has agreed to acquire a majority of Medik8, a British skin-care brand, and Color Wow, a U.S. hair-care brand (June 2025; no price or sales given)",
     "acquérir une participation majoritaire dans la marque britannique de soin de la peau premium Medik8", "acquérir la marque américaine de soin du cheveu de prestige Color Wow")
note("brand", X6, "L'Oréal and Kering have agreed that L'Oréal acquires the perfume house Creed and 50-year beauty licences of Kering's brands for €4B in cash, to be completed in the first half of 2026",
     "s’élève à 4 milliards d'euros, payables en numéraire à la réalisation de l’opération, prévue pour le premier semestre 2026")
note("brand", X8, "L'Oréal has completed the acquisition of Kering Beauté, with the perfume house Creed and 50-year licences for Bottega Veneta and Balenciaga (31 March 2026)", "l’acquisition par L’Oréal de Kering Beauté, incluant la Maison Creed")
note("brand", X9, "L'Oréal has agreed to acquire a majority of Innovist, an Indian group of beauty brands sold online (no price or sales given)", "avoir signé un accord pour acquérir une participation majoritaire au capital d’Innovist")
note("brand", X10, "L'Oréal and Kering have signed the 50-year licence for Gucci beauty, in force from 1 July 2027", "la nouvelle licence entrera en vigueur le 1er juillet 2027")
note("brand", S326, "L'Oréal has completed the acquisition of a majority of Innovist, an Indian group of beauty brands sold online", "Finalisation de l’acquisition en Inde d’une participation majoritaire dans Innovist")
note("qmed", X4, "L'Oréal has bought 10% of Galderma, the dermatology company it half owned until 2014 (amount not disclosed)", "l’acquisition d’une participation de 10 % dans Galderma Group AG", "pour un montant non divulgué")
note("qmed", X7, "L'Oréal is to buy another 10% of Galderma, to hold 20% (amount not disclosed; to be completed in the first quarter of 2026, then accounted for at equity)", "La transaction porte la participation de L’Oréal au capital de Galderma à 20 %",
     "La réalisation de l’opération est prévue pour le premier trimestre 2026", "L'Oréal consolidera sa participation dans Galderma par mise en équivalence")
note("qmed", R25, "L'Oréal completed the purchase of another 10% of Galderma on 10 February 2026 (€4.2B): it holds 20%, accounted for at equity from that day", "a été finalisée le 10 février 2026 pour 4,2 milliards d'euros",
     "L'Oréal consolide cette participation dans Galderma par mise en équivalence")
note("sold", X5, "L'Oréal is to sell about 29.6M Sanofi shares back to Sanofi at €101.50 each (€3B) and will keep 7.2% of its capital: less Sanofi dividend in later EPS, for which no figure is changed",
     "la cession d’environ 29,6 millions d’actions Sanofi à Sanofi à un prix de 101,5 € par action, soit un montant total de 3 milliards d’euros", "L’Oréal détiendra 7,2% du capital de Sanofi")
note("tax", R25, "The exceptional French tax contribution cost L'Oréal €253M in 2025, booked among the non-recurrent items and so outside the EPS used here", "- 253 millions d’euros liés à la contribution exceptionnelle d’impôt")
BB = "The board has decided to buy back up to €500M and 2 million shares in the second half of {y}, to be cancelled: no share count is changed for it"
CAP = "à des rachats d’actions L’Oréal pour un montant maximum de 500 millions d’euros et un nombre maximal d’actions à acquérir de 2 millions"
note("buyback", H122, BB.format(y=2022), "de procéder au cours du deuxième semestre 2022 " + CAP)
note("buyback", H123, BB.format(y=2023), "de procéder au cours du second semestre 2023 " + CAP)
note("buyback", H124, BB.format(y=2024), "de procéder au cours du second semestre 2024 " + CAP)
note("buyback", S125, "L'Oréal is buying back up to €500M and 2 million shares by 30 June 2025, to be cancelled: no share count is changed for it", "d’ici au 30 juin 2025 " + CAP)
note("buyback", S126, "L'Oréal is buying back up to €500M or 2 million shares by 30 June 2026, to be cancelled: no share count is changed for it", "d'ici au 30 juin 2026, pour un montant maximum de 500 millions d'euros ou 2 millions d'actions")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

# each annual document is read for the themes live, or going live, while it is in force
EC = {2021: "e-commerce a accéléré", 2022: "e-commerce est une source de business additionnel", 2023: "e-commerce est une source de business additionnel", 2024: "e-commerce est une source de business additionnel",
      2025: "e-commerce est une source de business additionnel"}
EVW = {2021: "des véhicules électriques, des vélos-cargo", 2022: "les véhicules électriques, les vélos-cargo", 2023: "les véhicules électriques, les vélos-cargo"}
GEN = {2023: "1er service alimenté par l'intelligence artificielle générative", 2024: "La multiplication des contenus générés grâce à des outils d’Intelligence Artificielle (IA) présente certains risques en matière de propriété intellectuelle",
       2025: "La multiplication des contenus générés grâce à des outils d’intelligence artificielle (IA) présente certains risques en matière de propriété intellectuelle"}
READS = []
for y, (_, r) in YEAR.items():
    t, doc = text(r), f"the document d'enregistrement universel {y}"
    n = lambda p: len(re.findall(p, t))
    row = lambda theme, txt, s: READS.append({"theme": theme, "published": PUB[r], "source": SID[r], "applies": False, "text": txt, "searched": s})
    quote(r, "l’utilisation des services Cloud (SaaS, IaaS, PaaS)")
    row("CLOUD", f"{doc} names cloud services only as tools the company itself uses", "cloud, informatique en nuage, infonuagique: every passage read")
    quote(r, EC[y])
    row("ECOMMERCE", f"{doc} names e-commerce only as a growing way to sell its brands, never as a risk to them", "e-commerce, vente en ligne, ventes en ligne, Amazon: every passage read")
    assert not n(r"(?i)\bstreaming\b")
    row("STREAMING", f"{doc} nowhere names streaming", "streaming")
    assert n(r"(?i)accords? de paris|COP ?21") and n("(?i)transition énergétique")
    row("ENERGY_TRANSITION", f"{doc} names the energy transition and the Paris agreement only for its own commitments and costs", "transition énergétique, accord de Paris, COP21")
    assert bool(n(r"(?i)véhicules? électriques?|voitures? électriques?|électromobilité")) == (y in EVW)
    row("EV", f"{doc} " + ("names electric vehicles only for its own deliveries" if y in EVW else "nowhere names electric vehicles"), "véhicule électrique, voiture électrique, électromobilité")
    if y in EVW:
        quote(r, EVW[y])
    assert bool(n(r"(?i)crypto|bitcoin|blockchain")) == (y == 2025)
    if y == 2025:
        quote(r, "Finance : modèles prédictifs, automatisations par les bots, blockchain, cryptomonnaies")
    row("CRYPTO", f"{doc} " + ("names cryptocurrencies only in a list of tools for its finance staff" if y == 2025 else "nowhere names cryptocurrencies"), "crypto, bitcoin, blockchain")
    assert bool(n(r"(?i)GenAI|IA générative|artificielles? génératives?|ChatGPT")) == (y in GEN)
    if y in GEN:
        quote(r, GEN[y])
    row("GENAI", f"{doc} " + {2023: "names generative AI only as a tool the company uses in advertising, advice to consumers and staff training",
                              2024: "names generative AI as a tool the company uses, with risks of false information and to intellectual property, never as a substitute for its products",
                              2025: "names generative AI as a tool the company uses, with risks of false information and to intellectual property, never as a substitute for its products"}.get(y, "nowhere names generative AI"),
        "GenAI, IA générative, intelligence artificielle générative, ChatGPT; every passage on intelligence artificielle that names a risk")
    assert not n(r"\bGLP|(?i:amaigriss|perte de poids|sémaglutide|ozempic)")
    row("GLP1", f"{doc} nowhere names weight-loss drugs", "GLP-1, sémaglutide, amaigrissant, perte de poids; obésité only in a list of staff health campaigns")
F["theme_reads"] += READS

# ══════════════════════════════════════════════════════════════════
# 6. Prices as traded, against the year's high, low and last price of each document
# ══════════════════════════════════════════════════════════════════
LAST = {2021: "31 décembre 2021", 2022: r"30 décembre 2022 \(1\)", 2023: r"29 décembre 2023 \(1\)", 2024: "31 décembre 2024", 2025: "31 décembre 2025"}
PB = {}
for y, day in LAST.items():
    r = YEAR[y][1]
    v = [grab(r, "Cours le plus haut # euros"), grab(r, "Cours le plus bas # euros"), grab(r, f"Cours au {day} # (?i:euros)")]
    dd = [d for d in DAYS if d[:4] == str(y)]
    have = [max(PX[d][0] for d in dd), min(PX[d][1] for d in dd), PX[dd[-1]][2]]
    PB[str(y)] = {"source": SID[r], "high_low_close": v}
    assert all(abs(a - b) < 0.011 for a, b in zip(v[:2], have)), (y, v, have, "the prices are not as traded")
    if abs(v[2] - have[2]) >= 0.011:
        PB[str(y)]["series_ends"] = dd[-1]
F["price_basis_2022_2026"] = {"years": PB, "note": "each year's high, low and last price on Euronext Paris as the annual documents print them"}
F["one_off_tests_2022_2026"] = ONEOFF
F["_doc_2022_2026"] = "2022-2026 appended by retro/generators/or/gen_or_2022.py (retro/README.md, 'OR 2022-2026')."
for k in LISTS:                                    # every earlier fact stands unchanged, in its place
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
    new = [x["published"] for x in F[k][len(BASE[k]):]]
    assert new == sorted(new), (k, "not in date order")
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
order = [k for k in BASE] + [k for k in NEW_KEYS]
out = dump({k: F[k] for k in order})
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_or_2022.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
