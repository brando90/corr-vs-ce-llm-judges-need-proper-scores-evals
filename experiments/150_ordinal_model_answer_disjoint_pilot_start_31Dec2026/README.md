# Experiment 150 · Ordinal model-answer selection with disjoint raters · 12-31-2026

This study tests whether a proper score chooses a better frozen judge at evaluation time than expected-grade mean squared error when both judges forecast the same ordinal answer-quality rubric and the test raters and prompt families are new.

**WIP · 12-31-2026.** The offline checker is implemented. Zero of eight
sources in the pinned dated receipts qualifies. There is no matching independent
pilot from which to estimate real power, and test labels remain unopened.
See the [receipt screen](receipts_12-31-2026.json) and [prospective protocol](PROTOCOL.md).

## Run from the repository root

Python 3.10 or later, standard library only.

```sh
python3 -B -m unittest discover -s experiments/150_ordinal_model_answer_disjoint_pilot_start_31Dec2026
python3 -B experiments/150_ordinal_model_answer_disjoint_pilot_start_31Dec2026/feasibility.py
```

The first command runs 32 tests using synthetic forecast and metadata
fixtures. The second reports the dated receipt screen and exits 2 (blocked).
The tests check transitive rater overlap, the vote budget, pilot disjointness
and competence, and paired power accounting. The synthetic command-line replay
exercises all passing gates and produces byte-identical output twice. Synthetic
success supplies no evidence about a real judge or dataset.

## Supply the missing prerequisite

The source custodian first provides an authorized, label-free assignment
manifest with the locked source and roster. Run the command below with only
`--manifest` for the split audit. Once the source passes and the already
authorized independent pilot supplies its aggregate receipt, run both
arguments. These commands read local files.

```sh
python3 -B experiments/150_ordinal_model_answer_disjoint_pilot_start_31Dec2026/feasibility.py \
  --manifest ./ordinal_model_answer_metadata.json \
  --pilot ./ordinal_model_answer_pilot_receipt.json
```

An eligibility failure exits 2. Malformed inputs or a pilot whose provenance
does not match the manifest exit 1. A pass exits 0 and records the pilot
constant risk, roster skill in points, test capacity, the selector disagreement
ceiling and the joint power bounds for each registered scenario. A pass is
conditional on source-custodian attestations and the planning model. Completion
of the 100 planned votes and any final test are separate steps under the
prospective lock.

### Assignment manifest

This is a strict JSON object with the fields below. Every assignment row is a
vote slot from the source ledger. Use opaque, globally stable equality
identifiers. Keep the input files under the source custodian's control.

| Field | Required value |
|---|---|
| `kind` | `authorized_metadata` for actual intake or `synthetic` for a fixture |
| `source`, `revision`, `rubric` | Nonempty provenance, revision and rubric identifiers |
| `grade_count` | Integer at least three, with grades indexed from zero |
| `attestations` | Boolean fields `authorized`, `ordinal_answer_quality`, `unexposed`, `canonical_ids`, `independent_blocks`. Verify authorization and fresh study eligibility upstream, account for earlier project exposure, and document recruitment and identity linkage. |
| `roster` | Ordered entries with `judge_id`, `family_id` and `frozen_ref` for the locked full-distribution judge configuration |
| `assignments` | Entries with `split`, `item_id`, `prompt_family`, `rater_pool` and `rater_id`. Split names are `calibration`, `pilot_selection`, `pilot_evaluation`, `validation` and `test`. |

### Aggregate pilot receipt

The receipt contains the same `kind`, the exact manifest file's SHA-256
digest as `manifest_sha256`, a provenance identifier as `receipt_id`,
`calibration_split` set to `calibration`, and the frozen calibration
and constant-fit provenance as `calibration_ref`. Set `complete_panel`
to true only after checking the pilot's complete rectangular panel and the
calibration fits. The other fields are:

- `paired_selection_votes` = 100, `selection_draws` = 4000 and
  `selection_seed` = 15001. Under the custodian's authorized pilot
  processing, order slots lexically by item identifier, compute the two
  losses for each locked judge on each pilot-selection vote, and call
  `selection_counts(slot_losses, judge_count, grade_count)`. Each slot contains the
  (normalized ranked probability score, expected-grade mean squared error)
  loss pair for each judge, in roster order. Export only the resulting
  `selection_counts` matrix, with proper-score winners on rows and
  squared-error winners on columns.
- `evaluation_blocks` maps each pilot evaluation block ID to its vector
  of normalized ranked probability score loss **sums over families** in
  roster order with the constant last. First average individual-vote
  losses within answers and then average answers within each family.
  Use `make_blocks` on the pilot evaluation assignments. The block ID
  is the lexically first prompt-family ID in its connected component
  under shared family or rater links. The helper returns block IDs and
  their family counts. The checker binds all block IDs to the manifest.

The pilot sections and final splits use different prompt families and raters.
Do not supply prompts, model answers, individual grades, raw forecasts or final
outcomes to the checker. The eligibility and power outputs are a design screen
and do not measure a scientific outcome on the held-out task.
