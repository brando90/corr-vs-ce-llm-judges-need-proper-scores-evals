# Exp 98 "go 98 run" checklist (pilot), 15 Dec 2026

**Status:** PREPARED, NOT RUN. Nothing below has been done: no model, no GPU, no SNAP connection, no paid key. A real run starts only on Brando's own words **"go 98 run"**. Doc link: <https://github.com/brando90/corr-vs-ce-llm-judges-need-proper-scores-evals/blob/main/experiments/98_confirmatory_h4_model_output_grading_sets_open_weight_judges_snap_start_14Dec2026/pilot/GO_98_RUN_CHECKLIST.md>

## 1. What the run does
Seven open-weight judges (the Exp 94 pool) each read the 880 pilot tasks (HelpSteer2 206, SummEval consistency 320, MT-Bench human 354) and output next-token probabilities over the rating labels. Then, on CPU, the code scores them with ranked probability score (RPS), cross-entropy (CE) and total variation distance (TVD) first, Spearman and Pearson second, and applies the frozen 90% dominance gate. 6,160 forecasts, USD 0 API, 0 plan calls. The confirmatory (analysis-half) scores are never opened.

## 2. Where it runs
Judge forecasts: one empty Stanford Network Analysis Project (SNAP) skampere GPU at a time (two for Gemma-3-27B only if memory needs it), bf16, working directory under `/lfs/skampere2/0/brando9/` (Exp 94 pattern; host choice not re-checked). Everything else (build inputs, analysis) on CPU, off the GPU host. Human vote counts never go to the GPU host. Commands: `LAUNCH_COMMANDS_PILOT.sh` (same folder, guarded, not executed).

## 3. Before the first forecast (in this order)
1. Brando says "go 98 run". The operator then creates `pilot/GO_98_RUN.txt` quoting his words and the time. The runner refuses real models without it (exit 3). This package never creates it.
2. SNAP rules: connection health check; shared connection cooldown; `nvidia-smi` first, empty GPUs only, `CUDA_VISIBLE_DEVICES` set; per-device allocation approval; 1-device baseline of at most 5 minutes (Qwen2.5-1.5B, `--limit 20`). Note: REVIEW.md says one connection an hour while the skill says a 10-minute shared interval; confirm which applies.
3. Hugging Face (HF) token for the three gated models (Llama-3.1-8B, gemma-3-12b, gemma-3-27b): a token file exists on skampere1 (`~/keys/master_hf_token.txt`, `~/.cache/huggingface/token`, `HF_TOKEN` in the environment; 12-15, names only). The check step tests it on the host and names any licence still to accept. Pins in `model_pins.json` are `frozen: true` (12-15) and are not verified against the Exp 94 weights.
4. DONE 12-15: prompt wording and pins are frozen in the registration commit (`REGISTRATION.md`); pass its hash as `--registration-commit` (and `REG_COMMIT`/`CODE_COMMIT` for `launch_pilot.sh`).
5. Tokenizer preflight (no weights): every label has a candidate token, longest prompt under the 16,384-token cap (my count: 4,641 on three open tokenizers).

## 4. Expected outputs (under the pilot output folder)
`<judge>.jsonl` per judge, `forecast_status_<judge>.json`, `preflight_tokenizers.json`, then `pilot_results.json` (schema-validated) and `PILOT_TABLE.md` from `analyze`. Estimate (not measured): about 0.6 GPU-hours central (0.3 to 1.7), about 3 CPU minutes for the analysis.

## 5. Stop rules (all end in an INCONCLUSIVE record, never REFUTED)
- Any judge fails to load, any label has no token, or the median label-token mass is below 0.5 on any set: INCONCLUSIVE (readiness failure). No judge replaced or dropped. Checked before any human count is read.
- A prompt above 16,384 tokens: stop, no truncation.
- Pilot clock above 3 wall-hours (`--deadline-hours`), or 48 GPU-hours for the whole experiment: stop and keep partial forecasts (resumable).
- Pilot dominance gate fails on ANY set: stop, report diagnostics, do not open confirmatory scores, do not prune the pool.
- Any SNAP rule not satisfiable (no empty GPU, approval missing): do not start.

## 6. The 90% dominance gate in plain words
We replay the pilot 2,000 times, each time re-drawing whole source groups (prompts, articles, questions) with repeats. In each replay we ask which of the seven judges is best by RPS, which is best by Spearman and which is best by Pearson. If one single judge is best on all three at once in at least 1,800 of the 2,000 replays on any of the three sets, that set is DOMINATED: one judge wins however you measure, so choosing by RPS or by correlation would pick the same judge and the experiment could not tell the two rules apart. All three sets must be NON-DOMINANT for the primary run to proceed. A stop here says the pool was a poor test, not that H4 is false.

## 7. Scope question for Brando
Default I assume: "go 98 run" covers the PILOT only. The primary run (remaining 3,572 tasks x 7 judges, 4 to 12 wall-hours estimated by the protocol) needs the gate result and a second word from Brando. Say so if the go should also cover the primary after a passed gate.

**TLDR-end:** [corr vs ce: Exp 98 go checklist] Pilot package ready; one word "go 98 run" plus HF token, frozen prompts and pins, and SNAP approvals start it; pilot about 0.6 GPU-hours (estimate), stop on readiness failure or any dominated set.
