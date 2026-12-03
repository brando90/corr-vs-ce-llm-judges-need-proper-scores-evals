You are an independent reviewer (mega QA, stage: preregistration) for Experiment 86 in the repository at the current working directory
(experiments/86_dices_below_base_rate_replication_new_rating_sets_frontier_judges_start_02Dec2026/). Read PROTOCOL.md, scripts/prepare.py,
scripts/run_judges.py, scripts/analyze.py and, for the original finding, experiments/46_*/results/judge_skill_ci.json and experiments/46_*/scripts/judge_skill_ci.py.
Do not edit any file and do not run network calls. Goal: replicate the DICES finding (frontier judges score below the marginal base rate in raw nRPS skill
despite high top-1 agreement) on new human-rating datasets.

Vote on each decision (answer KEEP or CHANGE, with a one-line reason and, if CHANGE, the concrete replacement):
D1. The four datasets (Measuring Hate Speech items with >=5 ratings; Wikipedia Talk Toxicity 5-point; POPQUORN offensiveness 1-5; LeWiDi MD-Agreement binary).
D2. H1 rule: a set replicates if >=3 of 5 judges have a raw nRPS skill 95% item-bootstrap CI entirely below 0; overall broad replication if >=3 of 4 sets.
D3. 200 items per set (seeded sample).
D4. Primary score nRPS for all sets including binary (equivalent to Brier skill), cross-fitted marginal base, Exp 46 calibrator.
D5. Keep invalid outputs as uniform forecasts in the primary analysis (Exp 28 rule), with an exclude-invalid sensitivity.
Then list any bugs or protocol errors you find (file:line, what, fix), most severe first, and say whether anything must change before the full run.
End with one line: VERDICT: PASS or VERDICT: FIX-REQUIRED. Be concise (under 500 words).
