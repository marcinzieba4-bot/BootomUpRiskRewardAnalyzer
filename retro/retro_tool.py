#!/usr/bin/env python3
"""
Retrospective (point-in-time) analyses: validate, classify, archive, score.

A retrospective is one directory  archive/retrospective/<TICKER>/<AS_OF>/  holding
model.py — a signal model in the house 6-section format whose every input was
public on AS_OF.  This tool never edits model.py; it only judges and files it.

  run      execute model.py, enforce point-in-time discipline, classify with the
           era-appropriate durability profile, write report.txt + analysis.json,
           update archive/retrospective/index.json
  outcome  HINDSIGHT: what the stock actually did after AS_OF (+6m/+1y/+2y vs SPY
           and the 15%/yr hurdle, which scenario band it landed in).  Written to
           outcome.json, never read back by `run`
  lint     point-in-time checks only, no classification
  index    rebuild index.json from every analysis.json / outcome.json
  series   markdown table of one ticker's retrospectives -> archive/retrospective/<T>/SERIES.md

Point-in-time rules enforced by `run` (errors abort, nothing is written):
  1. every SOURCES[i]["published"] <= AS_OF, and PRICE_DATE <= AS_OF
  2. no anachronism (retro/taxonomy_eras.json) whose first_seen > AS_OF appears in
     model.py, and no ISO date later than AS_OF  (model may whitelist in LINT_ALLOW)
  3. PIT_PROFILE kind is legal in the era: a disruption theme (AI_EXPOSED is the
     GENAI theme) needs theme.live_from <= AS_OF plus cited evidence from SOURCES;
     every theme_watch entry must also be live on AS_OF
  4. CURRENT_PRICE matches the actual close on PRICE_DATE (when prices are reachable)
  Calendar years after AS_OF that are not fiscal-year labels (FY2025 / FY25E) are
  reported as warnings.

Usage
  python3 retro/retro_tool.py run      archive/retrospective/ACN/2023-06-30
  python3 retro/retro_tool.py outcome  archive/retrospective/ACN/2023-06-30
  python3 retro/retro_tool.py lint     archive/retrospective/ACN/2023-06-30
  python3 retro/retro_tool.py index
  python3 retro/retro_tool.py series   ACN
  python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/UNP/2008-01-04
                                       (a series kept out of the archive until it is added)
  run and outcome take several folders: every one is judged, the index is rebuilt once at the end (about 30 seconds
  for staging), and the exit code is non-zero if any folder failed.  --no-index leaves the index alone, for a
  session whose branch is merged later.
"""
import argparse
import contextlib
import csv
import datetime as dt
import glob
import io
import json
import math
import os
import re
import runpy
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from quality_classify import classify, price_state, KIND_LABEL  # noqa: E402

ARCHIVE = os.path.join(ROOT, "archive", "retrospective")
INDEX = os.path.join(ARCHIVE, "index.json")
DEFER_INDEX = False      # main() sets it when one call takes several folders, or with --no-index
TAXONOMY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxonomy_eras.json")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")
REQUIRED_RETURN = 0.15          # the house hurdle used by every signal model
BASE_KINDS = ("DURABLE", "CYCLICAL", "STRUCTURAL", "TURNAROUND", "SPECIAL")


def load_taxonomy():
    with open(TAXONOMY, encoding="utf-8") as fh:
        return json.load(fh)


# ─────────────────────────────────────────────────────────────────────────────
# Model execution
# ─────────────────────────────────────────────────────────────────────────────
def load_model(folder):
    path = os.path.join(folder, "model.py")
    if not os.path.exists(path):
        sys.exit(f"no model.py in {folder}")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        g = runpy.run_path(path, run_name="__retro__")
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    for k in ("TICKER", "AS_OF", "PRICE_DATE", "CURRENT_PRICE", "SOURCES", "PIT_PROFILE", "RESULT"):
        if k not in g:
            sys.exit(f"{path}: missing required constant {k}")
    return g, buf.getvalue(), src


# ─────────────────────────────────────────────────────────────────────────────
# Point-in-time checks
# ─────────────────────────────────────────────────────────────────────────────
def pit_checks(g, src, tax):
    """Return (errors, warnings)."""
    errs, warns = [], []
    as_of = g["AS_OF"]
    allow = {a.lower() for a in g.get("LINT_ALLOW", [])}

    # 1. sources and price date
    ids = set()
    for s in g["SOURCES"]:
        ids.add(s["id"])
        if s["published"] > as_of:
            errs.append(f"source {s['id']} published {s['published']} after AS_OF {as_of}")
    if g["PRICE_DATE"] > as_of:
        errs.append(f"PRICE_DATE {g['PRICE_DATE']} after AS_OF {as_of}")

    # 2. anachronisms and future dates in the model text
    for t in tax["anachronisms"]["terms"]:
        if t["first_seen"] > as_of and t["term"].lower() not in allow:
            if re.search(r"(?<![\w-])" + re.escape(t["term"]) + r"(?![\w-])", src, re.I):
                errs.append(f"anachronism '{t['term']}' (first seen {t['first_seen']}) in a {as_of} analysis")
    for d in sorted(set(re.findall(r"\b(?:19|20)\d\d-[01]\d-[0-3]\d\b", src))):
        if d > as_of and d not in allow:
            errs.append(f"date {d} is after AS_OF {as_of}")
    years = sorted({m.group(1) for m in re.finditer(r"(?<![\w-])((?:19|20)\d\d)(?![\d-])(?!E\b)", src)
                    if src[max(0, m.start() - 2): m.start()] != "FY"})
    late = [y for y in years if y > as_of[:4] and y not in allow]
    if late:
        warns.append(f"calendar year(s) {', '.join(late)} after {as_of[:4]} outside FY labels — make sure they are forecasts")

    # 3. era-legal durability profile
    p = g["PIT_PROFILE"]
    themes = tax["themes"]
    kind, theme = p.get("kind"), p.get("theme")
    if kind == "AI_EXPOSED":
        theme = theme or "GENAI"
    if kind not in BASE_KINDS + ("AI_EXPOSED", tax["disruption_kind"]):
        errs.append(f"unknown kind {kind}")
    if kind in ("AI_EXPOSED", tax["disruption_kind"]):
        if theme not in themes:
            errs.append(f"kind {kind} needs a theme from taxonomy_eras.json, got {theme}")
        else:
            th = themes[theme]
            if th["live_from"] > as_of:
                errs.append(f"theme {theme} only live from {th['live_from']}; cannot classify a {as_of} analysis under it")
            cited = [e for e in p.get("evidence", []) if e in ids]
            if not cited:
                errs.append(f"theme {theme} assigned without point-in-time evidence (PIT_PROFILE.evidence -> SOURCES ids)")
    for w in p.get("theme_watch", []):
        th = themes.get(w.get("theme"))
        if th is None:
            errs.append(f"theme_watch names unknown theme {w.get('theme')}")
        elif th["live_from"] > as_of:
            errs.append(f"theme_watch {w['theme']} not live until {th['live_from']}")
    if not 1 <= int(p.get("risk", 0)) <= 5:
        errs.append("PIT_PROFILE.risk must be 1..5")
    return errs, warns


# ─────────────────────────────────────────────────────────────────────────────
# Prices (Yahoo chart API, cached; used for the as-of price check and outcomes)
# ─────────────────────────────────────────────────────────────────────────────
def correct_adr_quotes(symbol, data):
    """Repair a vendor symbol collision in a newly decoded chart, leaving the cache intact.

    DTEGY contains the OHLC and volume series of Dynatrace (DT) over
    2019-10-16 through 2019-10-31. The replacement ADR prices are split-only
    OHLC. The vendor-adjusted total-return column has no reliable substitute.
    """
    if symbol != "DTEGY":
        return data
    path = os.path.join(ROOT, "retro", "generators", "dtegy", "adr_october_2019.csv")
    with open(path, newline="", encoding="utf-8") as fh:
        fixes = {r["date"]: r for r in csv.DictReader(fh)}
    if len(fixes) != 12 or min(fixes) != "2019-10-16" or max(fixes) != "2019-10-31":
        raise ValueError("Check the October 2019 DTEGY quote bridge")
    quote = data["indicators"]["quote"][0]
    offset = data["meta"]["gmtoffset"]
    for i, t in enumerate(data["timestamp"]):
        day = dt.datetime.fromtimestamp(t + offset, dt.timezone.utc).date().isoformat()
        if day not in fixes:
            continue
        row = fixes.pop(day)
        for key in ("open", "high", "low", "close"):
            quote[key][i] = float(row[key])
        if "volume" in quote:
            quote["volume"][i] = round(float(row["volume_millions"]) * 1_000_000)
        for series in data["indicators"].get("adjclose", []):
            series["adjclose"][i] = None
    if fixes:
        raise ValueError(f"Missing DTEGY trading dates {sorted(fixes)}")
    return data


# Factors Yahoo has divided a European series by without listing an event: symbol -> (first day on the new basis, factor, whether Yahoo's
# dividends before that day are still the declared amounts).
UNLISTED_FACTORS = {
    "SAN.PA": (("2022-05-06", 1.005463, True),),
    "SIE.DE": (("2013-07-08", 1.03196, True), ("2020-09-28", 1.109312, True)),
    "MBG.DE": (("2021-12-10", 1.202288, True),),
    "SU.PA": (("2007-03-12", 1.012041, False),),
}


def add_unlisted_factor(symbol, data):
    """Give a series the split events its closes need and Yahoo does not list, in the decoded chart only (the cache stays intact).

    Without them split_factor() cannot give the close as traded. Dividends that Yahoo keeps at the declared amounts are put on the basis of the
    closes here. A factor only recovers the price printed on the day; what it stands for is no fact for an earlier model.

    SAN.PA: Sanofi distributed EUROAPI shares to its holders with an ex-date of 2022-05-06. Times the factor, the closes are whole cents and the
    yearly highs and lows are those of the 20-Fs (retro/README.md, "SNW").
    SIE.DE: OSRAM Licht (2013-07-08) and Siemens Energy (2020-09-28). Times the factors, all 4,783 closes from 2002 to 2020-09-25 are whole cents,
    and so are the 1,590 after it as they stand. Closes before 2001-04-30 are also divided by 1.5 for that day's 3-for-2 split, which Yahoo does not
    list either. It is not added: the 20-Fs from FY2001 on restate earlier prices and EPS for it, so both are on one basis for any date from 2002.
    MBG.DE: Daimler Truck (2021-12-10). Times the factor, all 5,872 closes from 1999 are whole cents or half cents (the tick of those years).
    SU.PA: a factor before 2007-03-12. Times it (and the 2-for-1 of 2011, which Yahoo lists), all closes from 2000 are whole cents. Yahoo's
    dividends before that day are already on the basis of the closes.
    """
    if symbol not in UNLISTED_FACTORS:
        return data
    offset = data["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + offset, dt.timezone.utc).date().isoformat()
    events = data.setdefault("events", {})
    listed = [day(v["date"]) for v in events.get("splits", {}).values()]
    for ex, factor, declared in UNLISTED_FACTORS[symbol]:
        if any(abs((dt.date.fromisoformat(d) - dt.date.fromisoformat(ex)).days) <= 55 for d in listed):
            raise ValueError(f"Yahoo now lists a {symbol} factor itself ({listed}): remove this correction")
        stamp = [t for t in data["timestamp"] if day(t) == ex]
        if len(stamp) != 1:
            raise ValueError(f"No {symbol} trading day on {ex}")
        if declared:
            for v in events.get("dividends", {}).values():
                if day(v["date"]) < ex:
                    v["amount"] /= factor
        events.setdefault("splits", {})[str(stamp[0])] = {"date": stamp[0], "numerator": factor, "denominator": 1,
                                                          "splitRatio": f"{factor}:1"}
    return data


# A distribution Yahoo books as a split at a factor that is not what the holders received: symbol -> (ex-date, factor listed, factor by the closes)
MISSTATED_FACTORS = {"RTX": ("2020-04-03", 1.589, 1.6954)}


def restate_factor(symbol, data):
    """Set a factor Yahoo misstates to the value distributed, in the decoded chart only (the cache stays intact).

    Quotes and dividends before the day are rescaled with it, so every close as traded stays what it was; only returns that cross the day change.
    RTX: United Technologies distributed one Carrier share and half an Otis share on 2020-04-03. Yahoo books 1.589. The closes of 2020-04-02 are
    $86.01, and $13.28 and $44.00 when issued: 86.01 / (86.01 - 13.28 - 22.00) = 1.6954. The company's total-return index confirms it. The 10-K for
    2020 (0000101829-21-000008) prints -16.73% for the year; this factor gives -16.7%, Yahoo's -21.9%. Scoring only.
    """
    if symbol not in MISSTATED_FACTORS:
        return data
    ex, listed, factor = MISSTATED_FACTORS[symbol]
    offset = data["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + offset, dt.timezone.utc).date().isoformat()
    hits = [v for v in data.get("events", {}).get("splits", {}).values() if day(v["date"]) == ex]
    if len(hits) != 1 or abs(hits[0]["numerator"] / hits[0]["denominator"] - listed) > 1e-6:
        raise ValueError(f"Yahoo's {symbol} list no longer holds exactly one factor of {listed} on {ex} ({hits}): review this correction")
    scale = listed / factor
    before = [day(t) < ex for t in data["timestamp"]]
    for key in ("open", "high", "low", "close"):
        series = data["indicators"]["quote"][0][key]
        data["indicators"]["quote"][0][key] = [x * scale if b and x is not None else x for x, b in zip(series, before)]
    for v in data["events"].get("dividends", {}).values():
        if day(v["date"]) < ex:
            v["amount"] *= scale
    hits[0].update(numerator=factor, denominator=1, splitRatio=f"{factor}:1")
    return data


# Dividends in Yahoo's lists that the company never paid: symbol -> (ex-date, amount as Yahoo lists it)
UNPAID_DIVIDENDS = {"ENI.MI": ("2010-10-18", 0.3625), "SIE.DE": ("2010-02-08", 0.5341)}


def drop_unpaid_dividend(symbol, data):
    """Take one dividend the company never paid out of Yahoo's list, in the decoded chart only (the cache stays intact).

    ENI.MI: Yahoo lists EUR 0.50 (2010-05-24), EUR 0.50 (2010-09-20) and EUR 0.3625 (2010-10-18) for 2010. Eni's 20-F for FY2010 (EN33 in
    retro/facts/ENI.json) prints EUR 3,622M of dividends paid to its shareholders in 2010, EUR 1.00 on each of 3,622M shares, and a dividend of EUR 1.00
    for the year; the releases of 2010-02-12 and 2010-07-28 (EN22, EN28) give the two payments of EUR 0.50. EUR 0.3625 is EUR 0.50 less
    27.5%. Scoring only: no model reads dividends from Yahoo (retro/README.md, "ENI 2010-2013").
    SIE.DE: Yahoo lists EUR 1.60 (2010-01-27) and EUR 0.534 (2010-02-08). The interim report for the six months to 2010-03-31 (6-K
    0000950123-10-042522 of 2010-05-03) gives one dividend, EUR 1.60 a share for fiscal 2009, and EUR 1.388 billion paid to shareholders in the six
    months, which is EUR 1.60 on some 867M shares. Scoring only.
    """
    if symbol not in UNPAID_DIVIDENDS:
        return data
    ex, amount = UNPAID_DIVIDENDS[symbol]
    offset = data["meta"]["gmtoffset"]
    divs = data.get("events", {}).get("dividends", {})
    hits = [k for k, v in divs.items() if dt.datetime.fromtimestamp(v["date"] + offset, dt.timezone.utc).date().isoformat() == ex]
    if len(hits) != 1 or abs(divs[hits[0]]["amount"] - amount) > 1e-3:
        raise ValueError(f"Yahoo's {symbol} list no longer holds exactly one dividend of {amount} on {ex} "
                         f"({[divs[k]['amount'] for k in hits]}): review this correction")
    del divs[hits[0]]
    return data


# Payments to holders that Yahoo's dividend lists lack: symbol -> (ex-date, amount on the basis of the closes, first and last day searched for a listing)
UNLISTED_DIVIDENDS = {
    "SHEL": (("2022-02-17", 0.48, "2022-02-01", "2022-03-31"),),
    "ASML.AS": (("2012-11-26", 9.18 * 100 / 77, "2012-11-01", "2012-12-31"),),
}


def add_unlisted_dividend(symbol, data):
    """Add the payments of UNLISTED_DIVIDENDS that Yahoo's list lacks, in the decoded chart only (the cache stays intact). Scoring only: no model reads
    dividends from Yahoo, and the sources are dated after models they would touch, so they are in no fact sheet for those dates.

    SHEL: Shell's interim dividend for the fourth quarter of 2021 was US$ 0.24 per ordinary share, $0.48 an ADS, with an ex-date of 2022-02-17 for the
    ADSs (6-K 0001171843-22-000724 of 2022-02-03). Yahoo goes from 2021-11-10 to 2022-05-19 without it. Its other 27 dividends with ex-dates in 2018-2024
    have the amounts and dates that Shell's announcements give (retro/README.md, "SHEL 2018-2021").
    ASML.AS: on 2012-11-24 ASML repaid EUR 9.18 of capital on each ordinary share and exchanged each 100 for 77 (20-F 0001193125-13-053249 of 2013-02-13).
    Yahoo books the exchange as a 77:100 factor on 2012-11-26, the first trading day after it, and not the payment: EUR 9.18 on each old share is
    EUR 9.18 / 0.77 on the basis of the closes. The closes agree: (44.60 - 9.18) / 0.77 = 46.00 against 45.88 on 2012-11-26.
    """
    offset = data["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + offset, dt.timezone.utc).date().isoformat()
    for ex, amount, first, last in UNLISTED_DIVIDENDS.get(symbol, ()):
        divs = data.setdefault("events", {}).setdefault("dividends", {})
        listed = [(day(v["date"]), v["amount"]) for v in divs.values() if first <= day(v["date"]) <= last]
        if listed:
            raise ValueError(f"Yahoo now lists a {symbol} dividend around {ex} itself ({listed}): review this correction")
        stamp = [t for t in data["timestamp"] if day(t) == ex]
        if len(stamp) != 1:
            raise ValueError(f"No {symbol} trading day on {ex}: review this correction")
        divs[str(stamp[0])] = {"amount": amount, "date": stamp[0]}
    return data


# One dividend in Yahoo's list that is not the amount the company declared: symbol -> (ex-date, amount listed, amount declared)
MISSTATED_DIVIDENDS = {
    "FER.MC": (("2023-07-05", 0.244, 0.2871),),
    "ETN": (("2020-05-13", 0.073, 0.73),),
    "SU.PA": (("2014-05-14", 2.292, 1.87), ("2018-05-02", 0.19, 2.20)),
    "ASML.AS": (("2008-04-07", 0.275974, 0.25 * 100 / 77), ("2010-03-26", 0.220779, 0.20 * 100 / 77), ("2011-04-26", 0.441558, 0.40 * 100 / 77)),
}


def gross_dividend(symbol, data):
    """Set each dividend that Yahoo's list misstates to the declared gross amount, in the decoded chart only (the cache stays intact).

    FER.MC: Ferrovial SE announced a flexible dividend of EUR 0.2871 a share with an ex-date of 2023-07-05 (CNMV, other relevant information no. 23203 of
    2023-06-22, FR131 in retro/facts/FER.json). Yahoo lists EUR 0.244 on that day: 85% of it, net of the 15% Dutch withholding tax. Yahoo's other amounts
    equal the company's gross ones. Scoring only: no model reads dividends from Yahoo (retro/README.md, "FER 2022-2026").
    ETN: Eaton's 10-Q for the second quarter of 2020 (0001551182-20-000167 of 2020-07-29) prints cash dividends declared of $0.73 per ordinary share for
    the quarter and $1.46 for the half. Yahoo lists $0.073. Scoring only.
    SU.PA: Schneider Electric's release of 2014-05-07 on its shareholders' meeting (FCECO033504_20140507.pdf on echanges.dila.gouv.fr) states a dividend
    of EUR 1.87 a share, payable on 2014-05-19; Yahoo lists EUR 2.292. The Annual Report 2018 (se.com) states EUR 2.20 a share paid in 2018 for 2017;
    Yahoo lists EUR 0.19. Scoring only.
    ASML.AS: ASML's 20-F for 2011 (0001193125-12-058548) prints dividends of EUR 0.25, 0.20 and 0.40 a share for 2007, 2009 and 2010; they were paid in
    May 2008 (20-F 0001156973-09-000036), April 2010 (0000950123-11-013996) and 2011 (EUR 172.6 million). Yahoo lists 85% of each, net of the 15% Dutch
    withholding tax, on the basis of its closes, which the 77-for-100 exchange of November 2012 divides by 0.77. The other amounts are gross. Scoring only.
    """
    offset = data["meta"]["gmtoffset"]
    divs = data.get("events", {}).get("dividends", {})
    for ex, listed, gross in MISSTATED_DIVIDENDS.get(symbol, ()):
        hits = [k for k, v in divs.items() if dt.datetime.fromtimestamp(v["date"] + offset, dt.timezone.utc).date().isoformat() == ex]
        if len(hits) != 1 or abs(divs[hits[0]]["amount"] - listed) > 1e-3:
            raise ValueError(f"Yahoo's {symbol} list no longer holds exactly one dividend of {listed} on {ex} "
                             f"({[divs[k]['amount'] for k in hits]}): review this correction")
        divs[hits[0]]["amount"] = gross
    return data


def chart(symbol):
    """The cached Yahoo chart result for the full history (from 1990; prices split-adjusted, with dividends and splits)."""
    if symbol == "EA":
        # After the take-private Yahoo returns only the final close.
        if __package__:
            from .ea_prices import chart as ea_chart
        else:
            # Isolated CLI runs omit the script directory from sys.path.
            here = os.path.dirname(os.path.abspath(__file__))
            if here not in sys.path:
                sys.path.insert(0, here)
            from ea_prices import chart as ea_chart
        return ea_chart(CACHE)
    os.makedirs(CACHE, exist_ok=True)
    fp = os.path.join(CACHE, f"{symbol.replace('^', '_')}.json")
    if not os.path.exists(fp) or (dt.datetime.now().timestamp() - os.path.getmtime(fp)) > 86400:
        url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(symbol)}"
               f"?period1=631152000&period2={int(dt.datetime.now().timestamp())}&interval=1d&events=div%7Csplit")
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r, open(fp, "wb") as fh:
            fh.write(r.read())
    with open(fp, encoding="utf-8") as fh:
        data = json.load(fh)["chart"]["result"][0]
    for repair in (correct_adr_quotes, drop_unpaid_dividend, restate_factor, add_unlisted_factor, add_unlisted_dividend, gross_dividend):
        data = repair(symbol, data)
    return data


def split_factor(d, date):
    """How many of today's shares one share held on `date` became: the product of the splits after it.
    Yahoo prices are split-adjusted; multiplying by this gives the price as traded on the day (UNP 2008: x4)."""
    off = d["meta"]["gmtoffset"]
    f = 1.0
    for v in d.get("events", {}).get("splits", {}).values():
        if dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() > date:
            f *= v["numerator"] / v["denominator"]
    return f


def add_sandoz_distribution(symbol, data, divs):
    """Add the Sandoz spin-off to the dividend list of NVS, for scoring only (the cache and chart() stay as they are).

    Novartis distributed Sandoz Group AG on 2023-10-04, "with each holder receiving one Sandoz share for every five Novartis shares or one Sandoz
    ADR for every five Novartis ADRs, held at the close of business on October 3, 2023" (Form 6-K of 2023-10-04, 0001171843-23-006034; NT90 in
    retro/facts/NOT.json). Yahoo books no factor, split or dividend for it, so a return across that day would lack its value. The amount is the
    first close of the Sandoz ADR (Yahoo's SDZNY, $26.52 on 2023-10-04) divided by five. No model reads this list (retro/README.md, "NOT 2022-2026").
    """
    if symbol != "NVS":
        return divs
    ex, amount = "2023-10-04", 26.52 / 5
    day = lambda t: dt.datetime.fromtimestamp(t + data["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
    listed = [day(v["date"]) for kind in data.get("events", {}).values() for v in kind.values()]
    if any("2023-09-25" <= d <= "2023-10-15" for d in listed):
        raise ValueError(f"Yahoo now lists an NVS event near {ex} itself: review this correction")
    return sorted(divs + [(ex, amount)])


def fetch_prices(symbol, as_traded=False):
    """{date: close} and [(ex_date, amount)] for the full history. as_traded undoes later splits, so a close is the
    price printed that day (point in time); returns are computed on the split-adjusted series."""
    d = chart(symbol)
    off = d["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    closes = {day(t): c for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c is not None}
    if as_traded:
        closes = {k: c * split_factor(d, k) for k, c in closes.items()}
    divs = sorted((day(v["date"]), v["amount"]) for v in d.get("events", {}).get("dividends", {}).values())
    return closes, add_sandoz_distribution(symbol, d, divs)


def close_on_or_before(closes, date):
    ds = [d for d in closes if d <= date]
    return (max(ds), closes[max(ds)]) if ds else (None, None)


def add_months(date, months):
    y, m = divmod(int(date[:4]) * 12 + int(date[5:7]) - 1 + months, 12)
    return f"{y:04d}-{m + 1:02d}-{min(int(date[8:]), 28 if m + 1 == 2 else 30):02d}"


# ─────────────────────────────────────────────────────────────────────────────
# Classification with the point-in-time profile
# ─────────────────────────────────────────────────────────────────────────────
def retro_classify(entry, profile, tax):
    kind, theme = profile["kind"], profile.get("theme")
    if kind == "AI_EXPOSED":
        theme = "GENAI"
    themed = kind == tax["disruption_kind"]
    q = classify(entry, profile=("AI_EXPOSED" if themed else kind, int(profile["risk"]), profile["why"]))
    if themed:      # the AI_EXPOSED class family, relabelled for the era's theme
        label = tax["themes"][theme]["label"]
        for k in ("quality_class", "quality_label"):
            q[k] = q[k].replace("AI-", f"{label}-")
        q["quality_note"] = q["quality_note"].replace(KIND_LABEL["AI_EXPOSED"], f"{label}-exposed franchise")
        q["business_kind"] = kind
    q["theme"] = theme
    return q


def cmd_run(folder, offline=False):
    tax = load_taxonomy()
    g, report, src = load_model(folder)
    errs, warns = pit_checks(g, src, tax)
    if not offline:
        try:
            closes, _ = fetch_prices(g.get("YAHOO_SYMBOL", g["TICKER"]), as_traded=True)
            _, actual = close_on_or_before(closes, g["PRICE_DATE"])
            if actual is None or abs(actual / g["CURRENT_PRICE"] - 1) > 0.005:
                errs.append(f"CURRENT_PRICE {g['CURRENT_PRICE']} != actual close {actual} on {g['PRICE_DATE']}")
        except OSError as e:
            warns.append(f"price check skipped ({e})")
    for w in warns:
        print(f"WARNING: {w}")
    if errs:
        for e in errs:
            print(f"ERROR: {e}")
        sys.exit("point-in-time validation failed — nothing written")

    entry = dict(g["RESULT"], report=report)
    q = retro_classify(entry, g["PIT_PROFILE"], tax)
    # the classifier re-parses the narrative; it must agree with the model's own numbers
    r = g["RESULT"]
    agree = lambda a, b, tol: a == b or abs(a - b) < tol      # Ratio B is inf when the price is above the BULL case
    assert agree(q["_rb"], r["ratio_b"], 0.01) and agree(q["_adj"], r["adj_gap"], 0.01), (q, r)
    assert q["_cons"] is not None and abs(q["_cons"] - r["cons_return_2yr"]) < 0.1, (q, r)

    robustness = r.get("robustness") or []
    for row in robustness:     # same price rules as the live site, one variant at a time
        row["price_state"] = price_state(row["ratio_b"], row["epp_gap_pct"], row["adj_gap"],
                                         row.get("cons_return_2yr"), row["verdict"])
    analysis = {
        "_doc": "Point-in-time retrospective. Every input was public on as_of; see sources. "
                "Hindsight lives only in outcome.json.",
        "ticker": g["TICKER"], "company": r.get("company"), "as_of": g["AS_OF"],
        "price_date": g["PRICE_DATE"], "price": g["CURRENT_PRICE"],
        "methodology": g.get("METHODOLOGY", ""),
        "pit_profile": g["PIT_PROFILE"],
        "classification": {k: v for k, v in q.items() if not k.startswith("_")},
        "legacy_signal_short": r["signal_short"], "legacy_signal": r["signal"],
        "metrics": {k: r[k] for k in ("ratio_b", "ratio_b_fmt", "epp", "epp_gap_pct", "epp_adj",
                                      "proxy_composite", "sca", "adj_composite", "market_composite",
                                      "adj_gap", "valuation", "cons_return_2yr", "scenarios") if k in r},
        "robustness": robustness,
        "robustness_price_states": sorted({row["price_state"] for row in robustness}),
        "summary": r["summary"],
        "sources": g["SOURCES"],
        "warnings": warns,
        "generated": dt.date.today().isoformat(),
    }
    with open(os.path.join(folder, "report.txt"), "w", encoding="utf-8") as fh:
        fh.write(report)
    with open(os.path.join(folder, "analysis.json"), "w", encoding="utf-8") as fh:
        json.dump(analysis, fh, ensure_ascii=False, indent=1)
    if not DEFER_INDEX:
        cmd_index()
    print(f"{g['TICKER']} @ {g['AS_OF']}: {q['quality_label']}  "
          f"[{q['business_kind']}/{q['obsolescence_risk']}, price {q['price_state']}, model tier {r['signal_short']}]")


# ─────────────────────────────────────────────────────────────────────────────
# Outcome (hindsight)
# ─────────────────────────────────────────────────────────────────────────────
def total_return(closes, divs, start, end):
    d0, p0 = close_on_or_before(closes, start)
    d1, p1 = close_on_or_before(closes, end)
    cash = sum(a for d, a in divs if d0 < d <= d1)
    return d1, p1, (p1 + cash) / p0 - 1, cash


def att_cash(chart_data, divs):
    """Match T cash to the share basis of the closes before computing returns.

    The vendor reports original dollars, even before the WarnerMedia factor,
    and rounds the later $0.2775 rate to $0.278. Keep the actual ex-dates.
    The dividend schedule is used only when scoring the frozen reports.
    """
    with open(os.path.join(ROOT, "retro", "facts", "T.json"), encoding="utf-8") as fh:
        rates = json.load(fh)["dividends"]
    fixed = []
    for day, amount in divs:
        if "2008-01-01" <= day <= "2026-12-18":
            rate = max((r for r in rates if r["published"] <= day), key=lambda r: r["published"])["quarterly"]
            factor = split_factor(chart_data, day)
            # Also accept a future feed that has already converted the cash.
            if min(abs(amount - rate), abs(amount * factor - rate)) > .00051:
                raise ValueError(f"T dividend on {day} differs from the public rate")
            amount = rate / factor
        fixed.append((day, amount))
    return fixed


def cmd_outcome(folder):
    with open(os.path.join(folder, "analysis.json"), encoding="utf-8") as fh:
        a = json.load(fh)
    g, _, _ = load_model(folder)
    closes, divs = fetch_prices(g.get("YAHOO_SYMBOL", a["ticker"]))
    if a["ticker"] == "T":
        divs = att_cash(chart("T"), divs)
    bc, bd = fetch_prices(g.get("BENCHMARK", "SPY"))
    as_of, today = a["as_of"], max(closes)
    # prices and dividends on the AS_OF share basis, like the model's own price (UNP 2008: x4 for two later 2:1 splits)
    f = split_factor(chart(g.get("YAHOO_SYMBOL", a["ticker"])), as_of)
    closes, divs = {d: c * f for d, c in closes.items()}, [(d, v * f) for d, v in divs]
    horizons = {}
    for label, months in (("6m", 6), ("1y", 12), ("2y", 24), ("3y", 36)):
        end = add_months(as_of, months)
        if end > today:
            continue
        d1, p1, tr, cash = total_return(closes, divs, as_of, end)
        _, _, btr, _ = total_return(bc, bd, as_of, end)
        horizons[label] = {"date": d1, "price": round(p1, 2), "dividends": round(cash, 2),
                           "total_return_pct": round(tr * 100, 1),
                           "benchmark_total_return_pct": round(btr * 100, 1),
                           "excess_pct": round((tr - btr) * 100, 1),
                           "hurdle_pct": round(((1 + REQUIRED_RETURN) ** (months / 12) - 1) * 100, 1)}
    window = sorted(d for d in closes if as_of < d <= add_months(as_of, 24))
    if not window:       # the newest date: no close after AS_OF yet, so nothing to score
        print(f"{a['ticker']} @ {as_of}: no close after AS_OF yet; no outcome written")
        return
    path = [closes[d] for d in window]
    peak, mdd = a["price"], 0.0
    for p in path:
        peak = max(peak, p)
        mdd = min(mdd, p / peak - 1)
    hi = max(window, key=lambda d: closes[d])
    lo = min(window, key=lambda d: closes[d])
    # a single 2-year endpoint is hostage to that day's price; the average price over
    # months 12-24 is the endpoint-robust read (price return, dividends excluded)
    late = [closes[d] for d in window if d > add_months(as_of, 12)]
    out = {"_doc": "HINDSIGHT — computed after the fact from market data; not an input to the analysis.",
           "ticker": a["ticker"], "as_of": as_of, "computed": dt.date.today().isoformat(),
           "data_source": f"Yahoo Finance daily closes + dividends ({a['ticker']}, benchmark {g.get('BENCHMARK', 'SPY')})",
           "horizons": horizons,
           "within_2y": {"high": {"date": hi, "price": round(closes[hi], 2)},
                         "low": {"date": lo, "price": round(closes[lo], 2)},
                         "max_drawdown_pct": round(mdd * 100, 1),
                         "return_to_avg_price_m12_m24_pct": round((sum(late) / len(late) / a["price"] - 1) * 100, 1) if late else None}}
    if a["ticker"] == "EA":
        out["data_source"] = chart("EA")["meta"]["source"] + ". Benchmark SPY via Yahoo Finance."
    if a["ticker"] == "DTEGY" and "2016-10-16" <= as_of <= "2019-10-31":
        out["data_source"] += ". DTEGY quotes for October 16–31, 2019 from Macrotrends."
    if a["ticker"] == "T":
        out["data_source"] = ("Yahoo Finance T closes and ex-dates, SPY closes and dividends. "
                              "AT&T declared rates in the 2008-2026 ledger on the same share basis as the closes.")
    sc = a["metrics"].get("scenarios")
    if sc and "2y" in horizons:
        p2 = horizons["2y"]["price"]
        out["scenario_landing_2y"] = min(sc, key=lambda k: abs(sc[k]["price"] - p2))
    if "2y" in horizons:
        h, ps = horizons["2y"], a["classification"]["price_state"]
        if ps == "RICH":
            expect, hit = "RICH: should miss the hurdle and lag the benchmark", h["total_return_pct"] < h["hurdle_pct"] and h["excess_pct"] < 0
        elif ps == "CHEAP":
            expect, hit = "CHEAP: should clear the hurdle or beat the benchmark", h["total_return_pct"] >= h["hurdle_pct"] or h["excess_pct"] > 0
        else:
            expect, hit = "FAIR: should land within +/-15pp of the benchmark", abs(h["excess_pct"]) <= 15
        out["call_check_2y"] = {"expectation": expect, "hit": bool(hit)}
    # how the durability call drifted between AS_OF and today's live profile
    try:
        with open(os.path.join(ROOT, "data", "business_profiles.json"), encoding="utf-8") as fh:
            today_p = json.load(fh)["profiles"].get(a["ticker"])
    except (OSError, ValueError, KeyError):
        today_p = None
    if today_p:
        then = a["pit_profile"]
        out["profile_drift"] = {"then": {"kind": then["kind"], "risk": then["risk"]},
                                "today": {k: today_p[k] for k in ("kind", "risk", "why", "reviewed") if k in today_p}}
    with open(os.path.join(folder, "outcome.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    if not DEFER_INDEX:
        cmd_index()
    print(json.dumps(out, indent=1))


# ─────────────────────────────────────────────────────────────────────────────
# Index
# ─────────────────────────────────────────────────────────────────────────────
def cmd_index():
    rows = []
    for fp in sorted(glob.glob(os.path.join(ARCHIVE, "*", "*", "analysis.json"))):
        with open(fp, encoding="utf-8") as fh:
            a = json.load(fh)
        c, m = a["classification"], a["metrics"]
        row = {"ticker": a["ticker"], "as_of": a["as_of"], "company": a.get("company"),
               "price": a["price"], "class": c["quality_class"], "kind": c["business_kind"],
               "theme": c.get("theme"), "risk": c["obsolescence_risk"], "price_state": c["price_state"],
               "legacy_tier": a["legacy_signal_short"], "ratio_b": m.get("ratio_b"),
               "epp_gap_pct": m.get("epp_gap_pct"), "adj_gap": m.get("adj_gap"),
               "cons_return_2yr": m.get("cons_return_2yr"),
               "path": os.path.relpath(os.path.dirname(fp), ROOT), "generated": a["generated"],
               "outcome": None}
        op = os.path.join(os.path.dirname(fp), "outcome.json")
        if os.path.exists(op):
            with open(op, encoding="utf-8") as fh:
                o = json.load(fh)
            row["outcome"] = {"hindsight": True,
                              **{f"tr_{k}": v["total_return_pct"] for k, v in o["horizons"].items()},
                              **{f"excess_{k}": v["excess_pct"] for k, v in o["horizons"].items()},
                              "avg_m12_m24": o["within_2y"].get("return_to_avg_price_m12_m24_pct"),
                              "scenario_landing_2y": o.get("scenario_landing_2y"),
                              "call_hit_2y": (o.get("call_check_2y") or {}).get("hit")}
        rows.append(row)
    os.makedirs(ARCHIVE, exist_ok=True)
    write_index(rows)
    return rows


def write_index(rows):
    """One entry per line: indented, the file nears GitHub's limit of 100 MiB at 140,000 entries."""
    head = {"_doc": "Index of point-in-time retrospective analyses (retro/retro_tool.py). "
                    "'outcome' is hindsight and is filled in separately.",
            "updated": dt.date.today().isoformat(), "count": len(rows)}
    with open(INDEX, "w", encoding="utf-8") as fh:
        fh.write("{\n" + "".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n" for k, v in head.items()) + ' "entries": [')
        fh.write(",".join("\n  " + json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows))
        fh.write("\n ]\n}\n")


def set_archive(path):
    """Point index/series at another archive root (staging/retrospective holds series not yet in the archive)."""
    global ARCHIVE, INDEX
    ARCHIVE = os.path.abspath(path)
    INDEX = os.path.join(ARCHIVE, "index.json")


def cmd_series(ticker):
    """Markdown table of every retrospective of one ticker -> archive/retrospective/<T>/SERIES.md."""
    rows = [r for r in cmd_index() if r["ticker"] == ticker.upper()]
    if not rows:
        sys.exit(f"no retrospectives for {ticker}")
    out = [f"# {ticker.upper()} retrospective series", "",
           "Point-in-time columns use only information public on the as-of date. The last four columns are "
           "hindsight: 2-year total return incl. dividends, its excess vs SPY, the return to the average price over "
           "months 12-24 (endpoint-robust), and whether the price-state call held.", "",
           "| as of | price | latest results known | proxy | adj gap | Ratio B | model tier | class | robustness | 2y TR | vs SPY | m12-24 avg | call |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    # Match the most recent full report by source ID. An exhibit title
    # can omit the quarter or say "preliminary results" for the next one.
    print_ids = {}
    if ticker.upper() in ("TTWO", "TMUS", "VZ", "T", "DTEGY", "EA", "ADS", "MBG", "RHM"):
        path = os.path.join(ROOT, "retro", "facts", ticker.upper() + ".json")
        with open(path, encoding="utf-8") as fh:
            print_ids = {p["source"]: p["quarter"] for p in json.load(fh)["prints"]}
    for r in sorted(rows, key=lambda x: x["as_of"]):
        with open(os.path.join(ROOT, r["path"], "analysis.json"), encoding="utf-8") as fh:
            a = json.load(fh)
        results = [s for s in a["sources"] if " results " in f" {s['title']} "]
        known = max(results, key=lambda s: s["published"])["title"].split(" (")[0] if results else "-"
        if print_ids:
            current = max((s for s in a["sources"] if s["id"] in print_ids),
                          key=lambda s: s["published"])
            known = print_ids[current["id"]] + " results"
        rob = a.get("robustness") or []
        same = sum(1 for x in rob if x.get("price_state") == r["price_state"])
        o = r["outcome"] or {}
        tr = f"{o['tr_2y']:+.1f}%" if "tr_2y" in o else "-"
        ex = f"{o['excess_2y']:+.1f}pp" if "excess_2y" in o else "-"
        hit = {True: "✓", False: "✗"}.get(o.get("call_hit_2y"), "-")
        avg = f"{o['avg_m12_m24']:+.1f}%" if o.get("avg_m12_m24") is not None else "-"
        out.append(f"| {r['as_of']} | ${r['price']:.2f} | {known} | {a['metrics']['proxy_composite']:.2f} | "
                   f"{r['adj_gap']:+.2f} | {r['ratio_b']:.2f}x | {r['legacy_tier']} | {r['class']} ({r['price_state']}) | "
                   f"{same}/{len(rob)} {r['price_state']} | {tr} | {ex} | {avg} | {hit} |")
    path = os.path.join(ARCHIVE, ticker.upper(), "SERIES.md")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))
    print(f"\n-> {os.path.relpath(path, ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "outcome", "lint", "index", "series"])
    ap.add_argument("folder", nargs="*", help="retrospective folder(s) (series: the ticker; lint: one folder)")
    ap.add_argument("--no-index", action="store_true", help="run/outcome: do not rebuild index.json")
    ap.add_argument("--offline", action="store_true", help="skip the as-of price check")
    ap.add_argument("--archive", help="archive root for index/series (default archive/retrospective)")
    a = ap.parse_args()
    if a.archive:
        set_archive(a.archive)
    if a.cmd == "index":
        print(f"{len(cmd_index())} entries -> {os.path.relpath(INDEX, ROOT)}")
        return
    if a.cmd == "series":
        if not a.folder:
            ap.error("series needs a ticker")
        cmd_series(a.folder[0])
        return
    if not a.folder:
        ap.error("folder required")
    folder = os.path.abspath(a.folder[0])
    if a.cmd in ("run", "outcome"):
        global DEFER_INDEX
        DEFER_INDEX = a.no_index or len(a.folder) > 1
        failed = []
        for f in a.folder:
            try:
                if a.cmd == "run":
                    cmd_run(os.path.abspath(f), offline=a.offline)
                else:
                    cmd_outcome(os.path.abspath(f))
            except (Exception, SystemExit) as e:
                if len(a.folder) == 1:
                    raise
                failed.append(f)
                print(f"FAILED {f}: {e}")
        if len(a.folder) > 1:
            if not a.no_index:
                cmd_index()
            print(f"{a.cmd}: {len(a.folder) - len(failed)} of {len(a.folder)} folders ok")
            if failed:
                sys.exit("failed: " + " ".join(failed))
    else:
        if len(a.folder) > 1:
            ap.error("lint takes one folder")
        g, _, src = load_model(folder)
        errs, warns = pit_checks(g, src, load_taxonomy())
        for w in warns:
            print(f"WARNING: {w}")
        for e in errs:
            print(f"ERROR: {e}")
        print("PIT lint:", "FAILED" if errs else "clean")
        sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
