# Gap fill to 2026-12-24, second batch: rules for the ten sessions

Temporary file of the coordinating session session_01XUZFMmZZJ2eZFbG5tnZN1i (branch claude/tender-knuth-5u1z99); it leaves the repository
at the end. T is your ticker; your first message names it. One session per ticker, one branch per session: `claude/<t>-gap-2026-12`.

**The task.** T's weekly retrospective stops in November 2026. Extend it, unbroken, to 2026-12-24, the last trading day of the last complete
week, with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or engine
changes. Ten stocks were done the same way this morning; use them as worked examples, for the method and the write-up only:
- no new fact: README parts "PEP 2026 (gap fill)" (5767), "XOM" (7649), "MAR" (10853);
- a new print: "LOW 2026 (gap fill)" (1970, retro/generators/low/gen_low_fy26q3.py), "NKE" (3750, retro/generators/nke/gen_nke_fy27q2.py);
- a company with no `retro/generators/<t>/` folder yet creates one for its new print.

| T | EDGAR CIK | Last built | First Monday to build | Dates expected | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|
| BKR | 1701605 (and 808362) | 2026-11-06 | 2026-11-09 | 7 | 8-Ks 11-20 (8.01), 12-14 (7.01, 8.01); S-3ASR 11-30 |
| BMY | 14272 | 2026-11-06 | 2026-11-09 | 7 | 8-Ks 11-23 (5.02), 12-04 (5.02) |
| CAT | 18230 | 2026-11-06 | 2026-11-09 | 7 | none of 8-K, 10-Q, 10-K |
| CMCSA | 1166691 | 2026-11-06 | 2026-11-09 | 7 | S-8 12-18 |
| F | 37996 | 2026-11-06 | 2026-11-09 | 7 | 8-Ks 11-17 (5.02, 7.01), 12-01 (2.05), 12-15 (1.01, 2.03) |
| NVDA | 1045810 | 2026-11-06 | 2026-11-09 | 7 | 8-Ks 11-12 (5.02), 11-17 (2.02), 11-23 (5.02), 12-09 (5.02); NT 10-Q 12-04; 10-Q 12-09 |
| RCL | 884887 | 2026-11-06 | 2026-11-09 | 7 | none of 8-K, 10-Q, 10-K |
| SHW | 89800 | 2026-11-06 | 2026-11-09 | 7 | 8-K 11-30 (1.01, 2.03) |
| WMT | 104169 | 2026-11-06 | 2026-11-09 | 7 | 8-Ks 11-16 (5.02), 11-19 (2.02); 10-Q 11-30; S-3ASR 11-30 |
| LYB | 1489393 | 2026-11-20 | 2026-11-23 | 5 | 8-K 11-20 (5.02), accepted 16:18 ET, so after that day's close: it belongs to the gap |

The table points to filings to check; it is never a source. List every filing from the last built date (those accepted after its close) to
today, on every CIK T uses, and read each one except Forms 3, 4, 5, 144 and 13F/G. If something in the table is wrong, follow the README rule
and say so. A filing that states no fact the model takes is recorded as "adds nothing", with the reason.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding
dates" (from 131145), one or two of the gap-fill parts named above, and T's own section with its newest part in full; T's lines in
retro/TICKERS.md (`grep -n "\bT\b"`, cut to a readable width: some lines are very long).

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if no filing adds a fact). Then `build_<t>.py --weekly <first Monday> 2026-12-27`.
Every earlier model must rebuild byte for byte; a change limited to a source description is allowed when a new vintage needs it (the AAPL case): say how
many files and why. A new fact counts from its acceptance time by the existing rules. If a frozen rule cannot carry a new filing (a spin-off, a
pro forma history, a year that must be excluded with nothing left), refuse the dates, record why and tell the coordinator. Never invent a rule.
After a new print, read one new model.py and report.txt from top to bottom: a fixed sentence in the builder can contradict the new quotation
(NKE this morning: a margin guide quoted, then "no margin guide in numbers"). Correct such words through a field on the new fact, so no other date changes.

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

**Files you may change:** T's facts, generator, builder (only where the new fact needs a field), models and SERIES.md; retro/README.md, one part
"### T 2026 (gap fill): ..." at the end of T's own section, with the section's status line if it names the last date; retro/taxonomy_eras.json only
if a new product or company name first appears (insert it beside T's existing entries, not at the end of the list). Not retro/TICKERS.md (put a note of
at most four lines in your last commit's body under "TICKERS note:" and the coordinator enters it), not CLAUDE.md, retro/briefs/, index.json, shared
tools or another ticker's files. Before each commit and each firewall run:
`git checkout -- staging/retrospective/index.json archive/retrospective/index.json`. If shared code or an earlier fact seems wrong, message the coordinator before touching it.
Do not touch the scheduled tasks, the live site, S3, or the branch claude/friendly-gauss-6izrjj, which a daily job uses. No pull request, no merge.

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 1` (ten sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, T's own folder). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each step. No one is watching live: make judgement calls by the frozen rules and disclose them. The last commit's
subject is "T gap fill DONE: ..." (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). Then send_message to
session_01XUZFMmZZJ2eZFbG5tnZN1i with: last commit; dates built and refused; what each new filing added; class and tier on each new date; price, class, tier, EPP floor and
Ratio B on 2026-12-24; what changed in the class or tier over the gap and why; the next dated event that will move the inputs; every check with its result as
printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
