"""Reserve places for this batch and write the working briefs. Run in the checkout, on the newest collection commit:
    python3 retro/briefs/coordination/slots.py COLLECTION_SHORT_SHA N_STOCKS
The place is after the last ticker's section. Adapted from the TSLA..CMG coordinator's script (session_01XUZFMjDXUJ2hFYyFgeHeq9)."""
import os, re, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.abspath(os.path.join(HERE, "../../..")) + "/"
ME = "session_01XUZFMiYafPFa3Qa6CJ9EdW"
BASE = "claude/relaxed-faraday-qj3vi4"
SHA, NSTOCKS = sys.argv[1], sys.argv[2]
T = runpy.run_path(os.path.join(HERE, "tickers.py"))["T"]
LAST = re.findall(r"^<!-- end of (\S+) -->$", open(R + "retro/README.md", encoding="utf-8").read(), re.M)[-1]
assert LAST not in T, "places already reserved"
tax = open(R + "retro/taxonomy_eras.json", encoding="utf-8").read()
for k, d in T.items(): assert tax.count('"term": "%s"' % d["anchor"]) == 1, (k, d["anchor"])
def sec(d):
    if not d["cik"]: return ". No annual or quarterly reports with the SEC in this range: see the sources below."
    return f", SEC CIK {d['cik']}. SEC served edgar.py's generic client name on 2026-12-23 (data.sec.gov answered for this CIK)."
order = list(T)
b = os.path.join(R, "retro/briefs"); os.makedirs(b, exist_ok=True)
for k, d in T.items():
    lo = k.lower()
    last = not d["later"]
    others = "Later ranges (%s) come in later sessions, so leave the fact sheet and generator ready to extend." % d["later"] if d["later"] else "No later session follows: this one also closes FINDINGS.md with the section across all years (\"Adding dates\", step 11: all_years_summary.py, then --check)."
    listing = " (dates before the first buildable one go to GATE.md)" if d.get("head") else ""
    txt = f"""Find newest code. Do retrospective analysis for {k} ({d['short']}), {d['first']}. Same rules as before.

Notes from the coordinating session ({ME}). The owner asked there for "DE,UBER,DSV,FER,EMR,TDG,PH,TT,GEV", split by years, at the same quality as the existing series (MU was named), to be merged into the repository; it starts the range sessions and merges their branches.

BASE
- The newest code is {BASE}, checked out here: the collection branch claude/peaceful-feynman-bldrsl at {SHA} ({NSTOCKS} stocks, merged and checked) plus reserved places for the nine new ones. Build on it. Don't merge other branches in and don't open a pull request; the coordinator merges.
- The checkout is sparse: retro/, data/, scripts/, reports/, routines/ and staging/retrospective/{k}/. Read any other path with `git show HEAD:<path>`; don't widen the checkout.
- Read CLAUDE.md, then in retro/README.md only the sections you need (it is over 10 MB; find lines with grep -n "^##* " and read by line range): "The one rule", "Retro method r2", "Adding dates (the per-year procedure)" including "A new ticker", then the method parts of the precedents below. Ticker notes are in retro/TICKERS.md, one paragraph per ticker; don't load that file whole either.

TICKER
- {k} is a new ticker, the {d['n']}. {d['co']}{sec(d)}
""" + "\n".join(d["notes"]) + f""", then HAL, COST and TGT (recent new-ticker set-ups: fact sheet, generator, builder, engine template, firewall entries, controls). Their facts are not {k}'s.
- These notes come from a session that knows later years: treat them as pointers to check in the filings, never as a source for a model or a fact.
- Look for guided figures in the filings themselves; a conference call that is not filed or published is not a source.
- Never use another ticker's facts, outcomes or findings (CLAUDE.md, "Tickers are separate").
- Use figures as published and the existing rules for distorted or loss years, one-offs and discontinued operations. If the rules leave too few usable years for a date, refuse it and say so.
- Range: {d['rng']}{listing}. {others}

FILES (eight other sessions edit the shared files at the same time)
- Your own: retro/facts/{k}.json, retro/generators/{lo}/, retro/build_{lo}.py, retro/templates/{lo}_engine.py.tmpl, staging/retrospective/{k}/.
- retro/README.md: replace only the placeholder comment inside the "## {k} (" section, and extend that heading with the range. Keep the "<!-- end of {k} -->" line.
- retro/TICKERS.md: replace only the line between the "{k} notes" markers: at most 11 lines, details in the README. Add nothing to CLAUDE.md.
- retro/tools/firewall.py: the usage line and the OUTDIR entry for {k} are already there. Put your PLANT entry between the "<{k} plant>" and "</{k} plant>" comments, a GUIDE_PLANT entry (if the builder reads guides) between the "<{k} guide plant>" comments, and your `if TICKER == "{k}":` block between the "<{k} firewall block>" comments. Keep the comment lines, and touch nothing else in the file: nine branches merge into it.
- retro/taxonomy_eras.json: add your anachronism entries directly after the entry whose term is "{d['anchor']}" (not at the end of the list), and change nothing else. Every new term is scanned against all tickers, so check with `git grep -lF "<term>" HEAD -- 'staging/retrospective/*/20*/model.py'` that no earlier model holds it before its first_seen date.
- Change no other ticker's text and no shared decision rule. If shared code seems wrong, message me first.
- Don't commit staging/retrospective/index.json: run `git checkout -- staging/retrospective/index.json` before each commit and each firewall run. The coordinator rebuilds it. Don't commit downloaded filings or PDFs.

RUNNING
- `python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/{k}/20*/ --no-index` takes many folders in one call; so does `outcome`. Cache the price files ({k}, ^GSPC, SPY) with one single run and one single outcome before any parallel part: parallel first downloads corrupt retro/.cache.
- Split long test runs into 3-4 parallel parts. Wait for them in the foreground, a few minutes at a time, and don't end your turn while one runs: a session that waits in the background looks idle and may be closed. One firewall run at a time, with no git command or other test beside it.
- Use edgar.py's default generic client name; never put the owner's email in a request header. On HTTP 429 pause and retry.
- The 2026 analyses in the repository (data/business_profiles.json; reports/; scripts/quality_classify.py's profiles; any signal model in the root) are never inputs.
- Read filings in short, targeted excerpts and let scripts extract and assert the figures; don't print long filing tables.
- Commit and push after each step (first facts, set-up, build, validation, README section, firewall result, then outcomes and findings). Use this session's own Claude-Session link in commit trailers.

ALSO
- Let each vintage's sentences and the engine template's comments (copied into every model) speak only for reports public on the date: no "from the later 10-K", no hint of a later restatement, sale, split or name. A sentence about a run of reports ends at the vintage's own year ("no 10-K to date", not "no 10-K of FY2006-FY2008" in a 2008 model), and a quotation names the report it comes from, not the newest fiscal-year label that a Q4 release moves on. 1,715 older models had to be corrected for this; leak_scan and forward_refs don't catch it, and the older templates you copy may still carry such sentences, so read a few models of each vintage by eye.
- In the loop where a Q4 release extends the annual history, a year older than the vintage's ten years must stay out: test `a["fy"] > max(reported(h))`, not only "not in the history".
- Only days to the last complete week are built, and validation outputs that change only in the "generated" day stamp are not committed.
- A rebuild across the seam between two ranges can leave a stray `model.py` in a date folder (that happened in the last batch): before the last commit, list the date folders that do not hold exactly the four files of the others, and explain or remove your own stray ones. Never run two firewall cutoffs in one checkout at the same time: they pollute the price cache.
- Outcomes use completed closes only: a price cache written while the market is open holds an unfinished bar of that day. Drop it from the cache before scoring dates whose windows are still open.

FINISHING
- No one is watching live. Where a judgement call is needed, follow CLAUDE.md and the README, decide, and disclose it in the README section with the number of classes it moves. Stop only if the owner truly has to decide, and say why.
- Run leak_scan with --show 9999 and read every hit. Compute outcomes only after the models, README section and firewall result are committed. Then write SERIES.md and FINDINGS.md (hindsight labels, never inputs).
- When everything is committed and pushed, the LAST commit's subject must contain DONE in capitals ("{k} {d['first']} DONE: ..."); use that word in no other subject. If you must stop early, push what you have with "DONE (stopped)" in the last subject and the reason in its body.
- Then send the coordinating session ({ME}) one short message with send_message: branch, last commit, first and last date built, dates refused, class counts, checks passed or failed, whether all is pushed, and notes for the session that builds the next range.
- End with a short summary of the same, plus the judgement calls that could carry hindsight.
"""
    open(os.path.join(b, k + ".md"), "w").write(txt)

# later ranges: the last batch's rules with this session's id
import subprocess
lr = subprocess.run(["git", "-C", R, "show", "869d369bc6:retro/briefs/LATER_RANGES.md"], capture_output=True, text=True, check=True).stdout
lr = lr.replace("session_01XUZFMjDXUJ2hFYyFgeHeq9", ME)
lr = lr.rstrip("\n") + """

SEAM. A rebuild across the seam between two ranges can leave a stray model.py in a date folder: before the last commit, list T's date folders that
do not hold exactly the four files of the others, and explain or remove your own stray ones. Never run two firewall cutoffs in one checkout at once.
"""
open(os.path.join(b, "LATER_RANGES.md"), "w").write(lr)

def sub(path, old, new, count=1):
    p = R + path; s = open(p, encoding="utf-8").read()
    assert s.count(old) == count, (path, old, s.count(old))
    open(p, "w", encoding="utf-8").write(s.replace(old, new))

sub("retro/README.md", f"<!-- end of {LAST} -->\n", f"<!-- end of {LAST} -->\n" + "".join(
    f"\n## {k} ({d['co']}): the {d['n']} ticker, in staging{', ' + d['head'] if d.get('head') else ''}\n\n<!-- {k} section: in progress -->\n\n<!-- end of {k} -->\n" for k, d in T.items()))
s = open(R + "retro/TICKERS.md", encoding="utf-8").read(); assert s.endswith(f"<!-- {LAST} notes end -->\n")
open(R + "retro/TICKERS.md", "w", encoding="utf-8").write(s + "".join(f"<!-- {k} notes start -->\n  {k} (in progress)\n<!-- {k} notes end -->\n" for k in T))
fw = "retro/tools/firewall.py"
u = [l for l in open(R + fw, encoding="utf-8").read().split("\n") if re.match(rf"    python3 retro/tools/firewall\.py \S+ {re.escape(LAST)} ", l)]; assert len(u) == 1
sub(fw, u[0] + "\n", u[0] + "\n" + "".join(f"    python3 retro/tools/firewall.py {('2009-01-01' if d['fw']=='2010-01-01' else d['fw'])} {k:<12} # the {k} series ({d['co'].split(', later')[0]}) in staging/retrospective{' (' + d['head'] + ')' if d.get('head') else ''}\n" for k, d in T.items()))
sub(fw, f'          "{LAST}": "staging/retrospective/{LAST}",\n', f'          "{LAST}": "staging/retrospective/{LAST}",\n' + "".join(f'          "{k}": "staging/retrospective/{k}",\n' for k in T))
for tag, ind in (("plant", 9), ("guide plant", 15), ("firewall block", 4)):
    end = " " * ind + f"# </{LAST} {tag}>\n"
    sub(fw, end, end + "".join(" " * ind + f"# <{k} {tag}>\n" + " " * ind + f"# </{k} {tag}>\n" for k in T))
print("ok", {k: d["anchor"] for k, d in T.items()})
