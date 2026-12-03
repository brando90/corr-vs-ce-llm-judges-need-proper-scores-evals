**E1: (c)** Keep (a) as the H1 rule: at least 3 of 5 judges with a raw nRPS skill CI entirely below 0. Add a frozen descriptive check that each such judge's top-1 beats the top-1 of the marginal-mode forecast on the same items. A fixed 0.80 threshold is meaningless across 2-, 3- and 5-point scales. On skewed MHS and MD sets, a fixed threshold is trivially met.

**E2: (a)** Keeping 2,048 tokens preserves comparability with DICES. However, a uniform forecast on a skewed set mechanically scores below base. DeepSeek's cells must therefore be reported with H1 also stated without them. Log `finish_reason` in the forecast rows so truncation is auditable.

**E3: (a)** Unadjusted CIs match DICES, and Holm gives the confirmatory read. Freeze the one-sided p-value definition now: the bootstrap share of draws with skill ≥ 0.

**E4: (a)** Accept all fixes, with these specifics:
- Budget reservation uses `max_tokens` × output rate plus prompt tokens.
- Transport failures leave a cell INCOMPLETE rather than dropping it.
- H4 reports both the pooled human harm rate and the per-item mean harm mass.

**Other must-fix issues:**
1. `prepare.py` MD-Agreement: `int(r.annotations)` assumes a count. In `tasksource/lewidi` this field may be an annotator-label string. Derive counts from the parsed labels and assert that each item sums to 5.
2. `analyze.py`: the `len(ids) < 20` skip lets valid-only cells silently vanish. Report every cell with its n.
3. Freeze the H2 Pearson set to the primary (uniform-kept) forecasts.

VERDICT: FIX-REQUIRED