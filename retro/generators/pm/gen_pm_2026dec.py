#!/usr/bin/env python3
"""
Record PMI's three 8-Ks of December 2026 under "adds_nothing" in retro/facts/PM.json (the PM gap fill of 2026-12-28).

    python3 -I retro/generators/pm/gen_pm_2026dec.py FILINGS_DIR CHECKLIST_OUT

FILINGS_DIR    edgar.py's folder (allrows.json and eightk/, from `edgar.py index` and `fetch --from 2026-11-28`)
CHECKLIST_OUT  the verbatim checklist written for retro/tools/verbatim.py

None states a fact the models take: the extension of two credit facilities, the regular dividend at the rate in force (read from the
release's own sentence and required to equal the sheet's last rate) and a director's appointment. No forecast is stated or reaffirmed
(asserted). Every other fact stays as it is, so no model changes. The script refuses to run twice and refuses an 8-K it was not read for.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
FACTS = os.path.join(HERE, "..", "..", "facts", "PM.json")
SP, CHECK_OUT = sys.argv[1:3]
LAST = "2026-11-27"          # the last built date of PM 2022-2026
CREDIT, DIVIDEND, DIRECTOR = "0001104659-26-135218", "0001628280-26-078322", "0001628280-26-078899"
norm = lambda s: re.sub(r"\s+", " ", s)
CHECK = {}


def text(acc, pattern):
    hit = glob.glob(os.path.join(SP, "eightk", acc, pattern))
    assert len(hit) == 1, (acc, pattern, hit)
    return hit[0], norm(open(hit[0], encoding="utf-8").read())


def quote(doc, q):
    assert q in doc[1], q
    CHECK.setdefault(doc[0], []).append(q)
    return q


rows = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json"), encoding="utf-8"))}
new = {a for a, r in rows.items() if r[0] > LAST and r[2].split("/")[0] in ("8-K", "10-Q", "10-K")}
assert new == {CREDIT, DIVIDEND, DIRECTOR}, (new, "a filing not read")

raw = open(FACTS, encoding="utf-8").read()
F = json.loads(raw)
assert json.dumps(F, indent=1, ensure_ascii=False) + "\n" == raw, "the fact sheet's format differs"
if {x["accession"] for x in F["adds_nothing"]} & new:
    raise SystemExit("the December 2026 8-Ks are already in the fact sheet")

for acc in new:              # no forecast in any document of the three
    for p in glob.glob(os.path.join(SP, "eightk", acc, "*.rows.txt")):
        t = norm(open(p, encoding="utf-8").read()).lower()
        assert not re.search(r"forecast|guidance|outlook|reaffirm|diluted eps|share repurchase", t), p

k = text(CREDIT, "8-K__*.rows.txt")
quote(k, "to extend the term of its existing $2.0 billion revolving credit facility")
quote(k, "to extend the term of its existing €1.5 billion revolving credit facility")
r = text(DIVIDEND, "EX-99.1__*.rows.txt")
m = re.search(r"today declared a regular quarterly dividend of \$(\d+\.\d\d) per common share", r[1])
assert m
quote(r, m.group(0))
rate = float(m.group(1))
assert rate == F["dividends"][-1]["quarterly"] and F["dividends"][-1]["published"] == "2026-09-18", "not the rate in force"
d = text(DIRECTOR, "8-K__*.rows.txt")
quote(d, "On December 10, 2026, Mr. Kasper Rorsted (age 64) was appointed to serve on the Board of Directors")

WHY = {CREDIT: "extension agreements for two revolving credit facilities (Items 1.01, 2.03)",
       DIVIDEND: f"a regular quarterly dividend declared at the rate in force (Item 7.01): no new rate (${rate:.2f})",
       DIRECTOR: "a director's appointment (Item 5.02)"}
for acc in sorted(new, key=lambda a: rows[a][1]):
    t = dt.datetime.fromisoformat(rows[acc][1].replace("Z", "+00:00")).astimezone(ZoneInfo("America/New_York"))
    after = t.hour >= 16     # accepted after the close: the next trading day (each is a Monday, so the next day)
    assert not after or t.weekday() == 0, t
    day = (t.date() + dt.timedelta(days=int(after))).isoformat()
    when = "after the close" if after else "before the open" if (t.hour, t.minute) < (9, 30) else "during the session"
    F["adds_nothing"].append({"accession": acc, "published": day, "filed": f"{t:%Y-%m-%d %H:%M} ET ({when})", "why": WHY[acc]})
tail = [x["published"] for x in F["adds_nothing"][-4:]]
assert tail == sorted(tail), tail
with open(FACTS, "w", encoding="utf-8") as fh:
    fh.write(json.dumps(F, indent=1, ensure_ascii=False) + "\n")
with open(CHECK_OUT, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
for x in F["adds_nothing"][-3:]:
    print(x)
