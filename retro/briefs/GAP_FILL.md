# Gap fill to 2026-12-24, seventh batch: rules for the three sessions (eleven European stocks)

Temporary file of the coordinating session session_01XUZFMjhsne7ihW4tpbyNUJ (branch claude/ecstatic-cannon-sy7lze); it leaves the repository
at the end. Your first message names your tickers and your branch (`claude/gap7-<...>`). Treat each ticker on its own, one after the other: nothing
from one enters another. T below is the ticker you are working on.

**The task.** T's weekly retrospective stops at the "Last built" date in the table. Extend it, unbroken, to the last trading day of the last complete
week: 2026-12-24, or 2026-12-23 where T's exchange was closed on the 24th (its own Yahoo series decides). The frozen rules stand exactly as they are. This
is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or engine changes. Ninety-five stocks were done the same way; use them as
worked examples, for the method and the write-up only: README parts "BMW 2026 (gap fill)" (line 55338: a Xetra stock, no new fact, how its own site was
checked), "OXY 2026 (gap fill)" (96709: one date, "what the call rests on") and "ADBE 2026 (gap fill)" (50873: a new print).

Dates expected, unless T's own earnings-week rule moves one: from 2026-12-18, one (first Monday 2026-12-21); from 2026-12-11, two (first Monday 2026-12-14).

| Session | T | Exchange | Last built | README section | Newest part from |
|---|---|---|---|---|---|
| A | AIR (Airbus) | Euronext Paris | 2026-12-18 | 110778-111556 | 111401 |
| A | OR (L'Oréal, not OR Royalties) | Euronext Paris | 2026-12-18 | 94858-95525 | 95393 |
| A | SGO (Saint-Gobain) | Euronext Paris | 2026-12-18 | 87166-87912 | 87756 |
| A | SU (Schneider Electric, not Suncor) | Euronext Paris | 2026-12-18 | 110049-110777 | 110599 |
| B | ADS (adidas) | Xetra | 2026-12-18 | 112495-113180 | 113018 |
| B | BAS (BASF) | Xetra | 2026-12-18 | 86625-87165 | 87059 |
| B | MBG (Mercedes-Benz Group) | Xetra | 2026-12-18 | 113181-113955 | 113789 |
| B | RHM (Rheinmetall) | Xetra | 2026-12-18 | 111557-112080 | 111972 |
| C | IBE (Iberdrola) | Mercado Continuo | 2026-12-11 | 75199-75858 | 75725 |
| C | RHO (Roche bearer share) | SIX | 2026-12-18 | 99715-100205 | 100111 |
| C | DTEGY (Deutsche Telekom ADR) | OTC | 2026-12-11 | 134412-134450, 134617-134634 | 134617 |

**New facts.** These companies do not file with the SEC (or no longer do). List what each one published from the last built date to today through the sources T's
own section permits (the company's release and report pages, the regulator's register it names), and read what could state a fact the model takes: a
print, a guide, a dividend, a restatement, a split or a distribution, a deal that closes. A page that states none is recorded as "adds nothing". If a
source refuses automated access, say so and say what you could and could not establish; do not reach for a source T's section rules out. Also check that the
last print in force was entered completely, its declared dividend included. A pending deal, a share buyback, a contract or an executive's exit is not an
input: record it, name the serious ones in the hand-over. Pro forma statements are never a history.
DTEGY was built with other tools (retro/extended_checks.md, retro/generators/dtegy/): follow its own procedure and checks where they differ; its
end-date literal in `build_dtegy.py` and any dated currency file have to be extended, and you say exactly what you changed.
RHO and AIR refuse some weeks by a gate: extend GATE.md with the builder's own `--gate-md` where T has one, and refuse a date where the rules do.
If the frozen rules cannot carry something, refuse the date, record why and tell the coordinator. Never invent a rule.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding dates"
(from line 135093), the example parts named above, and T's own section with its newest part in full; T's lines in retro/TICKERS.md
(`grep -n "^  T ("`, cut to a readable width: some lines are very long).

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if nothing adds a fact). Then `build_<t>.py --weekly <first Monday> 2026-12-27`.
Every earlier model must rebuild byte for byte. Read one new model.py and report.txt per ticker from top to bottom: a fixed sentence in the builder can
contradict a new quotation or the new prices. Correct such words only through a field on a new fact; if the contradiction is in earlier models too, leave it
and tell the coordinator.

**The one rule.** Nothing dated after an as-of date reaches that date's model. Not a news site, not the 2026 live models (`*_signal_model.py`), not
data/business_profiles.json, not reports/. Do not open or print T's outcome.json, SERIES.md or FINDINGS.md, or any other ticker's, not even a few
characters, before your models are built, checked and committed.

**Checks, all of them, none skipped:** regression rebuild of every earlier date; `retro_tool.py --archive staging/retrospective run <date folder> --no-index` on every
new date; firewall.py at the first day of the gap, at the day of every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; for a new fact also
verbatim.py, controls (alter one value: exactly the dates from its release on change) and a grep of earlier dates for the new figures. Read every hit.
With no new fact there is nothing to control or verify word for word: say that instead of reporting a pass. If a tool does not support T's builder, use the
check its own section names and say so. Then run T's own sensitivity script (`retro/generators/<t>/sens_<t>_2022.py` or the newest one) for the last two dates
and write what the class rests on.
**Speed.** Cache T's symbol and its index with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies.
Wait for running work in the foreground, a few minutes at a time; do not end your turn while something runs.

**Then, and only then, hindsight:** `retro_tool.py outcome` on the new dates and on the former last date if it has no outcome.json, with completed closes to
2026-12-24 only (drop any later or unfinished bar from the cache first; a date with no later close gets no file), and `retro_tool.py series T` (if
SERIES.md has columns the tool does not write, add the rows by hand instead). Leave FINDINGS.md and all other earlier outcomes as they are.

**Files you may change:** T's facts, generator, builder (only the end date or a field a new fact needs), models, GATE.md and SERIES.md; retro/README.md, one part
"### T 2026 (gap fill): ..." at the end of T's own section, with the section's status line, coverage table or last date if it names one; retro/taxonomy_eras.json only
if a new product or company name first appears. Not retro/TICKERS.md (put a note of at most three lines per ticker in the body of that ticker's last commit
under "TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared tools or another ticker's files. Before each commit and each
firewall run: `git checkout -- staging/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or any branch but your own; claude/friendly-gauss-6izrjj is used by a daily job. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. Downloads stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, your tickers' folders). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each ticker. No one is watching live: make judgement calls by the frozen rules and disclose them. Each ticker's last commit has the
subject "T gap fill DONE: ..." with the ticker in place of T ("DONE (stopped)" with the reason if you must stop). When all your tickers are done,
send one message with send_message to session_01XUZFMjhsne7ihW4tpbyNUJ: last commit; then per ticker: dates built and refused; what each source showed; price, class, tier and
Ratio B on each new date; what changed in the class or tier and why; what the class rests on; the next dated event that will move the inputs; every
check with its result as printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
