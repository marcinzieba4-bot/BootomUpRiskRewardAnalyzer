# Marsh & McLennan Companies, Inc. (MRSH)

The series follows CIK 62709, including its years trading as MMC. Each report shows its contemporary NYSE ticker. The first MRSH observation is January 16, 2026. The January 14 Form 8-K cover was eligible on January 15 after acceptance at 16:04 Eastern. MRSH serves as the index key and Yahoo history key throughout.

## Reproduce the facts

Run from the repository root with a working MRSH price cache or Yahoo access. Put the original filings in a scratch directory outside the repository. The following commands use the SEC submissions index and download the earnings releases, annual filings, prior-year revisions, dividend filing and ticker change. The non-earnings 8-Ks were reviewed separately for numeric guidance.

```bash
python3 retro/tools/edgar.py index 62709 "$DIR"
python3 retro/tools/edgar.py fetch 62709 "$DIR" --from 2002-01-01 --to 2026-12-11 --forms 10-K
python3 retro/tools/edgar.py fetch 62709 "$DIR" --from 2007-01-01 --to 2026-12-11 --forms 8-K
python3 retro/tools/edgar.py fetch 62709 "$DIR" --acc 0001193125-11-212186
python3 retro/generators/mrsh/prestart.py "$DIR"
python3 retro/generators/mrsh/recasts.py "$DIR"
python3 retro/generators/mrsh/gen_mrsh.py "$DIR"
for checklist in prestart_verbatim recasts_verbatim checklist
do
    python3 -I retro/tools/verbatim.py "$DIR/$checklist.json"
done
```

The three scripts read the ten pre-start years, six amended reports and dated earnings and annual statements. Together they check 1,085 quotations against their own filings. The fact sheet records the first trading date applicable to each document, with the original acceptance timing. Each annual ledger keeps its source IDs for reported figures, adjustments and carried segment totals. Quarterly comparisons take both periods from the same exhibit. A new basis changes future observations only.

## Accounting and signal choices

- **History.** The June 2007 Putnam recast reports $618 million of regulatory and other settlements against $175 million of continuing income in FY2004, and $317 million of restructuring costs against $201 million of continuing income in FY2005. Older adjustments include Putnam. The distortion rule starts the valuation history and P/E window in FY2006. The opening vintage has just one year. The short-history bounds in r2 apply.
- **Annual EPS.** Use diluted continuing EPS, with the issuer's reconciliation of exceptional items when on the same basis. FY2007 starts at $0.99. The FY2008 release reports adjusted continuing EPS of $1.45 and $1.18 for FY2007. The two-class method and discontinued operations take FY2008 to $1.42 and then $1.40 in the next two releases. The FY2009 release supplies adjusted EPS of $1.58. Its 10-K adds $25 million to the settlement accrual, taking GAAP operating income from $534 million to $509 million. The adjusted figure excludes settlement costs.
- **Scope changes.** The September 2010 Kroll recast replaces FY2008 and FY2009 with $0.70 and $0.96 from continuing operations. The next annual release supplies FY2009 at $1.56 and FY2010 at $1.61 before adding back Kroll. Use issuer-adjusted EPS through FY2017. From FY2018 the reconciliation strips out investment mark-to-market changes, and later also acquired intangible amortization. Retain GAAP, including the acquisition, pension and tax effects. Keep reported quarterly margins and revenue, including the 2018 change in revenue recognition. Supplemental pro formas for the accounting transition and the JLT transaction do not replace GAAP.
- **Growth and dividends.** No usable numeric consolidated revenue, EPS or margin guide was identified in the filing set. Use the latest reported revenue change, historical net buybacks and a zero guided margin step. Carry the last annual EPS. Annualize the latest verified quarterly dividend. For Q2 FY2011, subtract $0.42 paid from $0.64 declared to get $0.22. Some rates are first captured after the ex-date. This lag can understate dividend income in the conservative case. Hindsight returns use actual ex-date cash.
- **Durability.** Diversification between brokerage and consulting supports DURABLE, risk 2. The FY2023 10-K names competitive risks from generative AI. From that filing the theme is on watch, with no change in net score. A separate market-pricing claim would need dated evidence.
- **Limitations.** The annual adjustments, handling of recurring expenses, choice of signals and assessment of durability require judgment. One-off classifications and the simplified comparison of successive filing bases can affect the model. The FY2008 tax rate exceeds 100%, so the display-only operating EPS check is omitted for that vintage. Market statistics and scenario arithmetic still use the standard rules.

## Rule T

Use the nine annual changes in FY1997–2006. For consolidated measures ending FY2003 through FY2006 use both years from the Putnam recast. The earlier series spans the change in reimbursed expenses, discontinued businesses and regrouping of benefits consulting. The worst margin year includes the settlement expense. The thresholds remain fixed for every range.

| Signal | Weight | BEAR | BASE | BULL | XBULL |
|---|---:|---:|---:|---:|---:|
| Revenue growth (%) | 20% | -21 | -7 | 8 | 27 |
| Risk and Insurance Services growth (%) | 20% | -25 | -10 | 6 | 35 |
| Expense growth less revenue growth (pp, lower is better) | 15% | 45 | 22 | -1 | -9 |
| Consulting growth (%) | 15% | -9 | 1 | 11 | 39 |
| Operating margin change (bp) | 15% | -3320 | -1610 | 100 | 620 |
| Theme score (fixed at 2) | 15% | 1 | 2 | 3 | 4 |

## Reproduce the weekly models

Use the five exact ranges below. The dates follow the repository's ISO-week schedule, including the first subsequent trading day in an earnings week when available. Run `retro/retro_tool.py` on each model before creating any outcomes. See the repository's retrospective guide for validation, index and series commands.

```bash
python3 retro/build_mrsh.py --weekly 2008-01-01 2009-12-31
python3 retro/build_mrsh.py --weekly 2010-01-04 2013-12-31
python3 retro/build_mrsh.py --weekly 2014-01-06 2017-12-29
python3 retro/build_mrsh.py --weekly 2018-01-01 2021-12-31
python3 retro/build_mrsh.py --weekly 2022-01-03 2026-12-11
```
