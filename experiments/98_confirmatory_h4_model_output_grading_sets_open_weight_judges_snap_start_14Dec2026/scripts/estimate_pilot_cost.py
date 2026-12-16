#!/usr/bin/env python3
"""Exp 98 pilot cost and time ESTIMATE (arithmetic only: no model, no network). Usage: estimate_pilot_cost.py [OUT_MD] [OUT_JSON]

Inputs: pilot/token_stats.json (prompt token counts measured on the frozen manifest with three open tokenizers), pilot/model_pins.json (parameter counts
from the Hugging Face Hub API), PROTOCOL.md section 10 caps. Every hardware and efficiency number below is an ASSUMPTION, listed in the output;
nothing here is a measurement of the SNAP GPUs. The estimate is replaced by a measured throughput after the 5-minute one-GPU baseline of the go checklist.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path

EXP = Path(__file__).resolve().parent.parent
TS = json.loads((EXP / "pilot/token_stats.json").read_text())
PINS = json.loads((EXP / "pilot/model_pins.json").read_text())["judges"]
SETS = ("helpsteer2", "summeval_consistency", "mtbench_human")
PILOT_N = {"helpsteer2": 206, "summeval_consistency": 320, "mtbench_human": 354}      # FREEZE_MANIFEST section 4
ANALYSIS_N = {"helpsteer2": 832, "summeval_consistency": 1280, "mtbench_human": 1460}

# assumption table: low = optimistic (cheap), central, high = pessimistic (costly)
A = {
    "peak_bf16_dense_tflops": (989, 989, 989),          # NVIDIA H100/H200 SXM datasheet dense bf16; Exp 94 README says 'H200-class' skampere2 GPUs (not re-checked)
    "mfu": (0.45, 0.30, 0.15),                          # realized fraction of peak for padded HF-Transformers prefill (assumed)
    "padding_factor": (1.1, 1.3, 1.8),                  # padded tokens / real tokens with unsorted batches of 2 to 8 prompts (assumed)
    "attention_and_other_flop_factor": (1.05, 1.10, 1.20),  # on top of 2 x parameters x tokens (assumed; contexts are at most about 4.7k tokens)
    "template_overhead_tokens": (40, 60, 100),          # chat-template and system-prompt tokens per prompt (assumed)
    "weights_read_gb_per_s": (2.5, 1.0, 0.3),           # reading bf16 weights from the node's disk cache into GPU memory (assumed)
    "per_judge_fixed_overhead_s": (45, 90, 180),        # process start, CUDA init, label-token vocabulary scan (up to 262k tokens), warm-up (assumed)
    "cold_download_mb_per_s": (500, 200, 50),           # only if a judge is NOT in the node's Hugging Face cache (assumed)
}
FORWARD_PASSES = 2   # the frozen Exp 94 extraction runs the prompt once, then once more with the lone-space token appended
BASELINE_SLICE_GPU_H = (0.05, 0.08, 0.15)  # the 5-minute one-GPU baseline slice of the checklist (Qwen2.5-1.5B, 20 tasks, plus load)


def mean_tokens(split, s):
    v = TS["sets"][f"{split}/{s}"]["tokens"]
    return sum(x["mean"] for x in v.values()) / len(v)


def estimate(idx):
    tmpl = A["template_overhead_tokens"][idx]
    pilot_tokens = sum(PILOT_N[s] * (mean_tokens("pilot", s) + tmpl) for s in SETS)
    per_judge = []
    for j in PINS:
        flops = 2 * j["params"] * pilot_tokens * FORWARD_PASSES * A["padding_factor"][idx] * A["attention_and_other_flop_factor"][idx]
        compute_s = flops / (A["peak_bf16_dense_tflops"][idx] * 1e12 * A["mfu"][idx])
        load_s = 2 * j["params"] / (A["weights_read_gb_per_s"][idx] * 1e9)
        over_s = A["per_judge_fixed_overhead_s"][idx]
        dl_s = 2 * j["params"] / (A["cold_download_mb_per_s"][idx] * 1e6)
        per_judge.append(dict(model=j["model_id"], params_b=round(j["params"] / 1e9, 2), weights_gb=round(2 * j["params"] / 1e9, 1), compute_min=compute_s / 60,
                              load_min=load_s / 60, overhead_min=over_s / 60, cold_download_min=dl_s / 60, total_warm_min=(compute_s + load_s + over_s) / 60))
    warm_h = sum(p["total_warm_min"] for p in per_judge) / 60
    cold_h = warm_h + sum(p["cold_download_min"] for p in per_judge) / 60
    base = BASELINE_SLICE_GPU_H[idx]
    return dict(pilot_prompt_tokens_incl_template=round(pilot_tokens), per_judge=per_judge, gpu_hours_warm_cache=warm_h + base, gpu_hours_if_every_judge_downloaded_cold=cold_h + base,
                wall_hours_one_gpu_warm=warm_h + base, wall_hours_two_gpus_warm=(warm_h) / 2 + base)


def secondary_plan():
    """Optional Codex secondary (PROTOCOL section 5 and 10): at most 30 tasks per call, caps 200 calls and 2,000,000 input+output tokens, retry invalid once."""
    def block(n_by_set, split):
        calls = sum(math.ceil(n / 30) for n in n_by_set.values())
        in_tok = sum(n_by_set[s] * mean_tokens(split, s) for s in SETS) + calls * 400   # 400 = fixed instruction and JSON-format text per call (assumed)
        out_tok = sum(n_by_set.values()) * 30 + calls * 500                              # ~30 tokens per task answer + 500 per call of low-effort reasoning (assumed)
        return dict(tasks=sum(n_by_set.values()), min_calls=calls, max_calls_if_every_call_retried_once=2 * calls, input_tokens=round(in_tok), output_tokens=round(out_tok),
                    total_tokens=round(in_tok + out_tok), total_tokens_if_every_call_retried_once=round(2 * (in_tok + out_tok)))
    return dict(pilot=block(PILOT_N, "pilot"), full_4452=block({s: PILOT_N[s] + ANALYSIS_N[s] for s in SETS}, "analysis"),
                caps=dict(calls=200, tokens=2_000_000, per_call_timeout_s=120))


def main():
    est = {k: estimate(i) for i, k in enumerate(("optimistic", "central", "pessimistic"))}
    sec = secondary_plan()
    out_json = dict(label="ESTIMATE, not a measurement", assumptions=A, forward_passes=FORWARD_PASSES, baseline_slice_gpu_hours=BASELINE_SLICE_GPU_H, scenarios=est, secondary=sec,
                    token_stats_file="pilot/token_stats.json", protocol_cap_gpu_hours_whole_experiment=48)
    c, lo, hi = est["central"], est["optimistic"], est["pessimistic"]
    L = ["# Exp 98 pilot cost and time ESTIMATE", "",
         "**Label:** ESTIMATE from the protocol's numbers and the assumptions below; no GPU was used or measured. Produced by `scripts/estimate_pilot_cost.py` (CPU arithmetic). A measured one-GPU baseline replaces it after the go.",
         "**What is costed:** the pilot only: 7 open-weight judges x 880 pilot tasks = 6,160 forecasts (HelpSteer2 206, SummEval 320, MT-Bench 354 tasks), next-token label probabilities, bf16, two forward passes per prompt (frozen Exp 94 extraction). USD 0 API.", "",
         "## Result", "",
         "| Scenario | GPU-hours, models already in the node cache | GPU-hours if every judge is downloaded cold | Wall-hours on 1 GPU | Wall-hours on 2 GPUs (judges split) |", "|---|---|---|---|---|"]
    for k, e in est.items():
        L.append(f"| {k} | {e['gpu_hours_warm_cache']:.2f} | {e['gpu_hours_if_every_judge_downloaded_cold']:.2f} | {e['wall_hours_one_gpu_warm']:.2f} | {e['wall_hours_two_gpus_warm']:.2f} |")
    L += ["", f"Central: about {c['gpu_hours_warm_cache']:.1f} GPU-hours (range {lo['gpu_hours_warm_cache']:.1f} to {hi['gpu_hours_warm_cache']:.1f}) with warm caches; the whole experiment cap is 48 GPU-hours, so the pilot uses about {100 * c['gpu_hours_warm_cache'] / 48:.0f}% (range {100 * lo['gpu_hours_warm_cache'] / 48:.0f}% to {100 * hi['gpu_hours_warm_cache'] / 48:.0f}%) of it. "
          "PROTOCOL section 10 says 1 to 3 wall-hours for the pilot inference and check; this estimate is below that because the pilot is small, and the protocol range stays as the stop rule (3 wall-hours).",
          f"Plan calls (included subscription usage): **0** for the open-weight pilot. CPU analysis (2,000-draw dominance gate plus 2,000-draw intervals, 3 sets): about 3 minutes measured on a 4-CPU shared machine in a rehearsal with fake judges on the real pilot inputs.", "",
         "## Per-judge breakdown (central scenario, minutes on one GPU)", "", "| Judge | Parameters (billions) | bf16 weights (GB) | Compute | Weight load | Fixed overhead | Total (warm) | Cold download if not cached |", "|---|---|---|---|---|---|---|---|"]
    for p in c["per_judge"]:
        L.append(f"| {p['model']} | {p['params_b']} | {p['weights_gb']} | {p['compute_min']:.1f} | {p['load_min']:.1f} | {p['overhead_min']:.1f} | {p['total_warm_min']:.1f} | {p['cold_download_min']:.1f} |")
    L += ["", f"Pilot prompt tokens per judge pass, including assumed template overhead: {c['pilot_prompt_tokens_incl_template']:,} (central). The longest prompt in any of the 4,452 tasks is {TS['longest_prompt_tokens_any_task_any_counted_tokenizer']:,} tokens on the three counted tokenizers, far below the 16,384 cap (Llama-3.1 and Gemma-3 tokenizers are gated and are counted exactly by the go-time preflight).", "",
          "## Assumptions (all UNVERIFIED for the SNAP hardware)", "", "| Quantity | Optimistic | Central | Pessimistic |", "|---|---|---|---|"]
    for k, v in A.items():
        L.append(f"| {k} | {v[0]} | {v[1]} | {v[2]} |")
    L += ["", f"Also assumed: {FORWARD_PASSES} forward passes per prompt; compute = 2 x parameters x tokens x passes x padding x attention factor, divided by peak x MFU; one judge at a time on one empty GPU (Gemma-3-27B needs about 55 GB of weights, so 1 H200-class GPU is enough if it is empty; a second GPU only if another user's job holds memory); baseline slice {BASELINE_SLICE_GPU_H[1]} GPU-hours central.", "",
          "## Optional Codex secondary (included plan only; separate decision, not part of the default pilot)", "",
          "| Block | Tasks | Calls at 30 tasks per call | Calls if every call retried once | Input + output tokens | Tokens if every call retried once |", "|---|---|---|---|---|---|"]
    for k in ("pilot", "full_4452"):
        s = sec[k]
        L.append(f"| {k} | {s['tasks']:,} | {s['min_calls']} | {s['max_calls_if_every_call_retried_once']} | {s['total_tokens']:,} | {s['total_tokens_if_every_call_retried_once']:,} |")
    L += ["", f"Protocol caps for the secondary: {sec['caps']['calls']} calls and {sec['caps']['tokens']:,} tokens in total. The pilot block fits both. **The full 4,452-task block does not fit the 2,000,000-token cap** (about {sec['full_4452']['total_tokens']:,} tokens before any retry), so under the 'stop at the first cap' rule the full secondary would end partial. This is a protocol inconsistency to settle only if Brando wants the secondary on all tasks (raise the token cap or fix a subset in advance); it does not touch the open-weight primary.", "",
          f"**TLDR-end:** [corr vs ce: Exp 98 pilot cost] Pilot about {c['gpu_hours_warm_cache']:.1f} GPU-hours central ({lo['gpu_hours_warm_cache']:.1f} to {hi['gpu_hours_warm_cache']:.1f}, estimate), 0 plan calls for the open-weight pilot; the full Codex secondary would exceed its 2M-token cap."]
    md = "\n".join(L) + "\n"
    out_md = Path(sys.argv[1]) if len(sys.argv) > 1 else EXP / "pilot/PILOT_COST_ESTIMATE.md"
    out_js = Path(sys.argv[2]) if len(sys.argv) > 2 else EXP / "pilot/pilot_cost_estimate.json"
    out_md.write_text(md); out_js.write_text(json.dumps(out_json, indent=1) + "\n")
    print(md)


if __name__ == "__main__":
    main()
