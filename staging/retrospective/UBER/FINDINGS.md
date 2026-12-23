# UBER 2026: findings (HINDSIGHT)

**The whole series rests on one call:** 2025's GAAP EPS is kept in the history, by $31M on a $10 billion profit. On the other reading 44 of the 46 dates would not exist (`retro/README.md`, "The FY2025 test in full").

Computed on 2026-12-23, after the models, the README section and the firewall result were committed. These are labels and hypotheses,
**never inputs**: nothing here may change a rule, a fact or an UBER model (CLAUDE.md, "Outcomes"). Figures by
`python3 retro/generators/uber/findings_tables.py`; "vs SPY" is the return less SPY's over the same span. Completed closes only: the cache was
written after the close of 2026-12-23.

46 dates, 2026-02-05 to 2026-12-18, all CHEAP with tier BUY. **No call can be scored yet:** the first one-year window closes on 2027-02-05 and the first
two-year window on 2028-02-05. Only the six-month windows of the first 20 dates are complete.

| Window | dates | median return | median vs SPY, points | above zero | ahead of SPY | range |
|---|---|---|---|---|---|---|
| six months | 20 (2026-02-05 to 2026-06-18) | -6.3% | -14.0 | 6 | **0** | -16.5% to +8.4% |
| to the last close, 2026-12-23 (open windows) | 46 | -14.5% | -13.6 | 2 | 1 | -22.3% to +2.3% |

**Reading it**
- **So far CHEAP has been early on every date.** None of the 20 finished six-month windows beat SPY. The stock went from $75.21 on the first date to a low of $57.61 on 2026-12-15 and $61.22 on 2026-12-23.
- **The BEAR price did not hold.** On the last date the stock ($59.83) was below BEAR ($68), and 2026-12-11 is the one date below the EPP floor ($60.37 against $61).
- **Six months is not the method's horizon.** The call is made for two years, and 20 overlapping windows on one falling stretch are close to a single event.

## Across all years (HINDSIGHT)

The series has one year, so this section repeats it: 46 dates, none of them scored over two years. `python3 retro/tools/all_years_summary.py UBER` needs at least one scored date and
stops with an error until 2028-02-05; there are no tables for its `--check` to compare. Run both then.

**Hypotheses** (never inputs)
1. With a single usable year, the label only says where the price stands in its own short range. Test on the other recent listings whether such labels carry any information.
2. A first anchor that holds a large tax benefit makes the P/E look low, although it does not move the label. Test whether first-anchor series of that kind did worse than their labels.
3. The call stayed CHEAP while constant-currency revenue growth fell from 19% to 10%. Test on other platforms whether growth after accounting or model changes should be read apart.

**For the live position (hindsight, no rule):** CHEAP and BUY on the last date rest on 2025's $4.73, about half of which is a one-time tax release. On the company's non-GAAP $2.45 the price is about 24 times earnings, not 13.
The label is therefore weak evidence that UBER is cheap. The next points to re-read it are the Q4 2026 release, whose full year should replace that anchor or be excluded, and any change in the Delivery Hero offer, which
Uber plans to fund with cash and new debt.
