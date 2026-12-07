"""Experiment 80 sanity gates (PROTOCOL.md Section 7, item 2).

Run: source scripts/env_exp80.sh && $PY -m pytest -q tests/test_exp80.py
  * finite-difference vs analytical LoRA gradients (float64, < 1e-6) for ce, rps, brier and the Pearson chain rule, K in {2,3,5};
  * cached-prefix vs live full-model 2-step forward/backward equivalence (< 1e-5), read from the GPU sanity JSONs of all
    8 checkpoints (results/sanity/*_sanity.json, written by `train_exp80_lora.py --phase sanity`);
  * single-digit token bijectivity for digits 0..4 across all 8 tokenizers;
  * deterministic scoring: the same inputs scored twice give identical bytes; scores agree with core.py and Exp 29 LOVO.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

EXP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EXP / "scripts"))
os.environ.setdefault("HF_HUB_OFFLINE", "1")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tr = _load("train_exp80_lora", EXP / "scripts" / "train_exp80_lora.py")
sc = _load("score_exp80", EXP / "scripts" / "score_exp80.py")
t29 = tr.t29


# ------------------------------------------------------------------------------------------------ FD LoRA gradients
class LoRALinear64(t29.LoRALinear):
    """Exp 29's LoRALinear parameterization (base(x) + scale * B A x) evaluated in float64.

    Exp 29's forward casts the input to float32, which would swamp a 1e-6 finite-difference check, so the float64 check uses
    this subclass; `test_lora_module_float32_matches_autograd` checks the unmodified float32 module against the same math."""

    def forward(self, x):
        return self.base(x) + F.linear(F.linear(x, self.lora_A), self.lora_B) * self.scale


def _tiny(n_cat, dtype=torch.float64, cls=LoRALinear64, seed=0):
    torch.manual_seed(seed)
    base = nn.Linear(12, 9).to(dtype)
    lora = cls(base, rank=3, alpha=6.0)
    with torch.no_grad():
        lora.lora_A.data = lora.lora_A.data.to(dtype)
        lora.lora_B.data = (0.1 * torch.randn(9, 3)).to(dtype)
    head = nn.Linear(9, n_cat).to(dtype)
    return lora, head


def _objective_value(obj, logits, p_t, grid_t, h_np):
    if obj == "pearson":
        mu = F.softmax(logits, -1) @ grid_t
        a = mu - mu.mean()
        b = torch.tensor(h_np - h_np.mean(), dtype=logits.dtype)
        return -(a @ b) / (a.norm() * b.norm())
    if obj == "brier":
        q = F.softmax(logits, -1)
        return ((q * q).sum(1) - 2 * (q * p_t).sum(1) + 1).mean()
    return t29._loss_scalar_torch(obj, logits, p_t, logits.shape[0])


@pytest.mark.parametrize("n_cat", [2, 3, 5])
@pytest.mark.parametrize("obj", ["ce", "rps", "brier", "pearson"])
def test_fd_lora_gradients(n_cat, obj):
    lora, head = _tiny(n_cat)
    x = torch.randn(10, 12, dtype=torch.float64, generator=torch.Generator().manual_seed(n_cat))
    rng = np.random.default_rng(100 + n_cat)
    p_np = rng.dirichlet(np.ones(n_cat) * 0.8, size=10)
    p_t = torch.tensor(p_np)
    grid_np = np.arange(n_cat, dtype=np.float64)
    grid_t = torch.tensor(grid_np)
    params = [lora.lora_A, lora.lora_B]
    for p in params:
        p.grad = None
    if obj == "pearson":  # Exp 29's two-pass chain rule: d(-r)/d mu from numpy, then backprop (d_mu . mu)
        with torch.no_grad():
            mu_np = (F.softmax(head(lora(x)), -1) @ grid_t).numpy()
        _, d_mu, undef = t29.pearson_loss_and_grad_np(mu_np, p_np @ grid_np)
        assert not undef
        ((F.softmax(head(lora(x)), -1) @ grid_t) * torch.tensor(d_mu)).sum().backward()
    else:
        _objective_value(obj, head(lora(x)), p_t, grid_t, p_np @ grid_np).backward()
    for p in params:
        g_ana = p.grad.detach().clone().numpy()
        g_fd = np.zeros_like(g_ana)
        eps = 1e-6
        flat = p.data.view(-1)
        for j in range(flat.numel()):
            old = float(flat[j])
            with torch.no_grad():
                flat[j] = old + eps
                fp = float(_objective_value(obj, head(lora(x)), p_t, grid_t, p_np @ grid_np))
                flat[j] = old - eps
                fm = float(_objective_value(obj, head(lora(x)), p_t, grid_t, p_np @ grid_np))
                flat[j] = old
            g_fd.reshape(-1)[j] = (fp - fm) / (2 * eps)
        rel = np.linalg.norm(g_ana - g_fd) / (np.linalg.norm(g_ana) + 1e-12)
        assert rel < 1e-6, f"{obj} K={n_cat}: relative FD error {rel}"


def test_lora_module_float32_matches_autograd():
    """The unmodified float32 Exp 29 module gives the same gradients as the float64 reference (float32 tolerance)."""
    l32, h32 = _tiny(3, torch.float32, t29.LoRALinear)
    l64, h64 = _tiny(3, torch.float64, LoRALinear64)
    with torch.no_grad():
        for a, b in ((l64.lora_A, l32.lora_A), (l64.lora_B, l32.lora_B), (l64.base.weight, l32.base.weight), (l64.base.bias, l32.base.bias),
                     (h64.weight, h32.weight), (h64.bias, h32.bias)):
            a.copy_(b.double())
    x = torch.randn(10, 12, generator=torch.Generator().manual_seed(1))
    p = torch.tensor(np.random.default_rng(3).dirichlet(np.ones(3), size=10))
    t29._loss_scalar_torch("ce", h32(l32(x)), p.float(), 10).backward()
    t29._loss_scalar_torch("ce", h64(l64(x.double())), p, 10).backward()
    rel = (l32.lora_B.grad.double() - l64.lora_B.grad).norm() / l64.lora_B.grad.norm()
    assert rel < 1e-5


# ---------------------------------------------------------------------------------- cached prefix vs full-model parity
@pytest.mark.parametrize("model_key", list(tr.MODEL_SPECS))
def test_cached_prefix_vs_full_model_parity(model_key):
    path = EXP / "results" / "sanity" / f"{model_key}_sanity.json"
    assert path.exists(), f"GPU sanity not run for {model_key}"
    rec = json.loads(path.read_text())
    assert rec["model_snapshot"] == tr.MODEL_SPECS[model_key]["snap"]
    diffs = rec["two_step_cached_vs_live_max_abs_prob_diff"]
    assert set(diffs) == {"ce", "rps", "mse", "pearson"}
    assert max(diffs.values()) < 1e-5, diffs


# ------------------------------------------------------------------------------------------- digit-token bijectivity
@pytest.mark.parametrize("model_key", list(tr.MODEL_SPECS))
def test_digit_token_bijectivity(model_key):
    from transformers import AutoTokenizer

    tok = AutoTokenizer.from_pretrained(tr.MODEL_SPECS[model_key]["snap"], local_files_only=True)
    ids = t29.verify_digit_tokens(tok, n_digits=5)  # each digit one token, decodes back, all distinct
    assert len(set(ids)) == 5
    for d, i in enumerate(ids):
        assert tok.convert_ids_to_tokens(i).strip("Ġ▁ ") == str(d)
    item = {"task_kind": "chaos3", "premise": "A dog runs.", "hypothesis": "An animal moves."}
    _, rendered = tr.render_ids(tok, item, model_key, 2048)
    assert rendered.endswith("NLI grade (0-2): ")


# ------------------------------------------------------------------------------------------------ scoring determinism
def _fake(n=60, k=3, seed=0):
    rng = np.random.default_rng(seed)
    counts = rng.multinomial(20, rng.dirichlet(np.ones(k)), size=n).astype(float)
    q = rng.dirichlet(np.ones(k) * 2, size=n)
    return counts, q


def _digest(*arrs):
    h = hashlib.sha256()
    for a in arrs:
        h.update(np.ascontiguousarray(np.asarray(a, dtype=np.float64)).tobytes())
    return h.hexdigest()


def _score_once():
    counts, q = _fake()
    h = counts / counts.sum(1, keepdims=True)
    losses = sc.item_losses(q, h)
    rng = np.random.default_rng(5)
    q_cal, p_cal = rng.dirichlet(np.ones(3), size=64), np.eye(3)[rng.integers(0, 3, 64)]
    qc, meta = sc.fit_and_apply_cv(q_cal, p_cal, q, True)
    g = np.repeat(np.arange(30), 2)
    bo = sc.Boot(g, 0)
    pt, bt = bo.stat(np.stack([losses[:, 0]] * 5))
    diag = sc.diagnostics(q, h)
    return _digest(losses, qc, bt, [pt], list(diag.values()), [meta["selected_lambda"]])


def test_deterministic_scoring_twice():
    assert _score_once() == _score_once()


def test_real_scoring_twice_if_available():
    path = EXP / "results" / "predictions" / "qwen3_0p6b__alpha2.npz"
    if not path.exists():
        pytest.skip("qwen3_0p6b alpha2 predictions not produced yet")
    a = sc.score_model_suite(("qwen3_0p6b", "alpha2"))
    b = sc.score_model_suite(("qwen3_0p6b", "alpha2"))
    keys = sorted(a["losses"])
    assert keys == sorted(b["losses"])
    assert _digest(*[a["losses"][k] for k in keys]) == _digest(*[b["losses"][k] for k in keys])


def test_scores_are_unbiased_per_vote_averages():
    """The per-item score against the histogram equals the average score over the item's individual votes (core.py)."""
    counts, q = _fake(n=25, k=5, seed=3)
    h = counts / counts.sum(1, keepdims=True)
    qf = sc.core.floor_probs(q)
    losses = sc.item_losses(q, h)
    for i in range(len(q)):
        votes = np.repeat(np.arange(5), counts[i].astype(int))
        oh = np.eye(5)[votes]
        brier = np.mean(((qf[i] - oh) ** 2).sum(1))
        ce = np.mean(-np.log(qf[i][votes]))
        nrps = np.mean(((np.cumsum(qf[i])[:-1] - np.cumsum(oh, 1)[:, :-1]) ** 2).mean(1))
        np.testing.assert_allclose(losses[i, [3, 1, 0]], [brier, ce, nrps], rtol=0, atol=1e-12)
    assert np.all(losses[:, 3] >= 0) and np.all(losses[:, 3] <= 2)


def test_histogram_mse_brier_is_not_used():
    counts, q = _fake(n=10, k=3, seed=9)
    h = counts / counts.sum(1, keepdims=True)
    mse = np.mean((q - h) ** 2, axis=1)
    assert not np.allclose(sc.item_losses(q, h)[:, 3], mse)


def test_lovo_floor_matches_exp29_manifest():
    man = json.loads((EXP / "results" / "data_manifest.json").read_text())
    bundle_path = tr.BUNDLE_PATH
    if not bundle_path.exists():
        pytest.skip("bundle not rebuilt")
    bundle = json.loads(bundle_path.read_text())
    for s in ("chaos3", "alpha2", "dices3"):
        gt = sc.suite_gt(bundle["suites"][s])
        ref = man["suites"][s]["test_set"]["lovo"]
        assert abs(sc.lovo_floor(gt["counts"], "nrps").mean() - ref["rps"]) < 1e-12
        assert abs(sc.lovo_floor(gt["counts"], "ce").mean() - ref["ce_nats"]) < 1e-12


def test_ustat_floor_is_pairwise_disagreement():
    counts = np.array([[3.0, 1.0, 2.0], [0.0, 4.0, 1.0]])
    for i, c in enumerate(counts):
        v = np.repeat(np.arange(3), c.astype(int))
        pairs = [(a, b) for a in range(len(v)) for b in range(len(v)) if a != b]
        brier = np.mean([v[a] != v[b] for a, b in pairs])
        nrps = np.mean([abs(v[a] - v[b]) / (2 * 2) for a, b in pairs])
        assert abs(sc.ustat_floor(counts[i:i + 1], "brier")[0] - brier) < 1e-12
        assert abs(sc.ustat_floor(counts[i:i + 1], "nrps")[0] - nrps) < 1e-12


def test_holm_and_p_value():
    assert sc.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    bt = np.full(4000, 1.0)
    assert sc.p_two_sided(1.0, bt) == pytest.approx(1 / 4001)
    assert sc.p_two_sided(0.0, bt) == 1.0


def test_seed_parity_with_exp29():
    for mk, moff in (("qwen3_4b", 0), ("llama31_8b", 1)):
        for s in ("chaos3", "alpha2", "dices3", "hs2"):
            job = {"suite": s}
            t29.MODEL_SPECS[mk]["seed_offset"] = moff
            assert tr.job_seeds(mk, s, 3, 1, 256) == t29._job_seeds(job, mk, 3, 1, 256)
    a = tr.job_seeds("qwen3_14b", "hs2", 2, 1, 64)
    assert a[0] == 20261121 + 2000 + 10 + 500000


def test_selection_rules():
    assert tr.SELECT_KEY == {"chaos3": "val_brier", "alpha2": "val_brier", "dices3": "val_rps", "hs2": "val_rps"}
    q = np.array([[0.7, 0.2, 0.1], [0.1, 0.3, 0.6]])
    p = np.eye(3)[[0, 2]]
    assert tr.brier_np(q, p) == pytest.approx(np.mean(((sc.core.floor_probs(q) - p) ** 2).sum(1)), abs=1e-12)
    assert tr.nrps_np(q, p) == pytest.approx(t29.rps_np(sc.core.floor_probs(q), p), abs=1e-12)
