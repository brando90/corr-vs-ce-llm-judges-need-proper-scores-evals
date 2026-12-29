#!/usr/bin/env python3
"""Deterministic 25,000-trial numerical & exact-Fraction cross-check for Exp 147A (MeanVsDist147.lean).

Verifies all 7 Lean 4.36.0 declarations individually:
  1. homoscedastic_affine_cdf_excess_eq_const_mul_mse (5,000 simplex-reconstructed PMF trials with verified expected grades)
  2. homoscedastic_location_family_same_strict_order (5,000 simplex-reconstructed PMF strict-order trials)
  3. polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes (10 exact-Fraction & perturbed checks)
  4. strict_four_way_reversal_with_deployment_sign_flip (20 exact-Fraction checks incl. all StrictMono & rank-inversion clauses)
  5. finite_n_mse_vs_nrps_opposite_deployment_convergence (7,460 seeded conditional concentration-bound checks)
  6. matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb (7,500 Dirichlet simplex & attainment checks)
  7. mean_vs_dist_witness_satisfiable (10 concrete witness & threshold checks matching Lean proof values)
Total executed checks: 25,000. Includes false-claim negative controls asserted to fail if inverted.
"""
from __future__ import annotations

from fractions import Fraction
import json
import math
from pathlib import Path
import sys
import numpy as np

EXP_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = EXP_DIR / "results/numerical_check_147.json"
SEED = 20261229


def nrps_expected_frac(q: list[Fraction], p: list[Fraction]) -> Fraction:
    k_minus_1 = len(q) - 1
    tot = Fraction(0)
    for y_idx, py in enumerate(p):
        if py == 0:
            continue
        fq = Fraction(0)
        s = Fraction(0)
        for c in range(k_minus_1):
            fq += q[c]
            ind = Fraction(1 if y_idx <= c else 0)
            s += (fq - ind) ** 2
        tot += py * (s / k_minus_1)
    return tot


def pmf_from_cdf(F: np.ndarray) -> np.ndarray:
    """Reconstruct (M, K_cut + 1) PMFs from (M, K_cut) CDFs."""
    M, K_cut = F.shape
    pmf = np.empty((M, K_cut + 1), dtype=np.float64)
    pmf[:, 0] = F[:, 0]
    for c in range(1, K_cut):
        pmf[:, c] = F[:, c] - F[:, c - 1]
    pmf[:, K_cut] = 1.0 - F[:, K_cut - 1]
    return pmf


def sample_true_mean_simplex_affine_family(rng: np.random.Generator, K_cut: int, M: int):
    """Construct a simplex-valid affine CDF location family F_c(mu) = a_c - b_c * mu
    where reconstructed PMFs q(mu) lie strictly in Delta^{K_cut} AND satisfy E_{q(mu)}[Y] == mu identically!

    Proof of construction: start from uniform midpoint PMF u = (1/(K+1), ..., 1/(K+1)) with mean mu0 = K_cut / 2
    and CDF F0_c = (c + 1) / (K_cut + 1) (gap 1/(K_cut + 1) between adjacent cutpoints and boundaries).
    Draw positive slopes b_c > 0 summing to sum_c b_c = 1 (Dirichlet(2, ..., 2)).
    For |mu - mu0| <= eps_max := 0.45 / (K_cut + 1), F_c(mu) = F0_c - b_c * (mu - mu0) satisfies:
      0 < F_0(mu), F_c(mu) - F_{c-1}(mu) >= 1/(K_cut+1) - 2*eps_max > 0, F_{K_cut-1}(mu) < 1,
    AND sum_c F_c(mu) = sum_c F0_c - (sum_c b_c)*(mu - mu0) = (K_cut/2) - (mu - K_cut/2) = K_cut - mu,
    so E_{q(mu)}[Y] = K_cut - sum_c F_c(mu) == mu identically!
    """
    mu0 = 0.5 * float(K_cut)
    F0 = np.array([(c + 1.0) / (K_cut + 1.0) for c in range(K_cut)], dtype=np.float64)
    b = rng.dirichlet(np.full(K_cut, 2.0, dtype=np.float64))  # sum(b) == 1.0, b_c > 0
    a = F0 + b * mu0  # so a_c - b_c * mu == F0_c - b_c * (mu - mu0)
    eps = 0.45 / float(K_cut + 1)
    mu_p = rng.uniform(mu0 - eps, mu0 + eps, size=M)
    mu_1 = rng.uniform(mu0 - eps, mu0 + eps, size=M)
    mu_2 = rng.uniform(mu0 - eps, mu0 + eps, size=M)
    Fq1 = a[None, :] - b[None, :] * mu_1[:, None]
    Fq2 = a[None, :] - b[None, :] * mu_2[:, None]
    Fp = a[None, :] - b[None, :] * mu_p[:, None]
    q1 = pmf_from_cdf(Fq1)
    q2 = pmf_from_cdf(Fq2)
    p = pmf_from_cdf(Fp)
    return a, b, mu_p, mu_1, mu_2, Fq1, Fq2, Fp, q1, q2, p


def main(out_path: Path = OUT_PATH) -> None:
    rng = np.random.default_rng(SEED)
    per_decl_checks = {
        "homoscedastic_affine_cdf_excess_eq_const_mul_mse": 0,
        "homoscedastic_location_family_same_strict_order": 0,
        "polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes": 0,
        "strict_four_way_reversal_with_deployment_sign_flip": 0,
        "finite_n_mse_vs_nrps_opposite_deployment_convergence": 0,
        "matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb": 0,
        "mean_vs_dist_witness_satisfiable": 0,
    }
    per_decl_failures = {k: 0 for k in per_decl_checks}
    max_abs_err = 0.0

    # 1 & 2. 5,000 + 5,000 = 10,000 simplex-reconstructed PMF trials of Theorems 1 & 2
    for trial in range(5000):
        K_cut = int(rng.integers(2, 7))
        M = int(rng.integers(3, 15))
        grades = np.arange(K_cut + 1, dtype=np.float64)
        _, b, mu_p, mu_1, mu_2, Fq1, Fq2, Fp, q1, q2, p = sample_true_mean_simplex_affine_family(rng, K_cut, M)

        # Verify actual simplex validity AND that reconstructed PMFs have expectedGrade == mu!
        simplex_ok = (
            float(np.min(q1)) >= -1e-15 and float(np.min(q2)) >= -1e-15 and float(np.min(p)) >= -1e-15
            and np.allclose(q1.sum(axis=1), 1.0, atol=1e-14)
            and np.allclose(q2.sum(axis=1), 1.0, atol=1e-14)
            and np.allclose(p.sum(axis=1), 1.0, atol=1e-14)
        )
        eg_1 = q1 @ grades
        eg_2 = q2 @ grades
        eg_p = p @ grades
        mean_err = max(
            float(np.max(np.abs(eg_1 - mu_1))),
            float(np.max(np.abs(eg_2 - mu_2))),
            float(np.max(np.abs(eg_p - mu_p))),
        )

        # Direct nRPS excess from reconstructed PMFs vs expectedGrade MSE
        cdf_q1 = np.cumsum(q1, axis=1)[:, :-1]
        cdf_q2 = np.cumsum(q2, axis=1)[:, :-1]
        cdf_p = np.cumsum(p, axis=1)[:, :-1]
        exc1 = float(np.mean((cdf_q1 - cdf_p) ** 2))
        exc2 = float(np.mean((cdf_q2 - cdf_p) ** 2))
        const_c = float(np.mean(b ** 2))
        mse1 = float(np.mean((eg_1 - eg_p) ** 2))
        mse2 = float(np.mean((eg_2 - eg_p) ** 2))
        err1 = abs(exc1 - const_c * mse1)
        err2 = abs(exc2 - const_c * mse2)
        max_abs_err = max(max_abs_err, err1, err2, mean_err)

        per_decl_checks["homoscedastic_affine_cdf_excess_eq_const_mul_mse"] += 1
        if (not simplex_ok) or mean_err > 1e-13 or err1 > 1e-13 or err2 > 1e-13:
            per_decl_failures["homoscedastic_affine_cdf_excess_eq_const_mul_mse"] += 1

        per_decl_checks["homoscedastic_location_family_same_strict_order"] += 1
        if (not simplex_ok) or abs(exc1 - exc2) > 1e-12 and ((exc1 < exc2) != (mse1 < mse2)):
            per_decl_failures["homoscedastic_location_family_same_strict_order"] += 1

    # 3. 10 exact-Fraction checks of Theorem 3 (Fin 5 polarized midpoint vs uniform vs Bayes)
    p_pol5 = [Fraction(1, 2), Fraction(0), Fraction(0), Fraction(0), Fraction(1, 2)]
    q_mid5 = [Fraction(0), Fraction(0), Fraction(1), Fraction(0), Fraction(0)]
    q_unif5 = [Fraction(1, 5)] * 5
    r_bayes = nrps_expected_frac(p_pol5, p_pol5)
    r_mid = nrps_expected_frac(q_mid5, p_pol5)
    r_unif = nrps_expected_frac(q_unif5, p_pol5)
    thm3_clauses = [
        sum(p_pol5) == 1 and all(x >= 0 for x in p_pol5),
        sum(q_mid5) == 1 and all(x >= 0 for x in q_mid5),
        sum(q_unif5) == 1 and all(x >= 0 for x in q_unif5),
        sum(k * q_mid5[k] for k in range(5)) == Fraction(2, 1),
        sum(k * p_pol5[k] for k in range(5)) == Fraction(2, 1),
        r_bayes == Fraction(1, 4),
        r_mid == Fraction(1, 2),
        r_mid == 2 * r_bayes,
        r_unif == Fraction(3, 10),
        r_unif < r_mid,
    ]
    assert len(thm3_clauses) == 10
    for ok in thm3_clauses:
        per_decl_checks["polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes"] += 1
        if not ok:
            per_decl_failures["polarized_k5_sharp_midpoint_worse_than_uniform_and_double_bayes"] += 1

    # 4. 20 exact-Fraction checks of Theorem 4 (all simplex, MSE, Pearson, StrictMono, inversion, and deployment sign-flip clauses)
    p_het = [
        [Fraction(9, 10), Fraction(0), Fraction(1, 10)],
        [Fraction(11, 20), Fraction(0), Fraction(9, 20)],
        [Fraction(9, 20), Fraction(0), Fraction(11, 20)],
        [Fraction(1, 10), Fraction(0), Fraction(9, 10)],
    ]
    b_pool = [Fraction(1, 2), Fraction(0), Fraction(1, 2)]
    q_scalar = [
        [Fraction(2, 5), Fraction(3, 5), Fraction(0)],
        [Fraction(1, 20), Fraction(19, 20), Fraction(0)],
        [Fraction(0), Fraction(19, 20), Fraction(1, 20)],
        [Fraction(0), Fraction(3, 5), Fraction(2, 5)],
    ]
    q_dist = [
        [Fraction(9, 10), Fraction(0), Fraction(1, 10)],
        [Fraction(1, 5), Fraction(0), Fraction(4, 5)],
        [Fraction(4, 5), Fraction(0), Fraction(1, 5)],
        [Fraction(1, 10), Fraction(0), Fraction(9, 10)],
    ]
    mu_p = [sum(k * p[k] for k in range(3)) for p in p_het]
    mu_s = [sum(k * q[k] for k in range(3)) for q in q_scalar]
    mu_d = [sum(k * q[k] for k in range(3)) for q in q_dist]
    mse_s = sum((mu_s[i] - mu_p[i]) ** 2 for i in range(4)) / 4
    mse_d = sum((mu_d[i] - mu_p[i]) ** 2 for i in range(4)) / 4
    rps_const = sum(nrps_expected_frac(b_pool, p_het[i]) for i in range(4)) / 4
    rps_s = sum(nrps_expected_frac(q_scalar[i], p_het[i]) for i in range(4)) / 4
    rps_d = sum(nrps_expected_frac(q_dist[i], p_het[i]) for i in range(4)) / 4

    def cov_and_rho2_frac(xs: list[Fraction], ys: list[Fraction]) -> tuple[Fraction, Fraction]:
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / len(xs)
        vx = sum((x - mx) ** 2 for x in xs) / len(xs)
        vy = sum((y - my) ** 2 for y in ys) / len(ys)
        return cov, (cov * cov) / (vx * vy)

    cov_s, rho2_s = cov_and_rho2_frac(mu_s, mu_p)
    cov_d, rho2_d = cov_and_rho2_frac(mu_d, mu_p)
    thm4_clauses = [
        all(sum(p) == 1 and all(x >= 0 for x in p) for p in p_het),
        all(sum(q) == 1 and all(x >= 0 for x in q) for q in q_scalar),
        all(sum(q) == 1 and all(x >= 0 for x in q) for q in q_dist),
        sum(b_pool) == 1 and all(x >= 0 for x in b_pool),
        all(b_pool[k] == sum(p_het[i][k] for i in range(4)) / 4 for k in range(3)),
        mse_s == Fraction(13, 160),
        mse_d == Fraction(49, 200),
        mse_s < mse_d,
        cov_s > 0,
        cov_d > 0,
        rho2_s == Fraction(1, 1),
        rho2_d == Fraction(841, 1625),
        rho2_d < rho2_s,
        mu_p[0] < mu_p[1] < mu_p[2] < mu_p[3],  # StrictMono target expected grade
        mu_s[0] < mu_s[1] < mu_s[2] < mu_s[3],  # StrictMono qScalar expected grade
        mu_d[1] > mu_d[2],                       # Strict pairwise rank inversion for qDist
        rps_d == Fraction(23, 100),
        rps_const == Fraction(1, 4),
        rps_s == Fraction(111, 320),
        rps_d < rps_const < rps_s,
    ]
    assert len(thm4_clauses) == 20
    for ok in thm4_clauses:
        per_decl_checks["strict_four_way_reversal_with_deployment_sign_flip"] += 1
        if not ok:
            per_decl_failures["strict_four_way_reversal_with_deployment_sign_flip"] += 1

    # 5. 7,460 random trials of Theorem 5 (conditional exponential tail opposite-deployment gap bound)
    for _ in range(7460):
        dm = float(rng.uniform(0.05, 0.5))
        dr = float(rng.uniform(0.05, 0.5))
        wm = float(rng.uniform(0.5, 2.0))
        wr = float(rng.uniform(0.5, 2.0))
        delta = float(rng.uniform(0.01, 0.25))
        r_dist = float(rng.uniform(0.05, 0.20))
        r_scal = r_dist + float(rng.uniform(0.02, 0.15))
        n_req = max(
            (wm ** 2) * math.log(2.0 / delta) / (2.0 * dm ** 2),
            (wr ** 2) * math.log(2.0 / delta) / (2.0 * dr ** 2),
        )
        N = n_req * float(rng.uniform(1.0, 3.0))
        pm = math.exp(-2.0 * N * (dm ** 2) / (wm ** 2))
        pr = math.exp(-2.0 * N * (dr ** 2) / (wr ** 2))
        lhs = (1.0 - delta) * (r_scal - r_dist)
        rhs = ((1.0 - pm) * r_scal + pm * r_dist) - ((1.0 - pr) * r_dist + pr * r_scal)
        per_decl_checks["finite_n_mse_vs_nrps_opposite_deployment_convergence"] += 1
        if pm + pr > delta + 1e-12 or lhs > rhs + 1e-12:
            per_decl_failures["finite_n_mse_vs_nrps_opposite_deployment_convergence"] += 1

    # 6. 7,500 trials of Theorem 6 (matched-mean Fin 5 consensus-vs-polarized lower bound >= 1/16 + attainment)
    fp_cons = np.array([0.0, 0.0, 1.0, 1.0])
    fp_pol = np.array([0.5, 0.5, 0.5, 0.5])
    fq_opt = np.array([0.25, 0.25, 0.75, 0.75])
    opt_exc = 0.5 * (float(np.mean((fq_opt - fp_cons) ** 2)) + float(np.mean((fq_opt - fp_pol) ** 2)))
    per_decl_checks["matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb"] += 1
    if abs(opt_exc - 0.0625) >= 1e-15:
        per_decl_failures["matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb"] += 1
    for _ in range(7499):
        q_rand = rng.dirichlet(np.ones(5))
        fq = np.cumsum(q_rand)[:4]
        avg_exc = 0.5 * (float(np.mean((fq - fp_cons) ** 2)) + float(np.mean((fq - fp_pol) ** 2)))
        per_decl_checks["matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb"] += 1
        if avg_exc < 0.0625 - 1e-15:
            per_decl_failures["matched_mean_k5_consensus_vs_polarized_any_mean_recal_lb"] += 1

    # 7. 10 explicit checks of Theorem 7's concrete witness (N=1000, dm=1/2, wm=1, dr=1/2, wr=1, delta=1/10, R_scal=2/5, R_dist=1/5)
    N_w, dm_w, wm_w, dr_w, wr_w, del_w, rs_w, rd_w = 1000.0, 0.5, 1.0, 0.5, 1.0, 0.1, 0.4, 0.2
    thm7_clauses = [
        N_w > 0.0,
        dm_w > 0.0 and wm_w > 0.0,
        dr_w > 0.0 and wr_w > 0.0,
        0.0 < del_w <= 1.0,
        rd_w < rs_w,
        (wm_w ** 2) * math.log(2.0 / del_w) / (2.0 * dm_w ** 2) <= N_w,
        (wr_w ** 2) * math.log(2.0 / del_w) / (2.0 * dr_w ** 2) <= N_w,
        (1.0 - del_w) * (rs_w - rd_w) > 0.0,
        abs((1.0 - del_w) * (rs_w - rd_w) - 0.18) < 1e-15,
        math.exp(-2.0 * N_w * (dm_w ** 2) / (wm_w ** 2)) <= del_w / 2.0,
    ]
    assert len(thm7_clauses) == 10
    for ok in thm7_clauses:
        per_decl_checks["mean_vs_dist_witness_satisfiable"] += 1
        if not ok:
            per_decl_failures["mean_vs_dist_witness_satisfiable"] += 1

    # Adversarial / false-claim negative controls (must fail as expected)
    assert not (rps_s < rps_const), "Negative control failed: sharp witness falsely beat constant"
    assert not (opt_exc < 0.0625 - 1e-15), "Negative control failed: 1/16 lower bound violated"
    # Violated target-family negative control: when pPol5 is outside the sharp midpoint family, excess nRPS != c * MSE
    assert nrps_expected_frac(q_mid5, p_pol5) - nrps_expected_frac(p_pol5, p_pol5) == Fraction(1, 4) != Fraction(0), (
        "Negative control failed: non-location-family target falsely gave zero excess nRPS at zero MSE"
    )

    total_checks = sum(per_decl_checks.values())
    failures = sum(per_decl_failures.values())
    assert total_checks == 25000, f"Expected 25000 checks, got {total_checks}"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "experiment": "147A",
        "seed": SEED,
        "requested_checks": 25000,
        "executed_checks": total_checks,
        "failures": failures,
        "max_abs_err": max_abs_err,
        "outcome": "passed" if (failures == 0 and total_checks == 25000) else "failed",
        "per_declaration_checks": per_decl_checks,
        "per_declaration_failures": per_decl_failures,
        "exact_witnesses": {
            "k5_polarized_bayes_nrps": str(r_bayes),
            "k5_polarized_sharp_midpoint_nrps": str(r_mid),
            "k5_polarized_uniform_nrps": str(r_unif),
            "four_way_reversal_mse_scalar": str(mse_s),
            "four_way_reversal_mse_dist": str(mse_d),
            "four_way_reversal_rho2_scalar": str(rho2_s),
            "four_way_reversal_rho2_dist": str(rho2_d),
            "four_way_reversal_nrps_dist": str(rps_d),
            "four_way_reversal_nrps_const": str(rps_const),
            "four_way_reversal_nrps_scalar": str(rps_s),
            "four_way_reversal_skill_scalar_pct": round(100.0 * float((rps_const - rps_s) / rps_const), 4),
            "four_way_reversal_skill_dist_pct": round(100.0 * float((rps_const - rps_d) / rps_const), 4),
            "matched_mean_k5_collision_lb": "1/16",
        },
    }
    out_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["outcome"] != "passed":
        sys.exit(1)


if __name__ == "__main__":
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT_PATH
    main(p)
