# Replaying the primary judge comparisons (12-25-2026)

**Doc link** [Experiment 132 replay record](https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/132_source_grouped_selection_and_single_draw_triage_start_25Dec2026/REPLAY.md)

**TLDR** As of 12-25-2026, an independent implementation reproduced all 200,000 primary splits of Experiment 94. The registered analysis programs for Experiments 99 and 100 reproduced eight checked fields apiece using private inputs. All three checks reuse previously scored data and forecasts. They add no new judge calls, ratings or independent replications.

## What was compared

Each procedure searched all seven frozen judges using one vote per distinct validation item, with a budget of 100. It selected the lowest normalized ranked probability score (RPS) or the highest Spearman or Pearson correlation between expected ratings and votes. The test loss is the mean squared cumulative probability error over nonterminal cutpoints, averaging votes within item and then items. It ranges from 0 to 1 and lower is better. Each reported gain is the correlation choice's held-out loss minus the RPS choice's held-out loss, divided by the held-out loss of the validation-half marginal and multiplied by 100. Positive skill points favor RPS selection.

The intervals below are pointwise 95% bootstrap percentiles of 1,000 replicate means, each over 50 disjoint validation/test splits. Splits overlap across repetitions. Each study used paired two-sided bootstrap tail tests against zero with a plus-one correction. Experiment 94 applied Holm adjustment across its four sets per comparator. Experiments 99 and 100 each adjusted across the two comparators. The significance threshold was 0.05.

| Analysis and resampling unit | Spearman minus RPS, skill points [95% interval] | Pearson minus RPS, skill points [95% interval] | Holm p, Spearman / Pearson |
|---|---:|---:|---:|
| 94 Humicroedit, 3,024 edits | +74.15 [63.80, 84.95] | +71.99 [61.64, 82.95] | .0080 / .0080 |
| 94 Social Bias Inference Corpus, 4,087 posts | +19.92 [16.57, 23.32] | +11.26 [8.28, 14.04] | .0080 / .0080 |
| 94 DynaSent round 1, 3,600 sentences | +6.78 [3.85, 10.19] | +4.96 [2.65, 7.61] | .0080 / .0080 |
| 94 DynaSent round 2, 720 sentences | −0.58 [−3.04, 2.59] | +0.21 [−1.92, 2.66] | .6114 / .8432 |
| 99 Arena, 4,800 prompt groups | +34.67 [29.03, 40.82] | +32.82 [26.84, 39.16] | .0040 / .0040 |
| 100 XSumFaith, 1,494 flagged summaries grouped by 396 articles | +53.04 [25.71, 93.18] | +30.76 [14.51, 54.40] | .0040 / .0040 |

The original decisions were confirmed on replay. In Experiment 94, three sets spanning all three families passed against each comparator. DynaSent round 2 remained inconclusive. On Arena and XSumFaith, all seven judges had higher full-sample loss than the in-sample marginal. Even the lowest-loss judge scored 0.280 versus 0.232 on Arena and 0.105 versus 0.094 on XSumFaith. Relative gains within these pools do not establish that deploying the selected judge is worthwhile.

## Public replay of Experiment 94

Use the environment in [README.md](README.md) in a disposable checkout. From this experiment directory, run the following commands. The anonymous supplement uses `experiments/exp132` for this directory.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -B replay94.py
python3 -B -m pytest -p no:cacheprovider -q test_replay94.py
```

[The replay](replay94.py) reconstructs the original item bootstrap using seed 20261294, the numeric counts, the forecast probabilities and the registered judge order. It preserves the random draws for fold assignments and tie-breaking, including kappa and accuracy. The archived calibrated selectors never tied or returned an undefined winner, so their single-option choices consumed no randomness. The replay covers the raw primary analysis only. It checks all eight estimates, interval endpoints, raw and adjusted p-values to absolute tolerance 1e−10 and both decisions exactly against the archived hypotheses. [The receipt](replay94.json) includes the judge order and hashes of the selected indices.

In the full repository, run `python3 -B replay94.py --audit-draws` to also compare against Experiment 94's complete `results/part3_draws.jsonl.gz`. The audit matched 600,000 of 600,000 judge choices across the three policies. The largest absolute paired difference from the archive was 1.35e−14 in loss ratios before multiplication by 100. The anonymous replay works without this log or raw text.

Humicroedit's original split could place different edits of a headline on opposite sides. [Experiment 132A](results_a.json) separately kept all edits of each of 1,031 source headlines together. The gains remained +73.60 [62.75, 85.27] and +71.91 [60.98, 83.44] skill points. [Experiment 132's own correction](primary.json) covers four primary contrasts. This sensitivity to the split unit does not change the original decision or establish generalization to a new corpus. [The budget-matched constant](results.md) still outperformed the selected judge.

## Restricted replay of Experiments 99 and 100

The repository contains [Arena's primary record](../99_confirmatory_h4_arena_pairwise_groups_open_weight_judges_snap_start_19Dec2026/primary_analysis/primary_results.json) and [XSumFaith's primary record](../100_confirmatory_h4_xsumfaith_summary_factuality_open_weight_judges_snap_start_19Dec2026/primary_analysis/primary_results.json). Their aggregate results and public manifests do not include the private row-level inputs needed for a complete replay. The analysis used the archived primary forecasts and the corresponding pilot result in each registered environment. No forecast generation or separate secondary-subset rerun was performed.

For each experiment, authorized custodians can run the command below from its registered checkout. Set `NUMBER` to 99 or 100. Set `REFERENCE` to the archived primary result, `INPUTS` and `COUNTS` to the frozen analysis inputs and human counts, `FORECASTS` to the primary forecast directory, `PILOT` to the matching pilot result and `SCRATCH` to a writable private scratch directory. Use absolute paths. Preserve Experiment 100's forecast checksum manifest beside its forecast directory. Keep the registered checks enabled and keep generated logs and output private.

```sh
set -eu
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
case "$NUMBER" in 99|100) ;; *) exit 2 ;; esac
dest=$(mktemp -d "$SCRATCH/replay.XXXXXXXX")
reg=$(python3 - "$REFERENCE" "$INPUTS" "$COUNTS" <<'PY'
import hashlib, json, pathlib, sys
ref, inputs, counts = map(pathlib.Path, sys.argv[1:])
old = json.loads(ref.read_bytes())
for file, field in [(inputs, "inputs_sha256"), (counts, "human_counts_sha256")]:
    if hashlib.sha256(file.read_bytes()).hexdigest() != old[field]:
        raise SystemExit("Digest mismatch for " + field)
print(old["registration_commit"])
PY
)
timeout 1200 python3 experiments/"${NUMBER}"_*/scripts/run_exp"${NUMBER}".py analyze \
  --mode real-primary --registration-commit "$reg" --pilot-results "$PILOT" \
  --inputs "$INPUTS" --human "$COUNTS" --forecasts "$FORECASTS" \
  --out "$dest/result" --workers 16 >"$dest/replay.log" 2>&1
python3 - "$REFERENCE" "$dest/result/primary_results.json" <<'PY'
import json, pathlib, sys
old, new = [json.loads(pathlib.Path(p).read_bytes()) for p in sys.argv[1:]]
fields = ("decision", "selector_summary", "sets", "n_items_analyzed", "design",
          "code_sha256", "inputs_sha256", "human_counts_sha256")
for field in fields:
    if old[field] != new[field]:
        raise SystemExit("Replay mismatch for " + field)
print("All eight fields matched")
PY
```

For each run the input and human-count file digests matched before analysis. The eight named fields matched exactly as parsed values, including the registered decisions, selector summaries and set-level results. Other metadata, file bytes, and every per-split choice were outside this comparison. These two checks establish repeatability with the existing analysis software. They leave independent verification of the private row-level analyses open.
