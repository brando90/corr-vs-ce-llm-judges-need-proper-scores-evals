"""Unit tests for Exp 115 (mean-matched simplex construction, correlation invariance, and Lean/numerical reports)."""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
import pytest

EXP115_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP115_DIR / "scripts"))
import run_exp115_synthesis as S115  # noqa: E402


def test_mean_matched_twins_preserve_mean_and_corr_exactly():
    rng = np.random.default_rng(7)
    K = 5
    vals = np.arange(K, dtype=np.float64)
    Q = rng.dirichlet(np.ones(K), size=(4, 80))
    mu = np.einsum("jnk,k->jn", Q, vals)
    y = rng.uniform(0, K - 1, size=80)

    Q_adj = S115.mean_matched_adjacent(mu, K)
    Q_me = S115.mean_matched_maxent(mu, K)

    assert np.allclose(Q_adj.sum(axis=-1), 1.0, atol=1e-12)
    assert np.allclose(Q_me.sum(axis=-1), 1.0, atol=1e-12)
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_adj, vals) - mu)) < 1e-12
    assert np.max(np.abs(np.einsum("jnk,k->jn", Q_me, vals) - mu)) < 1e-8
    for j in range(4):
        assert S115.pearson_1d(Q_adj[j] @ vals, y) == pytest.approx(S115.pearson_1d(mu[j], y), abs=1e-12)
        assert S115.spearman_1d(Q_me[j] @ vals, y) == pytest.approx(S115.spearman_1d(mu[j], y), abs=1e-12)
