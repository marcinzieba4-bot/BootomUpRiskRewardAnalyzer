# Gap fill to 2026-12-24, third batch: rules for the fourteen sessions

Temporary file of the coordinating session session_01XUZFMmZZJ2eZFbG5tnZN1i (branch claude/tender-knuth-5u1z99); it leaves the repository
at the end. T is your ticker; your first message names it. One session per ticker, one branch per session: `claude/<t>-gap-2026-12`.

**The task.** T's weekly retrospective stops at 2026-11-13 or 2026-11-20. Extend it, unbroken, to 2026-12-24, the last trading day of the last complete
week, with the frozen rules exactly as they stand. This is a gap fill, not a new analysis: no rule, threshold, window, EPS basis or engine
changes. Twenty stocks were done the same way today; use them as worked examples, for the method and the write-up only:
- no new fact: README parts "BKR 2026 (gap fill)" (line 11767), "CAT" (14268), "LYB" (31436);
- a new print: "NVDA 2026 (gap fill)" (16166, retro/generators/nvda/gen_nvda_fy27q3.py), "WMT" (9578, retro/generators/wmt/gen_wmt_fy27q3.py);
- guidance for a later year that stays inert until its print, by the existing rule: PFE (`grep -n "PFE 2026 (gap fill)"`);
- a company with no `retro/generators/<t>/` folder yet creates one for its new fact.

| T | EDGAR CIK | Last built | First Monday to build | Dates expected | Filings the index shows since then (check them yourself) |
|---|---|---|---|---|---|
| GOOG | 1652044 | 2026-11-13 | 2026-11-16 | 6 | 8-A12B 11-20; 8-K 11-24 (8.01) |
| JPM | 19617 | 2026-11-13 | 2026-11-16 | 6 | 8-Ks 11-17 (5.02), 12-07 (5.02), 12-15 (8.01); DEFA14A 12-01 |
| KMI | 1506307 | 2026-11-13 | 2026-11-16 | 6 | 8-K 12-03 17:35 ET (7.01) |
| LMT | 936468 | 2026-11-13 | 2026-11-16 | 6 | none of 8-K, 10-Q, 10-K |
| SO | 92122 | 2026-11-13 | 2026-11-16 | 6 | 8-K 11-17 (8.01); 8-A12B 11-17 |
| V | 1403161 | 2026-11-13 | 2026-11-16 | 6 | 8-K 11-23 (5.02); DEF 14A, DEFA14A and ARS 12-09 |
| CB | 896159 | 2026-11-20 | 2026-11-23 | 5 | 8-K 12-07 (7.01) |
| CHTR | 1091667 | 2026-11-20 | 2026-11-23 | 5 | none of 8-K, 10-Q, 10-K |
| CRM | 1108524 | 2026-11-20 | 2026-11-23 | 5 | 8-K 12-02 16:06 ET (2.02, Q3 FY27); 10-Q, S-3ASR and S-8 12-02 evening (dated 12-03) |
| LLY | 59478 | 2026-11-20 | 2026-11-23 | 5 | 8-K 12-07 (8.01) |
| NEE | 753308 | 2026-11-20 | 2026-11-23 | 5 | 8-Ks 12-02 (8.01), 12-04 (8.01); four 425s |
| SCHW | 316709 | 2026-11-20 | 2026-11-23 | 5 | S-3ASR 11-25; 8-K 12-10 (5.02) |
| SPGI | 64040 | 2026-11-20 | 2026-11-23 | 5 | none of 8-K, 10-Q, 10-K |
| UNH | 731766 | 2026-11-20 | 2026-11-23 | 5 | 8-K 12-15 (7.01) |

The table points to filings to check; it is never a source. List every filing from the last built date (those accepted after its close) to
today, on every CIK T uses, and read each one except Forms 3, 4, 5, 144 and 13F/G. If something in the table is wrong, follow the README rule
and say so. A filing that states no fact the model takes is recorded as "adds nothing", with the reason.

**Read first**, by line range, never a whole file: CLAUDE.md; in retro/README.md "The one rule" (24-60), "Retro method r2" (61-303), "Adding
dates" (from 131616), one or two of the gap-fill parts named above, and T's own section with its newest part in full; T's lines in
retro/TICKERS.md (`grep -n "\bT\b"`, cut to a readable width: some lines are very long).

**Build.** New facts enter only through a generator in retro/generators/<t>/ that reads each figure from its own row, asserts every quotation and
writes the verbatim checklist (no generator is needed if no filing adds a fact). Then `build_<t>.py --weekly <first Monday> 2026-12-27`.
Every earlier model must rebuild byte for byte; a change limited to a source description is allowed when a new vintage needs it (the AAPL case): say how
many files and why. A new fact counts from its acceptance time by the existing rules. If a frozen rule cannot carry a new filing (a spin-off, a
pro forma history, a year that must be excluded with nothing left), refuse the dates, record why and tell the coordinator. Never invent a rule.
After a new print, read one new model.py and report.txt from top to bottom: a fixed sentence in the builder can contradict the new quotation
(NKE: a margin guide quoted, then "no margin guide in numbers"; BKR: "no filing
guides revenue" beside a quoted revenue range). Read one model even if the gap has no new fact. Correct such words through a field on the new fact, so no other date changes; if the
contradiction is in earlier models too, tell the coordinator first. A quotation must be a whole clause: one was cut at a decimal point ("between $10"). Company
events that change no reported figure or guided number (an executive's exit, a control weakness, a lawsuit) are not inputs: record them under "adds nothing"
and name the serious ones in the hand-over. Before writing "T gap fill DONE: ...", put the ticker in place of T.

**The one rule.** Nothing dated after an as-of date reaches that date's model. News you know from anywhere else than a fact's own dated filing is not
an input: not a web page, not the 2026 live models (`*_signal_model.py`), not data/business_profiles.json, not reports/. Do not open T's outcome.json,
SERIES.md or FINDINGS.md, or any other ticker's, before your models are built, checked and committed.

**Checks, all of them, none skipped:** verbatim.py; regression rebuild of every earlier date; `retro_tool.py run` on every new date (`--no-index`);
controls (alter one value of each new print, guide or vintage: exactly the dates from its release on change); firewall.py at the first day of the gap, at the day of
every new source and at 2026-12-28; leak_scan.py, forward_refs.py and selftext.py; a grep of earlier dates for the new figures. Read every hit.
If the gap has no new fact, there is nothing to control or verify word for word: say that instead of reporting a pass.
**Speed.** Cache T, ^GSPC and SPY with one single build first (parallel first downloads corrupt the cache), then split the regression rebuild and the
runs into 3-4 parallel parts, and run the scans beside them. Firewall cutoffs: one at a time per checkout, or in parallel in separate copies (a copy needs retro/, data/, scripts/ and T's folder).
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

**Requests to outside services:** the tools' default client name, never the owner's name or email. SEC: `edgar.py --sleep 2` (fourteen sessions run at once); on
HTTP 403 or 429 pause and retry. Filings stay in your scratchpad, never in the repository.

**The checkout is sparse** (retro/, data/, scripts/, T's own folder). Read anything else with `git show HEAD:<path>`.

**Finish.** Commit and push after each step. No one is watching live: make judgement calls by the frozen rules and disclose them. The last commit's
subject is "T gap fill DONE: ..." (DONE in capitals, only there; "DONE (stopped)" with the reason if you must stop). Then send_message to
session_01XUZFMmZZJ2eZFbG5tnZN1i with: last commit; dates built and refused; what each new filing added; class and tier on each new date; price, class, tier, EPP floor and
Ratio B on 2026-12-24; what changed in the class or tier over the gap and why; the next dated event that will move the inputs; every check with its result as
printed; judgement calls that could carry hindsight. If a check failed or was not run, say so first.
