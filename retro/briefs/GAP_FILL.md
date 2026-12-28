# Gap fill to 2026-12-24: rules for the ten sessions

Temporary file of the coordinating session session_01XUZFMhuB92oFGMCV3aMF1h (branch claude/happy-euler-new2wt); it leaves the repository
at the end. T is your ticker; your first message names it. One session per ticker, one branch per session: `claude/<t>-gap-2026-12`.

**The task.** T's weekly retrospective stops in October or November 2026. Extend it, unbroken, to 2026-12-24, the last trading day of the
last complete week, with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or
engine changes. The worked example is the MU and AAPL gap fill of this morning: commits 70df5828009 and 7e63b4629fc, README parts "MU 2026 (gap
fill)" and "AAPL 2026 (gap fill)", generators retro/generators/mu/gen_mu_fy27q1.py and retro/generators/aapl/gen_aapl_fy26q4.py. Do the same for T.

| T | EDGAR CIK | Last built | First week to build starts | Dates expected | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|
| ACN | 1467373 | 2026-10-22 | 2026-10-26 | 9 | 8-Ks 12-07 (5.02), 12-17 (2.02); 10-Q 12-17; proxy papers. ACN lives in archive/retrospective/ACN |
| LOW | 60667 | 2026-10-23 | 2026-10-26 | 9 | 8-Ks 11-17, 11-18 (2.02), 12-07, 12-09 (7.01), 12-15; 10-Q 11-25 |
| UNP | 100885 | 2026-10-23 | 2026-10-26 | 9 | none of 8-K, 10-Q, 10-K |
| AVGO | 1730168 | 2026-10-30 | 2026-11-02 | 8 | 8-K 12-09 (2.02, 8.01); 10-K 12-16 |
| MSFT | 789019 | 2026-10-30 | 2026-11-02 | 8 | 8-Ks 11-04 (8.01), 11-05, 12-09 |
| NKE | 320187 | 2026-10-30 | 2026-11-02 | 8 | 8-Ks 11-09, 11-17 (7.01), 11-19, 12-17 (2.02); 8-K/A 11-19 |
| PEP | 77476 | 2026-10-30 | 2026-11-02 | 8 | S-3ASR 11-20 |
| XOM | 2115436 (successor registrant; the old one is 34088) | 2026-10-30 | 2026-11-02 | 8 | 10-Q 11-02; DEFA14A 11-12 |
| MAR | 1048286 | 2026-11-03 | 2026-11-09 | 7 | none |
| PFE | 78003 | 2026-11-04 | 2026-11-09 | 7 | 8-K 12-15 (7.01) |

The table points to filings to check; it is never a source. List every filing from the day after the last built date to today, on every CIK T uses,
and read each one except Forms 3, 4, 5, 144 and 13F/G. If the last built date is midweek because of the week-of-the-print rule, that week is done.
If something in the table is wrong, follow the README rule and say so.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding dates"
(from 130709), the two gap-fill parts named above, and T's own section with its newest part in full; T's lines in retro/TICKERS.md.

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if no filing adds a fact). Then `build_<t>.py --weekly <first Monday> 2026-12-27`.
Every earlier model must rebuild byte for byte; a change limited to a source description is allowed when a new vintage needs it (the AAPL case): say how
many files and why. A new fact counts from its acceptance time by the existing rules. If a frozen rule cannot carry a new filing (a spin-off, a
pro forma history, a year that must be excluded with nothing left), refuse the dates, record why and tell the coordinator. Never invent a rule.

**The one rule.** Nothing dated after an as-of date reaches that date's model. News you know from anywhere else than a fact's own dated filing is not
an input: not a web page, not the 2026 live models (`*_signal_model.py`), not data/business_profiles.json, not reports/. Do not open T's outcome.json,
SERIES.md or FINDINGS.md, or any other ticker's, before your models are built, checked and committed.

**Checks, all of them, none skipped:** verbatim.py; regression rebuild of every earlier date; `retro_tool.py run` on every new date (`--no-index`);
controls (alter one value of each new print, guide or vintage: exactly the dates from its release on change); firewall.py at the first day of the gap, at the day of
every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; a grep of earlier dates for the new figures. Read every hit.
If the gap has no new fact, there is nothing to control or verify word for word: say that instead of reporting a pass.
**Speed.** Cache T, ^GSPC and SPY with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts, and run the scans beside them. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies.
Wait for running work in the foreground, a few minutes at a time; do not end your turn while something runs.

**Then, and only then, hindsight:** `retro_tool.py outcome` on the new dates, and on the former last date if it has no outcome.json, with completed closes to
2026-12-24 only (drop any later or unfinished bar from the cache first; a date with no later close gets no file), and `retro_tool.py series T`.
Leave FINDINGS.md and all other earlier outcomes as they are.

**Files you may change:** T's facts, generator, models and SERIES.md; retro/README.md, one part "### T 2026 (gap fill): ..." at the end of T's own section,
with the section's status line if it names the last date; retro/taxonomy_eras.json only if a new product or company name first appears (insert it
beside T's existing entries, not at the end of the list). Not retro/TICKERS.md (put a note of at most four lines in your last commit's body under
"TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared tools or another ticker's files. Before each commit and each firewall run:
`git checkout -- staging/retrospective/index.json archive/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or the branch claude/friendly-gauss-6izrjj, which a daily job uses. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 1` (ten sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, T's own folder). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each step. No one is watching live: make judgement calls by the frozen rules and disclose them. The last commit's
subject is "T gap fill DONE: ..." (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). Then send_message to
session_01XUZFMhuB92oFGMCV3aMF1h with: last commit; dates built and refused; what each new filing added; class and tier on each new date; price, class, tier, EPP floor and
Ratio B on 2026-12-24; what changed in the class or tier over the gap and why; every check with its result as printed; judgement calls that could carry hindsight.
If a check failed or was not run, say so first.
