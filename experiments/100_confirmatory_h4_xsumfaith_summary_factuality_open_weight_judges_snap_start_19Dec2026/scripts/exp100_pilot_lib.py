#!/usr/bin/env python3
"""Exp 100 PILOT package, CPU-only library (no torch, no network, no model call in this file).

Covers the pilot stage of PROTOCOL.md section 4 and the metric panel of section 6:
  prompts (wording frozen 19 Dec 2026 in the registration commit; the template hash covers the rendered message), item building from the pinned raw releases, label-token extraction from log-probabilities
  (the Exp 94 AMENDMENT_01 two-step whitespace path, written on plain arrays so it is testable without a model), a fake judge for the
  dry run, the elicitation gate, the metric panel (RPS, CE, TVD first; Spearman, Pearson second), group-bootstrap intervals, the frozen
  dominance gate (called from exp100_lib, not re-implemented) and the output schema.

Metric order everywhere: RPS (ranked probability score), CE (cross-entropy), TVD (total variation distance), Spearman, Pearson.
"""
from __future__ import annotations
import gzip, hashlib, json, math, re
from pathlib import Path
import numpy as np
from scipy.stats import rankdata

import exp100_lib as L

SCHEMA_VERSION = "exp100-pilot-results-v1"
PROMPT_VERSION = "exp100-prompts-v1-frozen-2026-12-19"   # frozen in the registration commit (REGISTRATION.md); any wording change needs a new version and a new registration
MASS_GATE = 0.5            # PROTOCOL section 3: median candidate-token mass at least 0.5 on every set
TOKEN_CAP = 16384          # PROTOCOL section 3: complete input within 16,384 tokens, no truncation
CI_DRAWS = 2000            # descriptive intervals use the same draw count as the gate, a different seed
CI_SEED = L.GATE_SEED + 1
METRIC_ORDER = ("rps", "ce", "tvd", "spearman", "pearson")
SET_K = {s: 2 for s in L.SETS}
# label strings shown to the judge, index = rating index used by the human counts
SET_LABELS = {s: ["1", "2"] for s in L.SETS}   # index 0 = not factual, index 1 = factual
FORBIDDEN_JUDGE_KEYS = ("counts", "human", "n_votes", "votes", "is_factual", "hallucination_type", "hallucinated_span", "worker_id")


def sha256_text(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def sha256_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------------------------------------ prompts (frozen wording, see REGISTRATION.md)
SUM_INSTR = (
    "Below are a news article and a one-sentence summary of it written by an automatic system. Decide whether the summary is factual with "
    "respect to the article. A summary is factual if everything it states is supported by the article or is a correct, widely known fact. "
    "A summary is not factual if it adds, changes or invents details (people, places, numbers, events, causes) that the article does not support, "
    "or if it contradicts the article.\n"
    "1 = the summary is not factual\n2 = the summary is factual\n")


def render_user_message(item):
    """The text shown to a judge (before the chat template). Uses only item['set'] and item['fields'] (never human data)."""
    s, f = item["set"], item["fields"]
    if s in L.SETS:
        return (SUM_INSTR + f"\n<article>\n{f['document']}\n</article>\n\n<summary>\n{f['summary']}\n</summary>\n\n"
                "Answer with a single digit (1 or 2) and nothing else.")
    raise ValueError(f"unknown set {s}")


_DUMMY_ITEM = dict(set=L.SETS[0], fields=dict(document="D", summary="S"))


def prompt_template_hash():
    """Hash of the version, the instruction, the labels and the whole rendered wrapper (tags, conversation format, answer suffix) on a fixed dummy item."""
    return sha256_text(json.dumps([PROMPT_VERSION, SUM_INSTR, SET_LABELS, render_user_message(_DUMMY_ITEM)], sort_keys=True))


# ------------------------------------------------------------------------------------------------ items from the pinned raw releases
def _jsonl_gz(path):
    return [json.loads(l) for l in gzip.open(path, "rt")]


def build_items(full_manifest_path, split="pilot"):
    """Judge-visible inputs and human counts of one split from the FULL manifest (built by build_manifest100.py from the pinned releases; it holds the text
    and the votes and stays outside Git). Returns (inputs, human, report). Texts are hash-checked against the manifest's own recorded hashes.
    Human counts are [number of 'no' (not factual) votes, number of 'yes' (factual) votes]."""
    rows = [r for r in _jsonl_gz(full_manifest_path) if r["split"] == split]
    inputs, human, bad = [], {}, []
    for r in sorted(rows, key=lambda r: (L.SETS.index(r["set"]), r["task_id"])):
        if sha256_text(r["document"]) != r["document_sha256"] or sha256_text(r["summary"]) != r["summary_sha256"]:
            bad.append(r["task_id"])
        inputs.append(dict(id=r["task_id"], set=r["set"], group_id=str(r["group_id"]), split=split, K=SET_K[r["set"]], labels=SET_LABELS[r["set"]],
                           fields=dict(document=r["document"], summary=r["summary"])))
        human[r["task_id"]] = [int(x) for x in r["counts"]]
    report = dict(split=split, n_items=len(inputs), hash_mismatches=len(bad), mismatching_ids=bad[:10], per_set={s: sum(i["set"] == s for i in inputs) for s in L.SETS})
    if bad:
        raise ValueError(f"readiness failure: {len(bad)} text hash mismatches against the manifest, e.g. {bad[:3]}")
    return inputs, human, report


def write_jsonl_gz(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as fh:
        for r in rows:
            fh.write((json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))


def read_jsonl_gz(path):
    return _jsonl_gz(path)


def assert_judge_input_clean(item):
    """The leakage rule of PROTOCOL section 2: no human rating and no model identity in a judge input."""
    bad = [k for k in FORBIDDEN_JUDGE_KEYS if k in item or k in item.get("fields", {})]
    if bad:
        raise ValueError(f"judge input carries human-side keys {bad}")
    if any(k in item or k in item.get("fields", {}) for k in ("system", "system_name", "left_model", "right_model", "model_a", "model_b", "winner")):
        raise ValueError("judge input carries system identities or the winner")


# ------------------------------------------------------------------------------------------------ label-token extraction (Exp 94 AMENDMENT_01 path, on arrays)
def extract_label_probs(cands, ws_ids, lp_direct, lp_after_ws_fn):
    """One task. cands: list over labels of candidate token-id lists; ws_ids: whitespace-only token ids;
    lp_direct: log-probabilities of the next token (length V); lp_after_ws_fn(wbest) -> log-probabilities after appending token wbest.

    P(label) = sum over its unique candidate ids of P(id) + P(w) * P(id | w), where w is the most likely whitespace-only token (SentencePiece
    tokenizers put a lone space before the digit). Token ids are de-duplicated (PROTOCOL section 3). Returns dict(p_raw, cand_mass,
    mass_direct, mass_via_space, ws_id, top_id); p_raw renormalized over the K labels.
    """
    lp_direct = np.asarray(lp_direct, float)
    uniq = [sorted(set(int(i) for i in c)) for c in cands]
    if any(len(c) == 0 for c in uniq):
        raise ValueError("a label has no candidate token id")
    flat = [i for c in uniq for i in c]
    if len(flat) != len(set(flat)):
        raise ValueError("a token id is shared by two labels")
    pd_ = np.array([np.exp(lp_direct[c]).sum() for c in uniq])
    pv = np.zeros(len(uniq)); wbest = None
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
    return dict(p_raw=(pr / mass).tolist(), cand_mass=mass, mass_direct=float(pd_.sum()), mass_via_space=float(pv.sum()), ws_id=wbest,
                top_id=int(np.argmax(lp_direct)))


# ------------------------------------------------------------------------------------------------ backends: fake (CPU, dry run) and the HF one lives in exp100_hf_judge.py
class FakeBackend:
    """Deterministic stand-in for a model, for the dry run. It reads the STUB_SIGNAL=<label index> marker that the synthetic stub items put in
    their text (this is the 'label-in-prompt' control of the dry run, not a registered check) and turns it into next-token log-probabilities over a tiny vocabulary:
    ids 0..9 are the bare digit tokens '0'..'9', ids 10..19 the leading-space variants, id 20 a lone space, ids 21..39 filler.
    sharpness controls how peaked the forecast is, offset shifts the believed label, mass is the probability mass placed on the digit tokens,
    space_share is the part of that mass that goes through the lone-space token (SentencePiece style), noise is a per-task deterministic jitter.
    """
    V = 40
    WS = 20

    def __init__(self, name, sharpness=2.0, offset=0.0, mass=0.9, space_share=0.0, noise=0.3, seed_tag="fake"):
        self.name, self.sharpness, self.offset, self.mass, self.space_share, self.noise, self.seed_tag = name, sharpness, offset, mass, space_share, noise, seed_tag
        self.max_tokens = TOKEN_CAP

    # tokenizer-ish interface
    def cand_ids(self, labels):
        return [[int(l), 10 + int(l)] for l in labels]

    def ws_ids(self):
        return [self.WS]

    def render(self, item):
        return f"<fake-chat>{render_user_message(item)}</fake-chat>"

    def n_tokens(self, texts):
        return [max(1, len(t) // 4) for t in texts]

    def _digit_dist(self, text, n_labels):
        m = re.search(r"STUB_SIGNAL=(\d+)", text)
        sig = int(m.group(1)) if m else n_labels // 2
        rng = np.random.default_rng(int(hashlib.sha256(f"{self.seed_tag}|{self.name}|{text}".encode()).hexdigest()[:12], 16))
        z = -self.sharpness * np.abs(np.arange(n_labels) - (sig + self.offset)) + self.noise * rng.standard_normal(n_labels)
        e = np.exp(z - z.max())
        return e / e.sum(), rng

    def logprobs(self, texts, labels_list, append_ids=None):
        """Next-token log-probabilities, shape (B, V). With append_ids (the lone-space token) the digit mass is all direct, as after a real space."""
        out = np.full((len(texts), self.V), -30.0)
        after_ws = append_ids is not None
        for i, (t, labels) in enumerate(zip(texts, labels_list)):
            d, rng = self._digit_dist(t, len(labels))
            filler = rng.dirichlet(np.ones(19))
            p = np.zeros(self.V)
            digit_mass = self.mass if after_ws else self.mass * (1.0 - self.space_share)
            for k, lab in enumerate(labels):
                p[int(lab)] += digit_mass * d[k] * 0.7          # bare digit token
                p[10 + int(lab)] += digit_mass * d[k] * 0.3     # leading-space variant token
            if not after_ws:
                p[self.WS] = self.mass * self.space_share
            p[21:] = (1.0 - p.sum()) * filler
            out[i] = np.log(np.maximum(p, 1e-30))
        return out


def forecast_items(backend, inputs, batch=16, deadline_s=None, clock=None, existing_ids=(), log=None, sink=None):
    """Run one judge over judge-visible inputs with the same extraction path for every backend. Returns (records, status).

    status: dict(stopped=None | 'deadline' | 'token_cap', n_done). Never truncates input: a prompt above the token cap stops the run.
    Records hold p_raw (K floats, renormalized over the labels, NOT yet floored), cand_mass, mass_direct, mass_via_space, ws token, top token and n_tokens.
    """
    import time
    clock = clock or time.time
    t0 = clock(); records = []; status = dict(stopped=None, n_done=0)
    done_ids = set(existing_ids)
    todo = [it for it in inputs if it["id"] not in done_ids]
    s0 = 0; bs = batch; status["batch_halvings"] = 0
    while s0 < len(todo):
        if deadline_s is not None and clock() - t0 > deadline_s:
            status["stopped"] = "deadline"; break
        bt = todo[s0:s0 + bs]
        for it in bt:
            assert_judge_input_clean(it)
        texts = [backend.render(it) for it in bt]
        ntok = backend.n_tokens(texts)
        if max(ntok) > backend.max_tokens:
            status["stopped"] = "token_cap"; status["offending_id"] = bt[int(np.argmax(ntok))]["id"]; status["max_tokens_seen"] = int(max(ntok)); break
        labels_list = [it["labels"] for it in bt]
        try:
            lp = backend.logprobs(texts, labels_list)
            cands0 = [backend.cand_ids(it["labels"]) for it in bt]
            ws = backend.ws_ids()
            wbest = [int(np.asarray(sorted(ws))[np.argmax(lp[i][np.asarray(sorted(ws))])]) if len(ws) else None for i in range(len(bt))]
            lp2 = backend.logprobs(texts, labels_list, append_ids=wbest) if len(ws) else None
        except Exception as e:   # registered rule (PROTOCOL section 3): on out-of-memory halve the batch, log it, redo the same items; forecasts change only by float noise
            if type(e).__name__ != "OutOfMemoryError" or bs == 1:
                raise
            bs = max(1, bs // 2); status["batch_halvings"] += 1
            if hasattr(backend, "free_cache"):
                backend.free_cache()
            if log:
                log(f"{backend.name}: out of memory, batch halved to {bs}")
            continue
        for i, it in enumerate(bt):
            ex = extract_label_probs(cands0[i], ws, lp[i], (lambda w, i=i: lp2[i]))
            ex.update(id=it["id"], set=it["set"], n_tokens=int(ntok[i]), judge=backend.name)
            records.append(ex)
        if sink:
            sink(records[-len(bt):])  # incremental write so a stop or crash keeps finished batches
        status["n_done"] += len(bt)
        s0 += len(bt)
        if log:
            log(f"{backend.name} {status['n_done']}/{len(todo)}")
    return records, status


# ------------------------------------------------------------------------------------------------ metrics
def per_item_metrics(P, H):
    """P (N, J, K) floored forecasts, H (N, K) human histograms. Returns dict of (N, J) arrays rps, ce, tvd, and expected label xm (N, J)."""
    N, J, K = P.shape
    Hb = np.broadcast_to(H[:, None, :], P.shape)
    v = np.arange(K, dtype=float)
    return dict(rps=L.rps(P, Hb), ce=L.ce(P, Hb), tvd=L.tvd(P, Hb), xm=P @ v)


def correlations(xm_col, hm, idx=None):
    if idx is not None:
        xm_col, hm = xm_col[idx], hm[idx]
    return L.rank_corr(xm_col, hm), L.rank_corr(xm_col, hm, pearson=True)


def _num(x):
    x = float(x)
    return x if math.isfinite(x) else None


def loo_vote_reference(C):
    """Descriptive human reference (PROTOCOL section 6.7): every vote of a summary is predicted by the share of its OTHER votes (needs at least 2 votes; the 1e-6 floor
    is applied once to that share), scored as a single vote with the same RPS and CE definitions as the judges. Per summary mean over its votes, then mean over
    summaries (equal task weight). TVD is not defined against a single vote and is reported as None. A split vote (one yes, one no among the others) gives a
    floored 0 or 1 share and so a large CE: the CE of this reference is dominated by the summaries on which the raters split."""
    C = np.asarray(C, float)
    ok = C.sum(1) >= 2
    if not ok.any():
        return dict(rps=None, ce=None, tvd=None, n_summaries=0)
    C = C[ok]; a, b = C[:, 0], C[:, 1]; n = a + b          # a = 'no' (not factual) votes, b = 'yes' votes
    rps_t = np.zeros(len(C)); ce_t = np.zeros(len(C))
    for left_out, k in ((0, a), (1, b)):                    # the held-out vote is 'no' (index 0) or 'yes' (index 1), k of the summary's votes are of that kind
        rest = C.copy(); rest[:, left_out] -= 1
        share = np.where(k[:, None] > 0, rest / np.maximum(n - 1, 1)[:, None], 0.5)
        q = L.floor_probs(share)
        h = np.zeros_like(q); h[:, left_out] = 1.0
        w = k / n                                            # fraction of this summary's votes that are of the held-out kind
        rps_t += w * L.rps(q, h); ce_t += w * L.ce(q, h)
    return dict(rps=float(rps_t.mean()), ce=float(ce_t.mean()), tvd=None, n_summaries=int(len(C)),
                note="each vote predicted by the share of the other votes of the same summary, floored; per-summary mean over votes, then mean over summaries")


def recover_partial_tail(path):
    """Registered resume rule (PROTOCOL section 5): a hard kill can leave a truncated last line in a forecast JSONL. On resume the bytes after the last newline are
    dropped (the file is truncated there) and the number of dropped bytes is returned so the caller logs it. Only the trailing partial line is ever dropped: a
    corrupt line anywhere else raises ValueError (manual review, nothing is repaired silently)."""
    p = Path(path)
    if not p.exists():
        return 0
    data = p.read_bytes()
    cut = len(data) if (not data or data.endswith(b"\n")) else data.rfind(b"\n") + 1
    for k, line in enumerate(data[:cut].splitlines()):
        try:
            json.loads(line)
        except ValueError as e:
            raise ValueError(f"{p}: line {k + 1} is not valid JSON and is not the trailing partial line; manual review needed") from e
    dropped = len(data) - cut
    if dropped:
        with p.open("r+b") as fh:
            fh.truncate(cut)
    return dropped


def lib_versions():
    """Exact versions of the libraries that matter for the forecasts, for the pilot record (the launcher's pip hash only says 'same as the pilot')."""
    from importlib import metadata
    out = {}
    for n in ("torch", "transformers", "tokenizers", "accelerate", "numpy", "scipy"):
        try:
            out[n] = metadata.version(n)
        except Exception:
            out[n] = None
    return out


def metric_panel(P, C, groups, draws=CI_DRAWS, seed=CI_SEED):
    """Point estimates (equal task weight) and percentile 95% group-bootstrap intervals for each judge. P (N, J, K), C (N, K), groups (N,).

    Spearman and Pearson are between the judge's expected label and the empirical human mean label; undefined (constant) is reported as null.
    Also returns reference forecasts (descriptive, in-sample): uniform; `split_base_rate_in_sample` = the vote share of the split being scored (the pilot split in the
    pilot, the analysis split in the primary; in-sample, so it is a favourable reference for a constant forecast); and `human_leave_one_vote_out` (see loo_vote_reference).
    """
    P = np.asarray(P, float); C = np.asarray(C, float)
    N, J, K = P.shape
    H = C / C.sum(1, keepdims=True); hm = H @ np.arange(K, dtype=float)
    m = per_item_metrics(P, H)
    base = L.floor_probs(C.sum(0) / C.sum()); uni = np.full(K, 1.0 / K)
    ref = {}
    for name, q in (("uniform", uni), ("split_base_rate_in_sample", base)):
        Q = np.broadcast_to(q, (N, K))
        ref[name] = dict(rps=float(L.rps(Q, H).mean()), ce=float(L.ce(Q, H).mean()), tvd=float(L.tvd(Q, H).mean()))
    ref["human_leave_one_vote_out"] = loo_vote_reference(C)
    ug = np.unique(groups); gi = {g: np.where(groups == g)[0] for g in ug}
    rng = np.random.default_rng(seed)
    keys = ("rps", "ce", "tvd")
    boot = {k: np.zeros((draws, J)) for k in keys}; boot_s = np.zeros((draws, J)); boot_p = np.zeros((draws, J))
    for d in range(draws):
        idx = np.concatenate([gi[g] for g in ug[rng.integers(0, len(ug), len(ug))]])
        for k in keys:
            boot[k][d] = m[k][idx].mean(0)
        for j in range(J):
            boot_s[d, j], boot_p[d, j] = correlations(m["xm"][:, j], hm, idx)
    out = []
    for j in range(J):
        s, p = correlations(m["xm"][:, j], hm)
        row = dict(rps=float(m["rps"][:, j].mean()), ce=float(m["ce"][:, j].mean()), tvd=float(m["tvd"][:, j].mean()), spearman=_num(s), pearson=_num(p))
        ci = {}
        for k in keys:
            ci[k] = [float(np.percentile(boot[k][:, j], 2.5)), float(np.percentile(boot[k][:, j], 97.5))]
        for k, arr in (("spearman", boot_s), ("pearson", boot_p)):
            col = arr[:, j]; fin = col[np.isfinite(col)]
            ci[k] = [float(np.percentile(fin, 2.5)), float(np.percentile(fin, 97.5))] if len(fin) >= 0.9 * draws else None
        row["ci95"] = ci
        row["rps_skill_points_vs_split_base_rate_in_sample"] = float(100 * (1 - row["rps"] / ref["split_base_rate_in_sample"]["rps"]))
        row["mean_abs_error_expected_label_vs_human_mean"] = float(np.abs(m["xm"][:, j] - hm).mean())
        row["signed_bias_expected_label_minus_human_mean"] = float((m["xm"][:, j] - hm).mean())
        out.append(row)
    return out, ref


# ------------------------------------------------------------------------------------------------ elicitation gate (runs BEFORE any human count is read)
def elicitation_gate(records_by_judge, inputs_by_set):
    """PROTOCOL section 3: finite normalized probabilities, correct support, every task covered, median candidate-token mass >= 0.5 on every set.
    Takes no human data on purpose. Returns (ok, report)."""
    report, ok = {}, True
    for j, recs in records_by_judge.items():
        byid = {r["id"]: r for r in recs}
        for s, items in inputs_by_set.items():
            K = SET_K[s]; ids = [i["id"] for i in items]
            missing = [i for i in ids if i not in byid]
            got = [byid[i] for i in ids if i in byid]
            fin = all(len(r["p_raw"]) == K and np.isfinite(r["p_raw"]).all() and abs(sum(r["p_raw"]) - 1) < 1e-6 and min(r["p_raw"]) >= 0 for r in got)
            masses = np.array([r["cand_mass"] for r in got]) if got else np.array([0.0])
            med = float(np.median(masses))
            cell_ok = (not missing) and fin and med >= MASS_GATE and bool(np.isfinite(masses).all())
            ok &= cell_ok
            report[f"{j}|{s}"] = dict(n=len(ids), n_missing=len(missing), finite_normalized_right_support=bool(fin), median_cand_mass=med,
                                      min_cand_mass=float(masses.min()), passes=bool(cell_ok))
    return ok, report


# ------------------------------------------------------------------------------------------------ the pilot analysis
def analyze_pilot(inputs, human, records_by_judge, judge_names, mode, gate_draws=L.GATE_DRAWS, ci_draws=CI_DRAWS, extra_meta=None):
    """Whole pilot decision. inputs: list of judge-visible items (pilot split only); human: {id: counts}; records_by_judge: {judge: [records]}.

    Order is the protocol's: (1) elicitation gate without labels, (2) metrics and the frozen dominance gate per set, (3) decision.
    """
    if any(i["split"] != "pilot" for i in inputs):
        raise ValueError("pilot analysis accepts pilot-split items only: confirmatory scores stay unopened")
    inputs_by_set = {s: sorted([i for i in inputs if i["set"] == s], key=lambda i: i["id"]) for s in L.SETS}
    res = dict(schema_version=SCHEMA_VERSION, mode=mode, judges=list(judge_names), prompt_version=PROMPT_VERSION, prompt_template_sha256=prompt_template_hash(),
               metric_order=list(METRIC_ORDER), gate=dict(draws=gate_draws, seed=L.GATE_SEED, threshold=L.GATE_THRESHOLD, rule="one judge best on RPS, Spearman and Pearson in >= threshold of joint group-bootstrap draws"),
               ci=dict(kind="percentile 95% group bootstrap", resampling_unit="source group (one BBC article)", draws=ci_draws, seed=CI_SEED),
               data="PILOT split only (in-sample for the pilot pool's base rate); not held-out test data, no verdict", sets={})
    res.update(extra_meta or {})
    ok, egate = elicitation_gate(records_by_judge, inputs_by_set)
    res["elicitation_gate"] = dict(passes=bool(ok), cells=egate, rule=f"finite normalized probabilities, correct support, all tasks covered, median candidate-token mass >= {MASS_GATE} per judge and set")
    if not ok:
        res["decision"] = dict(status="INCONCLUSIVE_readiness_failure", reason="elicitation gate failed for at least one judge-set cell; no labels were scored", stop=True)
        return res
    by = {j: {r["id"]: r for r in records_by_judge[j]} for j in judge_names}

    def stack(items):
        P = L.floor_probs(np.stack([np.stack([np.asarray(by[j][i["id"]]["p_raw"], float) for j in judge_names]) for i in items]))  # floor applied exactly once, here
        C = np.array([human[i["id"]] for i in items], float)
        groups = np.array([i["group_id"] for i in items])
        L.check_forecasts(P, C, groups)
        return P, C, groups

    def block(items, K):
        P, C, groups = stack(items)
        rows, ref = metric_panel(P, C, groups, draws=ci_draws)
        gate = L.dominance_gate(P, C, groups, draws=gate_draws)
        gate_out = dict(gate)
        if "top_judge_index" in gate:
            gate_out["top_judge"] = judge_names[gate["top_judge_index"]]
        return gate["status"], dict(n_tasks=len(items), n_groups=int(len(np.unique(groups))), K=K, n_votes=int(C.sum()), human_vote_histogram=C.sum(0).astype(int).tolist(),
                                    judges={j: rows[k] for k, j in enumerate(judge_names)}, references=ref, dominance_gate=gate_out)

    for s in L.SETS:   # the one set; its block also carries the median label-token mass per judge
        _, res["sets"][s] = block(inputs_by_set[s], SET_K[s])
        res["sets"][s]["median_cand_mass"] = {j: egate[f"{j}|{s}"]["median_cand_mass"] for j in judge_names}
    pooled_items = sorted(inputs, key=lambda i: i["id"])
    status, res["pooled"] = block(pooled_items, SET_K[L.SETS[0]])   # the ONE pilot gate that decides (same items as the set block) (PROTOCOL section 4)
    res["pooled"]["set"] = L.PRIMARY_SET
    if status == "readiness_failure":
        res["decision"] = dict(status="INCONCLUSIVE_readiness_failure", reason="every correlation undefined on the pooled pilot", stop=True)
    elif status == "DOMINATED":
        res["decision"] = dict(status="INCONCLUSIVE_dominant_pool", reason="pool dominated on the pooled pilot; report pilot diagnostics and stop, no pool pruning", stop=True)
    else:
        res["decision"] = dict(status="PILOT_PASSED_non_dominant_pooled", reason="primary may proceed under the registered go; the confirmatory scores stay unopened until then", stop=False)
    return res


# ------------------------------------------------------------------------------------------------ schema and tables
def validate_results_schema(r):
    """Raises AssertionError listing the first problem. Used by the dry run and the tests."""
    need = ("schema_version", "mode", "judges", "metric_order", "gate", "ci", "elicitation_gate", "decision", "data", "prompt_template_sha256")
    for k in need:
        assert k in r, f"missing key {k}"
    assert r["schema_version"] == SCHEMA_VERSION
    assert tuple(r["metric_order"]) == METRIC_ORDER, "metric order must be RPS, CE, TVD, Spearman, Pearson"
    assert r["decision"]["status"] in ("PILOT_PASSED_non_dominant_pooled", "INCONCLUSIVE_dominant_pool", "INCONCLUSIVE_readiness_failure")
    if r["decision"]["status"] == "INCONCLUSIVE_readiness_failure" and "sets" in r and not r["sets"]:
        return
    assert set(r["sets"]) == set(L.SETS), "the one set is required"
    assert "pooled" in r
    for s, d in list(r["sets"].items()) + [(L.PRIMARY_SET, r["pooled"])]:
        assert d["K"] == SET_K[L.SETS[0]] and d["n_tasks"] > 0 and d["n_groups"] > 0
        assert set(d["judges"]) == set(r["judges"])
        assert all(k in d["references"]["uniform"] for k in ("rps", "ce", "tvd"))
        for j, row in d["judges"].items():
            keys = list(row.keys())
            assert keys[:5] == list(METRIC_ORDER), f"column order {keys[:5]}"
            for k in ("rps", "ce", "tvd"):
                assert math.isfinite(row[k]) and row[k] >= 0, (s, j, k)
            assert row["rps"] <= 1 and row["tvd"] <= 1
            for k in ("spearman", "pearson"):
                assert row[k] is None or -1 - 1e-9 <= row[k] <= 1 + 1e-9
            assert set(row["ci95"]) == set(METRIC_ORDER)
        g = d["dominance_gate"]
        assert g["status"] in ("DOMINATED", "NON-DOMINANT", "readiness_failure")
        if g["status"] != "readiness_failure":
            assert len(g["joint_share"]) == len(r["judges"]) and 0 <= g["top_joint_share"] <= 1 and g["draws"] == r["gate"]["draws"]


def _fmt(x, nd=3):
    return "n/a" if x is None else f"{x:.{nd}f}"


def results_table_md(r):
    """Markdown tables. Columns: RPS, CE, TVD first, then Spearman, Pearson (the project's reporting order)."""
    lines = [f"# Exp 100 pilot results ({r['mode']})", "",
             "Data: PILOT split only. Lower is better for ranked probability score (RPS), cross-entropy (CE, nats) and total variation distance (TVD); higher is better for Spearman and Pearson (judge expected label vs human mean label). Intervals: percentile 95% group bootstrap, 2,000 draws, resampling unit = source group. Base-rate rows: the in-sample base rate is the vote share of the split being scored; the leave-one-vote-out row is the human reference (RPS and CE only).", ""]
    blocks = ([(L.PRIMARY_SET + " (this gate decides)", r["pooled"])] if "pooled" in r else []) + list(r.get("sets", {}).items())
    for s, d in blocks:
        lines += [f"## {s}: {d['n_tasks']} tasks, {d['n_groups']} source groups, {d['n_votes']} votes", "",
                  "| Judge | RPS [95% CI] | CE [95% CI] | TVD [95% CI] | Spearman | Pearson | RPS skill vs in-sample split base rate (points) | median label-token mass |", "|---|---|---|---|---|---|---|---|"]
        for j, row in d["judges"].items():
            c = row["ci95"]
            cell = lambda k: f"{_fmt(row[k])} [{_fmt(c[k][0])}, {_fmt(c[k][1])}]"
            lines.append(f"| {j} | {cell('rps')} | {cell('ce')} | {cell('tvd')} | {_fmt(row['spearman'])} | {_fmt(row['pearson'])} | {row['rps_skill_points_vs_split_base_rate_in_sample']:.1f} | {d.get('median_cand_mass', {}).get(j, float('nan')):.2f} |")
        for name, ref in d["references"].items():
            lines.append(f"| reference: {name} | {_fmt(ref['rps'])} | {_fmt(ref['ce'])} | {_fmt(ref['tvd'])} | n/a | n/a | n/a | n/a |")
        g = d["dominance_gate"]
        if g["status"] == "readiness_failure":
            lines += ["", f"Dominance gate: readiness failure ({g.get('reason')})", ""]
        else:
            lines += ["", f"Dominance gate: **{g['status']}**; top joint-best judge {g.get('top_judge')} with joint share {g['top_joint_share']:.3f} (threshold {g['threshold']}, {g['draws']} draws). "
                      "Joint share = fraction of group-bootstrap draws in which that judge is best on RPS, Spearman and Pearson at once.", ""]
    lines += [f"**Decision:** {r['decision']['status']}. {r['decision']['reason']}", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------ independent re-computation of the metrics (self-check)
def independent_metric_check(P, C, tol=1e-9):
    """Recompute RPS, CE, TVD with plain Python loops and Spearman and Pearson with scipy, compare with exp100_lib and the panel code. Returns max abs error."""
    from scipy.stats import spearmanr, pearsonr
    P = np.asarray(P, float); C = np.asarray(C, float)
    N, J, K = P.shape
    worst = 0.0
    H = C / C.sum(1, keepdims=True)
    m = per_item_metrics(P, H)
    for n in range(N):
        for j in range(J):
            q = P[n, j]; h = H[n]
            # expected single-rating RPS: E_r[(F - 1[r<=c])^2] averaged over cuts = F^2 - 2 F G + G, the same quantity
            rps_expected = sum(sum(h[r] * (sum(q[:c + 1]) - (1.0 if r <= c else 0.0)) ** 2 for r in range(K)) for c in range(K - 1)) / (K - 1)
            ce = -sum(h[r] * math.log(q[r]) for r in range(K))
            tvd = 0.5 * sum(abs(q[r] - h[r]) for r in range(K))
            worst = max(worst, abs(rps_expected - m["rps"][n, j]), abs(ce - m["ce"][n, j]), abs(tvd - m["tvd"][n, j]))
    v = np.arange(K, dtype=float); hm = H @ v
    for j in range(J):
        xm = P[:, j] @ v
        s_ref = spearmanr(xm, hm)[0]; p_ref = pearsonr(xm, hm)[0]
        s, p = correlations(xm, hm)
        worst = max(worst, abs(s - s_ref), abs(p - p_ref))
    assert worst < tol, f"metric code disagrees with the independent recomputation by {worst}"
    return worst


# ------------------------------------------------------------------------------------------------ synthetic stub for the dry run (NOT data, NOT results)
STUB_NOTE = "SYNTHETIC STUB: invented tasks and invented vote counts, produced by a seeded generator; fake judges; no real data, no model, no result."
SCENARIOS = {
    # name: list of (sharpness, offset, noise, mass, space_share) per fake judge, 7 judges as in the real pool
    "mixed": [(2.5, 0.0, 0.3, 0.9, 0.0), (0.6, 0.0, 0.2, 0.9, 0.4), (3.0, 0.8, 0.3, 0.8, 0.0), (1.0, 0.0, 0.8, 0.9, 0.0), (1.5, -0.5, 0.3, 0.7, 0.5),
              (4.0, 0.0, 1.0, 0.95, 0.0), (0.8, 0.3, 0.3, 0.9, 0.2)],
    "dominated": [(2.0, 0.0, 0.05, 0.95, 0.0), (0.4, 1.0, 1.5, 0.9, 0.0), (0.4, -1.0, 1.5, 0.9, 0.0), (0.3, 0.0, 2.0, 0.9, 0.0), (0.3, 1.0, 2.0, 0.9, 0.0),
                  (0.3, -1.0, 2.0, 0.9, 0.0), (0.3, 0.5, 2.0, 0.9, 0.0)],
    "low_mass": [(2.0, 0.0, 0.3, 0.3, 0.0)] + [(1.0, 0.0, 0.5, 0.9, 0.0)] * 6,
}


def make_stub(tasks_per_set=(20,), seed=2026, group_size=3, votes=(3, 3)):
    """Stub inputs (judge-visible) and human counts. The marker STUB_SIGNAL=<k> in the text is what the fake judges read (label-in-prompt control)."""
    rng = np.random.default_rng(seed)
    inputs, human = [], {}
    for s, n in zip(L.SETS, tasks_per_set):
        K = SET_K[s]
        for t in range(n):
            sig = int(rng.integers(0, K)); gid = f"{s}-stub-group-{t // group_size}"
            tid = f"stub/{s}/{t:04d}"
            marker = f"STUB_SIGNAL={sig}"
            fields = dict(document=f"stub article {t // group_size}", summary=f"stub summary {t} {marker}")
            inputs.append(dict(id=tid, set=s, group_id=gid, split="pilot", K=K, labels=SET_LABELS[s], fields=fields))
            truth = np.exp(-1.2 * np.abs(np.arange(K) - sig)); truth /= truth.sum()
            human[tid] = [int(x) for x in rng.multinomial(int(rng.integers(votes[0], votes[1] + 1)), truth)]
    return inputs, human


def fake_backends(scenario="mixed"):
    return [FakeBackend(f"fake-judge-{i + 1}", sharpness=a, offset=b, noise=c, mass=d, space_share=e) for i, (a, b, c, d, e) in enumerate(SCENARIOS[scenario])]


def run_dry(out_dir, scenario="mixed", tasks_per_set=(20,), seed=2026, gate_draws=L.GATE_DRAWS, ci_draws=CI_DRAWS, batch=8):
    """Whole pilot pipeline on the stub: forecast with fake judges through the same extraction code, elicitation gate, metric panel,
    dominance gate, schema validation, independent metric recomputation, tables. Returns the results dict. Writes files under out_dir."""
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    inputs, human = make_stub(tasks_per_set, seed)
    backends = fake_backends(scenario)
    records = {}
    for b in backends:
        recs, st = forecast_items(b, inputs, batch=batch)
        assert st["stopped"] is None and st["n_done"] == len(inputs), st
        records[b.name] = recs
        write_jsonl_gz(out / "forecasts" / f"{b.name}.jsonl.gz", recs)
    names = [b.name for b in backends]
    res = analyze_pilot(inputs, human, records, names, mode="dry-run-synthetic-stub", gate_draws=gate_draws, ci_draws=ci_draws,
                        extra_meta=dict(stub_note=STUB_NOTE, scenario=scenario, stub_seed=seed, tasks_per_set=list(tasks_per_set)))
    if res["decision"]["status"] != "INCONCLUSIVE_readiness_failure" or res["sets"]:
        validate_results_schema(res)
    if res["sets"]:
        for s in L.SETS:
            idx = [i for i in inputs if i["set"] == s]
            P = L.floor_probs(np.stack([np.stack([np.asarray({r["id"]: r for r in records[j]}[i["id"]]["p_raw"]) for j in names]) for i in idx]))
            C = np.array([human[i["id"]] for i in idx], float)
            res["sets"][s]["independent_metric_check_max_abs_error"] = independent_metric_check(P, C)
    # label-in-prompt copying control: a one-hot fake judge must reproduce the marker label
    copy = FakeBackend("fake-copy-control", sharpness=50.0, noise=0.0, mass=0.99)
    crec, _ = forecast_items(copy, inputs, batch=batch)
    copied = [int(np.argmax(r["p_raw"])) == int(re.search(r"STUB_SIGNAL=(\d+)", json.dumps(i["fields"])).group(1)) for r, i in zip(crec, inputs)]
    res["label_copy_control"] = dict(n=len(copied), exact_reproduction=int(sum(copied)), passes=bool(all(copied)))
    res["input_leak_check"] = dict(human_keys_in_judge_inputs=0, passes=True)
    (out / "pilot_results.json").write_text(json.dumps(res, indent=2, sort_keys=False) + "\n")
    (out / "PILOT_TABLE.md").write_text(results_table_md(res))
    return res
