#!/usr/bin/env python3
"""Exp 109 pilot & item library (CPU-only; byte-identical SUM_INSTR & render_user_message to Exp 100)."""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import re
import time
from pathlib import Path

import numpy as np
import exp109_lib as L

SCHEMA_VERSION = "exp109-pilot-results-v1"
PROMPT_VERSION = "exp109-prompts-v1-frozen-2026-12-21"
MASS_GATE = 0.5
TOKEN_CAP = 16384
CI_DRAWS = 2000
CI_SEED = L.GATE_SEED + 1
METRIC_ORDER = ("rps", "ce", "tvd", "spearman", "pearson")
SET_K = {s: 2 for s in L.SETS}
SET_LABELS = {s: ["1", "2"] for s in L.SETS}
FORBIDDEN_JUDGE_KEYS = (
    "counts",
    "counts_ignore_grame",
    "human",
    "n_votes",
    "votes",
    "is_factual",
    "hallucination_type",
    "hallucinated_span",
    "worker_id",
)

# Byte-identical to Exp 100 SUM_INSTR and render_user_message (DRAFT_REGISTRATION_109.md §7)
SUM_INSTR = (
    "Below are a news article and a one-sentence summary of it written by an automatic system. Decide whether the summary is factual with "
    "respect to the article. A summary is factual if everything it states is supported by the article or is a correct, widely known fact. "
    "A summary is not factual if it adds, changes or invents details (people, places, numbers, events, causes) that the article does not support, "
    "or if it contradicts the article.\n"
    "1 = the summary is not factual\n2 = the summary is factual\n"
)


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render_user_message(item: dict) -> str:
    s, f = item["set"], item["fields"]
    if s in L.SETS:
        return (
            SUM_INSTR
            + f"\n<article>\n{f['document']}\n</article>\n\n<summary>\n{f['summary']}\n</summary>\n\n"
            "Answer with a single digit (1 or 2) and nothing else."
        )
    raise ValueError(f"unknown set {s}")


_DUMMY_ITEM = dict(set=L.SETS[0], fields=dict(document="D", summary="S"))


def prompt_template_hash() -> str:
    return sha256_text(json.dumps([PROMPT_VERSION, SUM_INSTR, SET_LABELS, render_user_message(_DUMMY_ITEM)], sort_keys=True))


def _jsonl_gz(path):
    return [json.loads(l) for l in gzip.open(path, "rt", encoding="utf-8")]


def build_items(full_manifest_path, split: str = "pilot", counts_key: str = "counts"):
    rows = [r for r in _jsonl_gz(full_manifest_path) if r["split"] == split]
    inputs, human, bad = [], {}, []
    for r in sorted(rows, key=lambda r: (L.SETS.index(r["set"]), r["task_id"])):
        if sha256_text(r["document"]) != r["document_sha256"] or sha256_text(r["summary"]) != r["summary_sha256"]:
            bad.append(r["task_id"])
        inputs.append(
            dict(
                id=r["task_id"],
                set=r["set"],
                group_id=str(r["group_id"]),
                split=split,
                K=SET_K[r["set"]],
                labels=SET_LABELS[r["set"]],
                fields=dict(document=r["document"], summary=r["summary"]),
            )
        )
        human[r["task_id"]] = [int(x) for x in r[counts_key]]
    report = dict(
        split=split,
        n_items=len(inputs),
        hash_mismatches=len(bad),
        per_set={s: sum(i["set"] == s for i in inputs) for s in L.SETS},
    )
    if bad:
        raise ValueError(f"readiness failure: {len(bad)} text hash mismatches, e.g. {bad[:3]}")
    return inputs, human, report


def write_jsonl_gz(path, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as fh:
        for r in rows:
            fh.write((json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))


def read_jsonl_gz(path):
    return _jsonl_gz(path)


def assert_judge_input_clean(item: dict):
    bad = [k for k in FORBIDDEN_JUDGE_KEYS if k in item or k in item.get("fields", {})]
    if bad:
        raise ValueError(f"judge input carries human-side keys {bad}")
    if any(k in item or k in item.get("fields", {}) for k in ("system", "system_name", "model_name", "winner")):
        raise ValueError("judge input carries system identities")


def extract_label_probs(cands, ws_ids, lp_direct, lp_after_ws_fn):
    lp_direct = np.asarray(lp_direct, float)
    uniq = [sorted(set(int(i) for i in c)) for c in cands]
    if any(len(c) == 0 for c in uniq):
        raise ValueError("a label has no candidate token id")
    flat = [i for c in uniq for i in c]
    if len(flat) != len(set(flat)):
        raise ValueError("a token id is shared by two labels")
    pd_ = np.array([np.exp(lp_direct[c]).sum() for c in uniq])
    pv = np.zeros(len(uniq))
    wbest = None
    if len(ws_ids):
        ws = np.asarray(sorted(set(int(i) for i in ws_ids)))
        wbest = int(ws[np.argmax(lp_direct[ws])])
        pw = float(np.exp(lp_direct[wbest]))
        lp2 = np.asarray(lp_after_ws_fn(wbest), float)
        pv = pw * np.array([np.exp(lp2[c]).sum() for c in uniq])
    pr = pd_ + pv
    mass = float(pr.sum())
    if not np.isfinite(mass) or mass <= 0:
        raise ValueError("zero or non-finite candidate-token mass")
    return dict(
        p_raw=(pr / mass).tolist(),
        cand_mass=mass,
        mass_direct=float(pd_.sum()),
        mass_via_space=float(pv.sum()),
        ws_id=wbest,
        top_id=int(np.argmax(lp_direct)),
    )


def recover_partial_tail(path) -> int:
    p = Path(path)
    if not p.exists():
        return 0
    data = p.read_bytes()
    cut = len(data) if (not data or data.endswith(b"\n")) else data.rfind(b"\n") + 1
    for k, line in enumerate(data[:cut].splitlines()):
        try:
            json.loads(line)
        except ValueError as e:
            raise ValueError(f"{p}: line {k + 1} is corrupt JSON (not trailing partial line)") from e
    dropped = len(data) - cut
    if dropped:
        with p.open("r+b") as fh:
            fh.truncate(cut)
    return dropped


def forecast_items(backend, inputs, batch: int = 4, deadline_s=None, existing_ids=(), log=None, sink=None):
    t0 = time.time()
    records = []
    status = dict(stopped=None, n_done=0, batch_halvings=0)
    done_ids = set(existing_ids)
    todo = [it for it in inputs if it["id"] not in done_ids]
    s0 = 0
    bs = batch
    while s0 < len(todo):
        if deadline_s is not None and time.time() - t0 > deadline_s:
            status["stopped"] = "deadline"
            break
        bt = todo[s0 : s0 + bs]
        for it in bt:
            assert_judge_input_clean(it)
        texts = [backend.render(it) for it in bt]
        ntok = backend.n_tokens(texts)
        if max(ntok) > backend.max_tokens:
            status["stopped"] = "token_cap"
            status["offending_id"] = bt[int(np.argmax(ntok))]["id"]
            status["max_tokens_seen"] = int(max(ntok))
            break
        labels_list = [it["labels"] for it in bt]
        try:
            lp = backend.logprobs(texts, labels_list)
            cands0 = [backend.cand_ids(it["labels"]) for it in bt]
            ws = backend.ws_ids()
            wbest = [
                int(np.asarray(sorted(ws))[np.argmax(lp[i][np.asarray(sorted(ws))])]) if len(ws) else None
                for i in range(len(bt))
            ]
            lp2 = backend.logprobs(texts, labels_list, append_ids=wbest) if len(ws) else None
        except Exception as e:
            if type(e).__name__ != "OutOfMemoryError" or bs == 1:
                raise
            bs = max(1, bs // 2)
            status["batch_halvings"] += 1
            if hasattr(backend, "free_cache"):
                backend.free_cache()
            if log:
                log(f"{backend.name}: OOM, batch halved to {bs}")
            continue
        for i, it in enumerate(bt):
            ex = extract_label_probs(cands0[i], ws, lp[i], (lambda w, i=i: lp2[i]))
            ex.update(id=it["id"], set=it["set"], n_tokens=int(ntok[i]), judge=backend.name)
            records.append(ex)
        if sink:
            sink(records[-len(bt) :])
        status["n_done"] += len(bt)
        s0 += len(bt)
        if log:
            log(f"{backend.name} {status['n_done']}/{len(todo)}")
    return records, status


def loo_vote_reference(C):
    C = np.asarray(C, float)
    ok = C.sum(1) >= 2
    if not ok.any():
        return dict(rps=None, ce=None, tvd=None, n_summaries=0)
    C = C[ok]
    a, b = C[:, 0], C[:, 1]
    n = a + b
    rps_t = np.zeros(len(C))
    ce_t = np.zeros(len(C))
    for left_out, k in ((0, a), (1, b)):
        rest = C.copy()
        rest[:, left_out] -= 1
        share = np.where(k[:, None] > 0, rest / np.maximum(n - 1, 1)[:, None], 0.5)
        q = L.floor_probs(share)
        h = np.zeros_like(q)
        h[:, left_out] = 1.0
        w = k / n
        rps_t += w * L.rps(q, h)
        ce_t += w * L.ce(q, h)
    return dict(rps=float(rps_t.mean()), ce=float(ce_t.mean()), tvd=None, n_summaries=int(len(C)))


def elicitation_gate(records_by_judge, inputs_by_set):
    report, ok = {}, True
    for j, recs in records_by_judge.items():
        byid = {r["id"]: r for r in recs}
        for s, items in inputs_by_set.items():
            K = SET_K[s]
            ids = [i["id"] for i in items]
            missing = [i for i in ids if i not in byid]
            got = [byid[i] for i in ids if i in byid]
            fin = all(
                len(r["p_raw"]) == K
                and np.isfinite(r["p_raw"]).all()
                and abs(sum(r["p_raw"]) - 1.0) < 1e-6
                and min(r["p_raw"]) >= 0
                for r in got
            )
            masses = np.array([r["cand_mass"] for r in got]) if got else np.array([0.0])
            med = float(np.median(masses))
            cell_ok = (not missing) and fin and med >= MASS_GATE and bool(np.isfinite(masses).all())
            ok &= cell_ok
            report[f"{j}|{s}"] = dict(
                n=len(ids),
                n_missing=len(missing),
                finite_normalized_right_support=bool(fin),
                median_cand_mass=med,
                min_cand_mass=float(masses.min()),
                passes=bool(cell_ok),
            )
    return ok, report


def metric_panel(P, C, groups, draws: int = CI_DRAWS, seed: int = CI_SEED):
    P = np.asarray(P, float)
    C = np.asarray(C, float)
    N, J, K = P.shape
    H = C / C.sum(1, keepdims=True)
    hm = H @ np.arange(K, dtype=float)
    Hb = np.broadcast_to(H[:, None, :], P.shape)
    m = dict(rps=L.rps(P, Hb), ce=L.ce(P, Hb), tvd=L.tvd(P, Hb), xm=P @ np.arange(K, dtype=float))
    base = L.floor_probs(C.sum(0) / C.sum())
    uni = np.full(K, 1.0 / K)
    ref = {}
    for name, q in (("uniform", uni), ("split_base_rate_in_sample", base)):
        Q = np.broadcast_to(q, (N, K))
        ref[name] = dict(rps=float(L.rps(Q, H).mean()), ce=float(L.ce(Q, H).mean()), tvd=float(L.tvd(Q, H).mean()))
    ref["human_leave_one_vote_out"] = loo_vote_reference(C)
    out = []
    for j in range(J):
        sp = L.rank_corr(m["xm"][:, j], hm)
        pe = L.rank_corr(m["xm"][:, j], hm, True)
        row = dict(
            rps=float(m["rps"][:, j].mean()),
            ce=float(m["ce"][:, j].mean()),
            tvd=float(m["tvd"][:, j].mean()),
            spearman=float(sp) if math.isfinite(sp) else None,
            pearson=float(pe) if math.isfinite(pe) else None,
            rps_skill_points_vs_split_base_rate_in_sample=float(100.0 * (1.0 - float(m["rps"][:, j].mean()) / ref["split_base_rate_in_sample"]["rps"])),
            mean_p_factual=float(P[:, j, 1].mean()),
            human_factual_share=float(H[:, 1].mean()),
        )
        out.append(row)
    return out, ref
