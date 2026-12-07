#!/usr/bin/env python3
"""Experiment 80: LoRA judge training grid over model size x rating budget (PROTOCOL.md Sections 3-4).

The LoRA harness is Experiment 29's, imported unchanged from experiments/29_*/scripts/train_exp29_lora.py
(LoRALinear, TopBlocksLoRAJudge, prefix forward, left-padded batching, Pearson chain rule, AdamW schedule, step counts,
checkpoint fractions, empirical targets). What is new here:
  * the 8 model keys of PROTOCOL.md Section 3.1, loaded by exact snapshot path with local_files_only=True;
  * seed offsets `moff` of PROTOCOL.md Section 4 (hs2 keeps moff = 0 for qwen3_4b / llama31_8b);
  * validation selection by the encoding-matched proper score (Brier on chaos3/alpha2, nRPS on dices3/hs2); on chaos3 the
    val-nRPS-selected predictions are also saved (suffix `_rpssel`) for the Experiment 29 parity check;
  * per-suite prefix caches under /lfs/skampere1/0/brando9/exp80_cache held in memory during training;
  * one predictions .npz per (model, suite), written after every draw so a crash loses at most one draw.

Phases:
  --phase sanity   : digit-token bijectivity (K = 5), 2-step cached-prefix vs live full-model equivalence (< 1e-5).
  --phase extract  : cache bf16 prefix hidden states before the top 4 blocks for the items the 5 draws can touch.
  --phase train    : all budgets x objectives x draws for one (model, suite); resumable per draw.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import os
import time
from pathlib import Path

import numpy as np
import torch
from torch.nn.attention import SDPBackend, sdpa_kernel
from transformers import AutoModelForCausalLM, AutoTokenizer

EXP_DIR = Path(__file__).resolve().parent.parent
REPO = EXP_DIR.parent.parent
EXP29_DIR = next((REPO / "experiments").glob("29_four_objectives_lora_*"))
_spec = importlib.util.spec_from_file_location("t29", EXP29_DIR / "scripts" / "train_exp29_lora.py")
t29 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t29)

CACHE_ROOT = Path(os.environ.get("EXP80_CACHE", "/lfs/skampere1/0/brando9/exp80_cache"))
BUNDLE_PATH = CACHE_ROOT / "exp29_bundle.json"
RESULTS = EXP_DIR / "results"
HUB = "/dfs/scratch0/brando9/at1025_hf/hub"
DRAWS = (0, 1, 2, 3, 4)
BUDGETS = (16, 64, 256, 1024)
FLOOR = 1e-6

MODEL_SPECS = {
    "qwen3_0p6b": {"snap": f"{HUB}/models--Qwen--Qwen3-0.6B/snapshots/c1899de289a04d12100db370d81485cdf75e47ca", "repo": "Qwen/Qwen3-0.6B", "family": "qwen3", "nominal_b": 0.6, "qwen_tpl": True, "moff": 2},
    "qwen3_1p7b": {"snap": f"{HUB}/models--Qwen--Qwen3-1.7B/snapshots/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e", "repo": "Qwen/Qwen3-1.7B", "family": "qwen3", "nominal_b": 1.7, "qwen_tpl": True, "moff": 3},
    "qwen3_4b": {"snap": f"{HUB}/models--Qwen--Qwen3-4B-Instruct-2507/snapshots/cdbee75f17c01a7cc42f958dc650907174af0554", "repo": "Qwen/Qwen3-4B-Instruct-2507", "family": "qwen3", "nominal_b": 4.0, "qwen_tpl": True, "moff": 0},
    "qwen3_8b": {"snap": f"{HUB}/models--Qwen--Qwen3-8B/snapshots/b968826d9c46dd6066d109eabc6255188de91218", "repo": "Qwen/Qwen3-8B", "family": "qwen3", "nominal_b": 8.0, "qwen_tpl": True, "moff": 4},
    "qwen3_14b": {"snap": f"{HUB}/models--Qwen--Qwen3-14B/snapshots/40c069824f4251a91eefaf281ebe4c544efd3e18", "repo": "Qwen/Qwen3-14B", "family": "qwen3", "nominal_b": 14.8, "qwen_tpl": True, "moff": 5},
    "llama32_3b": {"snap": f"{HUB}/models--unsloth--Llama-3.2-3B-Instruct/snapshots/006f5dcd1393c3add266de40994ba96225e9689d", "repo": "unsloth/Llama-3.2-3B-Instruct", "family": "llama3", "nominal_b": 3.2, "qwen_tpl": False, "moff": 6},
    "llama31_8b": {"snap": f"{HUB}/models--unsloth--Llama-3.1-8B-Instruct/snapshots/4699cc75b550f9c6f3173fb80f4703b62d946aa5", "repo": "unsloth/Llama-3.1-8B-Instruct", "family": "llama3", "nominal_b": 8.0, "qwen_tpl": False, "moff": 1},
    "qwen3_4b_gen": {"snap": "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-4B/snapshots/1cfa9a7208912126459214e8b04321603b3df60c", "repo": "Qwen/Qwen3-4B", "family": "qwen3_sensitivity", "nominal_b": 4.0, "qwen_tpl": True, "moff": 7},
}
SUITE_MAXLEN = {"chaos3": 2048, "alpha2": 2048, "dices3": 2048, "hs2": 4096}
SELECT_KEY = {"chaos3": "val_brier", "alpha2": "val_brier", "dices3": "val_rps", "hs2": "val_rps"}
# Llama-3.2's template otherwise inserts today's date (strftime_now); pin it to the template's own default.
LLAMA_DATE = "26 Jul 2024"


def objectives_for(model_key: str, suite: str) -> tuple[str, ...]:
    if suite == "dices3" and MODEL_SPECS[model_key]["family"] == "qwen3":
        return ("ce", "pearson", "rps")
    return ("ce", "pearson")


def job_seeds(model_key: str, suite: str, draw_id: int, depth: int, b_total: int) -> tuple[int, int]:
    moff = MODEL_SPECS[model_key]["moff"]
    if suite == "hs2":
        extra = 100000 * moff if moff >= 2 else 0
        return 20261121 + 1000 * draw_id + 10 * depth + extra, 20261121 + 10000 * draw_id + 100 * depth + b_total + extra
    soff = t29.SUITE_OFFSET[suite]
    init_seed = 20261123 + 1000 * draw_id + 10 * depth + 100000 * moff + 1000000 * soff
    batch_seed = 20261129 + 10000 * draw_id + 100 * depth + b_total + 100000 * moff + 1000000 * soff
    return init_seed, batch_seed


def render_ids(tok, item: dict, model_key: str, max_seq_len: int) -> tuple[list[int], str]:
    spec = t29.PROMPTS[item["task_kind"]]
    msgs = [
        {"role": "system", "content": spec["sys"]},
        {"role": "user", "content": t29._format_user(item)},
        {"role": "assistant", "content": spec["prefix"]},
    ]
    kw = {"enable_thinking": False} if MODEL_SPECS[model_key]["qwen_tpl"] else {"date_string": LLAMA_DATE}
    rendered = tok.apply_chat_template(msgs, tokenize=False, continue_final_message=True, add_generation_prompt=False, **kw)
    if spec["prefix"].endswith(" ") and not rendered.endswith(" "):
        rendered = rendered + " "
    ids = tok.encode(rendered, add_special_tokens=False)
    if len(ids) > max_seq_len:
        half = max_seq_len // 2
        ids = ids[:half] + ids[-(max_seq_len - half):]
    return ids, rendered


def floor_probs(q: np.ndarray) -> np.ndarray:
    return (1.0 - q.shape[1] * FLOOR) * q + FLOOR


def brier_np(q: np.ndarray, p: np.ndarray) -> float:
    """Unbiased per-sample multiclass Brier (core.py line 67) of floored q against target distributions p."""
    qf = floor_probs(q)
    return float(((qf * qf).sum(1) - 2.0 * (qf * p).sum(1) + 1.0).mean())


def nrps_np(q: np.ndarray, p: np.ndarray) -> float:
    qf = floor_probs(q)
    f, g = np.cumsum(qf, 1)[:, :-1], np.cumsum(p, 1)[:, :-1]
    return float((f * f - 2.0 * f * g + g).mean())


def ce_floor_np(q: np.ndarray, p: np.ndarray) -> float:
    return float(-(p * np.log(floor_probs(q))).sum(1).mean())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for blk in iter(lambda: f.read(1 << 24), b""):
            h.update(blk)
    return h.hexdigest()


def load_bundle() -> dict:
    return json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))


def needed_item_ids(suite: dict) -> list[int]:
    """Test items plus every train/val/cal item that draws 0..4 can reach at the largest budget (1024)."""
    ids = set(int(i) for i in suite["splits"]["test_ids"])
    bmax = max(BUDGETS)
    for d in DRAWS:
        ds = suite["draws"][d]
        ids.update(int(i) for i in ds["train_order"][: bmax // 2])
        ids.update(int(i) for i in ds["val_order"][: bmax // 4])
        ids.update(int(i) for i in ds["cal_order"][: bmax // 4])
    return sorted(ids)


def load_full(model_key: str, device: torch.device):
    snap = MODEL_SPECS[model_key]["snap"]
    full_model = AutoModelForCausalLM.from_pretrained(snap, torch_dtype=torch.bfloat16, local_files_only=True)
    full_model.eval()
    for p in full_model.parameters():
        p.requires_grad_(False)
    p_exact = int(sum(p.numel() for p in full_model.parameters()))
    tok = AutoTokenizer.from_pretrained(snap, local_files_only=True)
    return full_model, tok, p_exact


def build_judge(full_model, tok, device: torch.device, n_cat: int, move_prefix: bool):
    digit_ids = t29.verify_digit_tokens(tok, n_digits=n_cat)
    n_layers = len(full_model.model.layers)
    split_layer = n_layers - t29.TOP_K_BLOCKS
    digit_w = full_model.lm_head.weight[digit_ids].detach().clone()
    digit_b = full_model.lm_head.bias[digit_ids].detach().clone() if full_model.lm_head.bias is not None else None
    top_layers = torch.nn.ModuleList([full_model.model.layers[i] for i in range(split_layer, n_layers)]).to(device)
    judge = t29.TopBlocksLoRAJudge(full_model.config, top_layers, full_model.model.rotary_emb.to(device), full_model.model.norm.to(device), digit_w, digit_b).to(device)
    if move_prefix:
        full_model.model.embed_tokens.to(device)
        for i in range(split_layer):
            full_model.model.layers[i].to(device)
    return judge, digit_ids, split_layer, n_layers


# ----------------------------------------------------------------------------------------------------------- sanity
def run_sanity(model_key: str) -> None:
    t0 = time.time()
    device = torch.device("cuda:0")
    bundle = load_bundle()
    full_model, tok, p_exact = load_full(model_key, device)
    d5 = t29.verify_digit_tokens(tok, n_digits=5)
    judge, d3, split_layer, n_layers = build_judge(full_model, tok, device, n_cat=3, move_prefix=True)
    n_lora3 = int(sum(p.numel() for p in judge.trainable_parameters()))
    chaos_tr = [it for it in bundle["suites"]["chaos3"]["items"] if it["split"] == "train_pool"]
    inp4 = [torch.tensor([render_ids(tok, it, model_key, 2048)[0]], dtype=torch.long, device=device) for it in chaos_tr[:4]]
    p4 = np.stack([np.asarray(it["counts"], dtype=np.float64) / sum(it["counts"]) for it in chaos_tr[:4]])
    equiv = t29._run_two_step_equiv(judge, full_model, split_layer, inp4, p4, device)
    tails = {s: render_ids(tok, bundle["suites"][s]["items"][0], model_key, SUITE_MAXLEN[s])[1][-160:] for s in ("chaos3", "alpha2", "dices3", "hs2")}
    res = {
        "model_key": model_key, "repo": MODEL_SPECS[model_key]["repo"], "model_snapshot": MODEL_SPECS[model_key]["snap"],
        "n_layers": n_layers, "split_layer": split_layer, "hidden_size": int(full_model.config.hidden_size),
        "p_exact": p_exact, "p_lora_trainable_k3": n_lora3, "digit_ids_k5": d5, "digit_ids_k3": d3,
        "two_step_cached_vs_live_max_abs_prob_diff": equiv, "equiv_tol": 1e-5,
        "equiv_pass": bool(all(v < 1e-5 for v in equiv.values())), "rendered_tails": tails,
        "torch": torch.__version__, "gpu": torch.cuda.get_device_name(0), "elapsed_seconds": round(time.time() - t0, 2),
    }
    out = RESULTS / "sanity" / f"{model_key}_sanity.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "rendered_tails"}, indent=2), flush=True)


# ---------------------------------------------------------------------------------------------------------- extract
def cache_paths(model_key: str, suite: str) -> tuple[Path, Path]:
    d = CACHE_ROOT / model_key
    return d / f"{suite}.bin", d / f"{suite}_index.json"


def run_extract(model_key: str, suites: list[str]) -> None:
    device = torch.device("cuda:0")
    bundle = load_bundle()
    full_model, tok, _ = load_full(model_key, device)
    judge, _, split_layer, _ = build_judge(full_model, tok, device, n_cat=5, move_prefix=True)
    judge.reset_trainable(seed=2026)
    for sname in suites:
        bin_path, idx_path = cache_paths(model_key, sname)
        if idx_path.exists():
            print(f"[extract {model_key} {sname}] cached, skip", flush=True)
            continue
        bin_path.parent.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        suite = bundle["suites"][sname]
        items = suite["items"]
        ids_needed = needed_item_ids(suite)
        meta, base_logits, total = {}, {}, 0
        n_trunc = 0
        with open(bin_path, "wb") as f, torch.no_grad():
            for k, iid in enumerate(ids_needed):
                ids_i, rendered = render_ids(tok, items[iid], model_key, SUITE_MAXLEN[sname])
                n_trunc += int(len(tok.encode(rendered, add_special_tokens=False)) > SUITE_MAXLEN[sname])
                inp = torch.tensor([ids_i], dtype=torch.long, device=device)
                h_mid = t29.forward_prefix(full_model, inp, split_layer).contiguous()
                f.write(h_mid.squeeze(0).cpu().view(torch.uint16).numpy().tobytes())
                h_p, m4, pos = t29.build_left_padded_inputs([h_mid], judge.config)
                base_logits[str(iid)] = judge.forward_logits_batch(h_p, m4, pos).squeeze(0).cpu().numpy().tolist()
                meta[str(iid)] = [total, len(ids_i)]
                total += len(ids_i)
                if (k + 1) % 500 == 0:
                    print(f"[extract {model_key} {sname}] {k + 1}/{len(ids_needed)} ({time.time() - t0:.0f}s)", flush=True)
        rec = {"model_key": model_key, "suite": sname, "hidden_dim": int(full_model.config.hidden_size), "total_tokens": total,
               "n_items": len(ids_needed), "n_truncated": n_trunc, "items": meta, "base_logits_k5": base_logits,
               "bin_sha256": sha256_file(bin_path), "bin_bytes": bin_path.stat().st_size, "elapsed_seconds": round(time.time() - t0, 2)}
        idx_path.write_text(json.dumps(rec) + "\n", encoding="utf-8")
        print(f"[extract {model_key} {sname}] DONE {len(ids_needed)} items, {total} tokens, {rec['bin_bytes'] / 1e9:.2f} GB in {time.time() - t0:.0f}s", flush=True)


class SuiteStore:
    """In-memory bf16 prefix cache for one (model, suite); rows addressed by bundle item_id."""

    def __init__(self, model_key: str, suite: str, device: torch.device, gpu_limit_gb: float):
        bin_path, idx_path = cache_paths(model_key, suite)
        self.meta = json.loads(idx_path.read_text(encoding="utf-8"))
        arr = np.fromfile(bin_path, dtype=np.uint16).reshape(int(self.meta["total_tokens"]), int(self.meta["hidden_dim"]))
        data = torch.from_numpy(arr).view(torch.bfloat16)
        self.on_gpu = data.numel() * 2 / 1e9 <= gpu_limit_gb
        self.data = data.to(device) if self.on_gpu else data.pin_memory()
        self.device = device
        self.loc = {int(k): (int(v[0]), int(v[1])) for k, v in self.meta["items"].items()}

    def get(self, iid: int) -> torch.Tensor:
        s, n = self.loc[int(iid)]
        return self.data[s:s + n].unsqueeze(0).to(self.device, non_blocking=True)

    def seq_len(self, iid: int) -> int:
        return self.loc[int(iid)][1]


# ------------------------------------------------------------------------------------------------------------ train
def sweep(judge, store: SuiteStore, obj: str, init_seed: int, tr_ids, va_ids, p_tr, p_va, sched, ckpts, device):
    cands, states, undef = [], {}, 0
    for lr in t29.LRS:
        judge.reset_trainable(seed=init_seed)
        params = judge.trainable_parameters()
        opt = torch.optim.AdamW(params, lr=lr, weight_decay=t29.WEIGHT_DECAY)
        for step_idx, b_pos in enumerate(sched, start=1):
            b_ids = [tr_ids[pos] for pos in b_pos]
            opt.zero_grad(set_to_none=True)
            if t29._step_batched_chunks(judge, obj, store.get, store.seq_len, b_ids, p_tr[b_pos], device):
                undef += 1
            else:
                torch.nn.utils.clip_grad_norm_(params, t29.GRAD_CLIP)
                opt.step()
            if step_idx in ckpts:
                qv = t29.predict_probs_batched(judge, store.get, store.seq_len, va_ids)
                cands.append({"lr": lr, "step": step_idx, "val_brier": brier_np(qv, p_va), "val_rps": nrps_np(qv, p_va),
                              "val_ce": ce_floor_np(qv, p_va), "val_pearson": t29.pearson_np(qv, p_va)})
                states[(lr, step_idx)] = judge.export_state()
    return cands, states, undef


def choose(cands: list[dict], key: str) -> dict:
    best = min(c[key] for c in cands)
    return sorted([c for c in cands if c[key] <= best + 1e-10], key=lambda c: (c["lr"], c["step"]))[0]


def train_draw(judge, store: SuiteStore, model_key: str, sname: str, suite: dict, draw_id: int, device) -> tuple[dict, list[dict]]:
    n_cat = int(suite["K"])
    ds = suite["draws"][draw_id]
    test_ids = [int(i) for i in suite["splits"]["test_ids"]]
    preds, records = {}, []
    for b_total in BUDGETS:
        depth = 1
        n_tr, n_va, n_ca = b_total // 2, b_total // 4, b_total // 4
        tr_ids, va_ids, ca_ids = ds["train_order"][:n_tr], ds["val_order"][:n_va], ds["cal_order"][:n_ca]
        p_tr = t29._make_emp_targets(sname, ds, tr_ids, depth, n_cat)
        p_va = t29._make_emp_targets(sname, ds, va_ids, depth, n_cat)
        n_steps = t29.total_steps_for_budget(n_tr)
        init_seed, batch_seed = job_seeds(model_key, sname, draw_id, depth, b_total)
        sched = t29._make_batch_schedule(n_tr, n_steps, min(n_tr, 32), batch_seed)
        judge.reset_trainable(seed=init_seed)
        init_state = judge.export_state()
        for obj in objectives_for(model_key, sname):
            t1 = time.time()
            cands, states, undef = sweep(judge, store, obj, init_seed, tr_ids, va_ids, p_tr, p_va, sched, set(t29.checkpoint_steps(n_steps)), device)
            sel_keys = [("", SELECT_KEY[sname])] + ([("_rpssel", "val_rps")] if sname == "chaos3" else [])
            chosen_by = {}
            for suffix, key in sel_keys:
                ch = choose(cands, key)
                chosen_by[suffix] = ch
                kp = f"d{depth}_B{b_total}_{obj}{suffix}"
                if suffix and (ch["lr"], ch["step"]) == (chosen_by[""]["lr"], chosen_by[""]["step"]):
                    for sp in ("cal", "val", "test"):
                        preds[f"{kp}_{sp}"] = preds[f"d{depth}_B{b_total}_{obj}_{sp}"]
                    continue
                judge.reset_trainable(seed=init_seed)
                judge.load_state(states[(float(ch["lr"]), int(ch["step"]))])
                if not suffix:
                    d_lora, d_head = judge.weight_deltas(init_state)
                preds[f"{kp}_cal"] = t29.predict_probs_batched(judge, store.get, store.seq_len, ca_ids).astype(np.float32)
                preds[f"{kp}_val"] = t29.predict_probs_batched(judge, store.get, store.seq_len, va_ids).astype(np.float32)
                preds[f"{kp}_test"] = t29.predict_probs_batched(judge, store.get, store.seq_len, test_ids).astype(np.float32)
            ch = chosen_by[""]
            rec = {
                "model_key": model_key, "suite": sname, "draw_id": draw_id, "depth": depth, "b_total": b_total,
                "n_train_items": n_tr, "n_val_items": n_va, "n_cal_items": n_ca, "objective": obj, "n_steps": n_steps,
                "init_seed": init_seed, "batch_seed": batch_seed, "selection_key": SELECT_KEY[sname],
                "selected_lr": float(ch["lr"]), "selected_step": int(ch["step"]),
                **{f"selected_{k}": ch[k] for k in ("val_brier", "val_rps", "val_ce", "val_pearson")},
                "delta_lora_fro": d_lora, "delta_head_fro": d_head, "zero_weight_delta": bool(d_lora == 0.0 or d_head == 0.0),
                "undefined_pearson_batches": undef, "total_candidate_batches": len(t29.LRS) * n_steps,
                "all_candidates": cands, "elapsed_seconds": round(time.time() - t1, 2),
            }
            if sname == "chaos3":
                rec["rpssel_lr"], rec["rpssel_step"] = float(chosen_by["_rpssel"]["lr"]), int(chosen_by["_rpssel"]["step"])
            nonfinite = [k for k in (f"d1_B{b_total}_{obj}_test",) if not np.isfinite(preds[k]).all()]
            rec["nonfinite_prediction_arrays"] = nonfinite
            records.append(rec)
            print(f"[{model_key} {sname} draw {draw_id}] B={b_total:4d} {obj:7s} lr={ch['lr']:.0e} step={ch['step']:3d} "
                  f"undef={undef} ({time.time() - t1:.0f}s)", flush=True)
    return preds, records


def run_train(model_key: str, sname: str, draws: list[int], gpu_limit_gb: float) -> None:
    t0 = time.time()
    device = torch.device("cuda:0")
    suite = load_bundle()["suites"][sname]
    n_cat = int(suite["K"])
    full_model, tok, p_exact = load_full(model_key, device)
    judge, digit_ids, split_layer, n_layers = build_judge(full_model, tok, device, n_cat=n_cat, move_prefix=False)
    del full_model
    torch.cuda.empty_cache()
    store = SuiteStore(model_key, sname, device, gpu_limit_gb)
    work = CACHE_ROOT / "work" / f"{model_key}__{sname}"
    work.mkdir(parents=True, exist_ok=True)
    for d in draws:
        if (work / f"draw_{d}_records.json").exists():
            print(f"[{model_key} {sname}] draw {d} already done, skip", flush=True)
            continue
        t1 = time.time()
        preds, records = train_draw(judge, store, model_key, sname, suite, d, device)
        np.savez_compressed(work / f"draw_{d}_preds.npz", **preds)
        (work / f"draw_{d}_records.json").write_text(json.dumps({"elapsed_seconds": round(time.time() - t1, 2), "records": records}) + "\n", encoding="utf-8")
        merge(model_key, sname, suite, p_exact, n_layers, split_layer, digit_ids, int(sum(p.numel() for p in judge.trainable_parameters())), store)
        print(f"[{model_key} {sname}] draw {d} saved ({time.time() - t1:.0f}s; total {time.time() - t0:.0f}s)", flush=True)


def merge(model_key, sname, suite, p_exact, n_layers, split_layer, digit_ids, n_trainable, store: SuiteStore) -> None:
    """Write results/predictions/{model}__{suite}.npz and provenance from all finished draws (called after every draw)."""
    work = CACHE_ROOT / "work" / f"{model_key}__{sname}"
    n_items, n_cat = len(suite["items"]), int(suite["K"])
    base_logits = np.full((n_items, n_cat), np.nan, dtype=np.float32)
    for iid, lg in store.meta["base_logits_k5"].items():
        base_logits[int(iid)] = np.asarray(lg[:n_cat], dtype=np.float32)
    sh = base_logits - np.nanmax(base_logits, axis=1, keepdims=True)
    base_probs = (np.exp(sh) / np.exp(sh).sum(1, keepdims=True)).astype(np.float32)
    merged = {"base_logits": base_logits, "base_probs": base_probs}
    records, timings = [], {}
    for d in DRAWS:
        rp = work / f"draw_{d}_records.json"
        if not rp.exists():
            continue
        dr = json.loads(rp.read_text(encoding="utf-8"))
        records.extend(dr["records"])
        timings[str(d)] = dr["elapsed_seconds"]
        with np.load(work / f"draw_{d}_preds.npz") as z:
            for k in z.files:
                merged[f"draw{d}_{k}"] = z[k]
    out_dir = RESULTS / "predictions"
    out_dir.mkdir(parents=True, exist_ok=True)
    npz_path = out_dir / f"{model_key}__{sname}.npz"
    tmp = out_dir / f".{model_key}__{sname}.tmp.npz"
    np.savez_compressed(tmp, **merged)
    tmp.replace(npz_path)
    spec = MODEL_SPECS[model_key]
    prov = {
        "model_key": model_key, "repo": spec["repo"], "model_snapshot": spec["snap"], "family": spec["family"],
        "nominal_params_b": spec["nominal_b"], "p_exact": p_exact, "p_lora_trainable": n_trainable,
        "suite": sname, "K": n_cat, "n_layers": n_layers, "split_layer": split_layer, "digit_ids": digit_ids,
        "top_k_blocks": t29.TOP_K_BLOCKS, "lora_rank": t29.LORA_RANK, "lora_alpha": t29.LORA_ALPHA, "chunk_size": t29.CHUNK_SIZE,
        "lrs": list(t29.LRS), "ckpt_fracs": list(t29.CKPT_FRACS), "weight_decay": t29.WEIGHT_DECAY, "grad_clip": t29.GRAD_CLIP,
        "pearson_std_tol": t29.PEARSON_STD_TOL, "selection_key": SELECT_KEY[sname], "objectives": list(objectives_for(model_key, sname)),
        "draws_done": sorted(int(k) for k in timings), "draw_elapsed_seconds": timings, "n_selected_runs": len(records),
        "n_zero_weight_delta_runs": sum(r["zero_weight_delta"] for r in records),
        "total_undefined_pearson_batches": sum(r["undefined_pearson_batches"] for r in records),
        "prefix_cache_bin_sha256": store.meta["bin_sha256"], "prefix_cache_tokens": store.meta["total_tokens"],
        "prefix_cache_items": store.meta["n_items"], "n_truncated_prompts": store.meta["n_truncated"],
        "predictions_npz": str(npz_path.relative_to(EXP_DIR)), "predictions_npz_sha256": sha256_file(npz_path),
        "gpu": torch.cuda.get_device_name(0), "torch": torch.__version__, "runs": records,
    }
    (out_dir / f"{model_key}__{sname}_provenance.json").write_text(json.dumps(prov, indent=1) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=("sanity", "extract", "train"))
    ap.add_argument("--model-key", required=True, choices=tuple(MODEL_SPECS))
    ap.add_argument("--suites", default="chaos3,alpha2,dices3,hs2")
    ap.add_argument("--draws", default="0,1,2,3,4")
    ap.add_argument("--gpu-cache-gb", type=float, default=24.0)
    a = ap.parse_args()
    assert os.environ.get("HF_HUB_OFFLINE") == "1", "set HF_HUB_OFFLINE=1"
    for k in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "XAI_API_KEY"):
        assert k not in os.environ, f"{k} must be unset"
    suites = [s for s in a.suites.split(",") if s]
    if a.phase == "sanity":
        with sdpa_kernel(SDPBackend.MATH):
            run_sanity(a.model_key)
    elif a.phase == "extract":
        run_extract(a.model_key, suites)
    else:
        for s in suites:
            run_train(a.model_key, s, [int(x) for x in a.draws.split(",")], a.gpu_cache_gb)


if __name__ == "__main__":
    main()
