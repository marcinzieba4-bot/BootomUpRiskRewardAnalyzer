#!/usr/bin/env python3
"""
Record American Water's four filings of December 2026 under "adds_nothing" in retro/facts/AWK.json (the AWK gap fill of 2026-12-29).

    python3 -I retro/generators/awk/gen_awk_2026dec.py FILINGS_DIR CHECKLIST_OUT

FILINGS_DIR    edgar.py's folder (allrows.json, eightk/ and other/, from `edgar.py index` and `fetch --from 2026-10-28
               --forms 8-K 8-K/A 425`)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

None states a fact the models take: two 8-Ks and an 8-K/A on subsidiaries' rate cases (annualized revenues of one subsidiary, no figure
for the company's year) and a 425 on the pending merger's regulatory approvals. No EPS or revenue guide, dividend, accretion or pro forma
figure is in any of them (asserted). It also requires the Q3 2026 release's dividend to equal the rate in force (declared again there).
Every other fact stays as it is, so no model changes. The script refuses to run twice and refuses a filing it was not read for.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "AWK.json")
SP, CHECK_OUT = sys.argv[1:3]
LAST = "2026-11-27"          # the last built date of AWK 2022-2026
ILLINOIS, ILLINOIS_A, CAL_KY, MERGER = ("0001410636-26-000168", "0001410636-26-000171", "0001410636-26-000179",
                                        "0001193125-26-499486")
Q3 = "0001410636-26-000150"
norm = lambda s: re.sub(r"\s+", " ", s)
CHECK = {}


def text(acc, pattern):
    hit = glob.glob(os.path.join(SP, "*", acc, pattern))
    assert len(hit) == 1, (acc, pattern, hit)
    return hit[0], norm(open(hit[0], encoding="utf-8").read())


def quote(doc, q):
    assert q in doc[1], q
    CHECK.setdefault(doc[0], []).append(q)


rows = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json"), encoding="utf-8"))}
new = {a for a, r in rows.items() if r[0] > LAST}
assert new == {ILLINOIS, ILLINOIS_A, CAL_KY, MERGER}, (new, "a filing not read")

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
END = raw[len(raw.rstrip()):]
assert json.dumps(F, indent=1, ensure_ascii=False) + END == raw, "the fact sheet's format differs"
if {x["accession"] for x in F["adds_nothing"]} & new:
    raise SystemExit("the December 2026 filings are already in the fact sheet")

for acc in new:              # no guide, dividend or pro forma figure in any document of the four
    docs = glob.glob(os.path.join(SP, "*", acc, "*.rows.txt"))
    assert docs, acc
    for p in docs:
        t = norm(open(p, encoding="utf-8").read()).lower()
        assert not re.search(r"per diluted|per share[^s]*\$|earnings per|earnings guidance|guidance|dividend|accreti|pro forma|reaffirm", t), p

quote(text(ILLINOIS, "8-K__*.rows.txt"), "The Order approved a single increase of $75 million in annualized water and wastewater system revenues")
a = text(ILLINOIS_A, "8-K_A__*.rows.txt")
quote(a, "The Order approved a single increase of $67 million in annualized water and wastewater system revenues")
quote(a, "solely to correct a typographical error in the first textual paragraph of the Original Form 8-K.")
c = text(CAL_KY, "8-K__*.rows.txt")
quote(c, "the final decision provides incremental annualized water and wastewater revenues of $24 million in the 2027 test year")
quote(c, "The Kentucky Final Order approved an $8 million annualized increase in water system revenues")
m = text(MERGER, "425__*.rows.txt")
quote(m, "issued an order approving the companies’ proposed merger, marking the fifth favorable regulatory action toward completion of the transaction.")
quote(m, "Each agreement remains subject to review and approval by the applicable public utility commission.")
r = text(Q3, "EX-99.1__*.rows.txt")
d = re.search(r"On October 27, 2026, the company’s Board of Directors declared a quarterly cash dividend payment of \$(\d\.\d{4}) per share", r[1])
quote(r, d.group(0))
assert float(d.group(1)) == F["dividends"][-1]["per_share_q"] and F["dividends"][-1]["published"] == "2026-04-30", "not the rate in force"

NO = "; no revenue, EPS or margin guide and no dividend (the words absent from every document of the filing, asserted)"
WHY = {ILLINOIS: "Items 8.01, 9.01: a subsidiary's rate case, Illinois (no figure for a fiscal year's EPS)",
       ILLINOIS_A: "8-K/A, Items 8.01, 9.01: the amendment of that rate case 8-K, a corrected amount (no figure for a fiscal year's EPS)",
       MERGER: "425: a joint press release, New Jersey's approval of the merger with Essential Utilities (a pending deal: text)",
       CAL_KY: "Items 8.01, 9.01: two subsidiaries' rate cases, California and Kentucky (no figure for a fiscal year's EPS)"}
for acc in sorted(new, key=lambda k: rows[k][1]):
    t = dt.datetime.fromisoformat(rows[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    after = t.hour >= 16     # accepted after the close: the next trading day (none of the four is a Friday or before a holiday)
    assert not after or t.weekday() < 4, t
    day = (t.date() + dt.timedelta(days=int(after))).isoformat()
    when = "after the close" if after else "before the open" if (t.hour, t.minute) < (9, 30) else "during the session"
    F["adds_nothing"].append({"published": day, "accession": acc, "filed": f"{t:%Y-%m-%d %H:%M} ET ({when})", "why": WHY[acc] + NO})
tail = [x["published"] for x in F["adds_nothing"][-5:]]
assert tail == sorted(tail), tail
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + END)
with open(CHECK_OUT, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
for x in F["adds_nothing"][-4:]:
    print(x)
