"""Experiment 71, part 1 (iii): affine non-identifiability of a fitted 2PL, shown concretely.

Fits the 2PL on S2 replicate 0 at (I, J) = (100, 400), rewrites it as a_j (theta_i - b_j), applies
theta -> c theta + d, a -> a / c, b -> c b + d and reports prediction / likelihood changes and how
theta-scale statements move. Usage: python affine_demo.py [--out ../results/affine.json]
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402

import numpy as np  # noqa: E402
from scipy.special import expit  # noqa: E402

sys.path.insert(0, os.path.dirname(__file__))
from irt_core import fit, split_cells  # noqa: E402
from simulate import BASE, gen  # noqa: E402


def loglik(theta, a, b, Y, W):
    z = a[None, :] * (theta[:, None] - b[None, :])
    return float((W * (Y * z - np.logaddexp(0, z))).sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "results", "affine.json"))
    o = ap.parse_args()
    I, J = 100, 400
    rng = np.random.default_rng(np.random.SeedSequence([BASE, 71, 2, I, J, 0]))
    P = gen("S2", I, J, rng)
    Y = (rng.random((I, J)) < P).astype(float)
    tr, _, _ = split_cells(I, J, (0.7, 0.1), seed=int(rng.integers(2**31)))
    m = fit(Y, tr, "2pl", seed=0)
    theta, a = m["theta"][:, 0], m["a"][:, 0]
    b = m["d"] / a  # a theta - d = a (theta - d / a)
    q0 = expit(a[None, :] * (theta[:, None] - b[None, :]))
    ll0 = loglik(theta, a, b, Y, tr)
    i_top, i_mid = int(np.argmax(theta)), int(np.argsort(theta)[I // 2])
    out = {"I": I, "J": J, "fit_q_vs_form_max_abs": float(np.abs(q0 - m["q"]).max()), "transforms": []}
    for c, d in [(2.0, 1.0), (0.5, -3.0), (-1.0, 0.0)]:
        th2, a2, b2 = c * theta + d, a / c, c * b + d
        q2 = expit(a2[None, :] * (th2[:, None] - b2[None, :]))
        ll2 = loglik(th2, a2, b2, Y, tr)
        out["transforms"].append({
            "c": c, "d": d,
            "max_abs_dprob": float(np.abs(q2 - q0).max()),
            "abs_dloglik": abs(ll2 - ll0),
            "frac_positive_theta_before": float((theta > 0).mean()),
            "frac_positive_theta_after": float((th2 > 0).mean()),
            "ratio_top_over_mid_before": float(theta[i_top] / theta[i_mid]),
            "ratio_top_over_mid_after": float(th2[i_top] / th2[i_mid]),
            "gap_top_minus_mid_before": float(theta[i_top] - theta[i_mid]),
            "gap_top_minus_mid_after": float(th2[i_top] - th2[i_mid]),
            "prior_penalty_before": float(0.5 * (theta @ theta + a @ a)),
            "prior_penalty_after": float(0.5 * (th2 @ th2 + a2 @ a2)),
        })
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    with open(o.out, "w") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
