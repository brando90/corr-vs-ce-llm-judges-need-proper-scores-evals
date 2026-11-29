#!/usr/bin/env python3
"""Exact-fraction numerical verification and claimed-false counterexample checks
for Experiment 64 Theorems T1-T4 (seed=20261128, deterministic across runs).

Run:
    python3 experiments/64_*/scripts/check_math_numerics.py
"""
from __future__ import annotations

from fractions import Fraction
import random
import sys

SEED = 20261128


def check(cond: bool, name: str, detail: str = "") -> bool:
    status = "PASS" if cond else "FAIL"
    msg = f"[{status}] {name}"
    if detail:
        msg += f" -- {detail}"
    print(msg)
    return cond


def stats_2x2(a: int, b: int, c: int, d: int) -> dict[str, Fraction]:
    """Exact rational confusion-matrix statistics for a 2x2 binary table:
         y_hat=1  y_hat=0
    y=1     a        b
    y=0     c        d
    Row sums (true): r1=a+b, r0=c+d; Col sums (pred): c1=a+c, c0=b+d; N=a+b+c+d.
    """
    r1, r0 = Fraction(a + b), Fraction(c + d)
    c1, c0 = Fraction(a + c), Fraction(b + d)
    n = Fraction(a + b + c + d)
    assert r1 > 0 and r0 > 0 and c1 > 0 and c0 > 0
    det = Fraction(a * d - b * c)
    denom = r1 * r0 * c1 * c0
    phi_sq = (det * det) / denom

    # Population Pearson from the moments of the two binary verdicts.
    mean_x, mean_y = c1 / n, r1 / n
    cov = Fraction(a, n) - mean_x * mean_y
    var_x, var_y = mean_x * (1 - mean_x), mean_y * (1 - mean_y)
    pearson_sq = cov ** 2 / (var_x * var_y)

    # Spearman rho^2 and Kendall tau_b^2 from binary vectors:
    # For binary vectors X, Y in {0,1}^N:
    # Cov(X,Y) = det / N^2; Var(X) = c1*c0 / N^2; Var(Y) = r1*r0 / N^2 -> r^2 = det^2 / denom.
    # Ranks on binary vectors preserve linear affine map -> rho^2 == r^2 identically.
    # For Kendall tau_b on {0,1} pairs:
    # Concordant pairs C = a*d, Discordant pairs D = b*c -> S = C - D = a*d - b*c.
    # Pairs not tied in X: c1*c0; pairs not tied in Y: r1*r0 -> tau_b^2 = (C-D)^2 / denom = phi_sq.
    S_kendall = Fraction(a * d - b * c)
    tau_b_sq = (S_kendall * S_kendall) / denom

    # Mid-ranks for Spearman on {0,1}:
    # With ties, the mean rank for each value is the midpoint of its occupied ranks.
    ry0 = (r0 + 1) / 2
    ry1 = r0 + (r1 + 1) / 2
    cx0 = (c0 + 1) / 2
    cx1 = c0 + (c1 + 1) / 2
    mean_ry = (r0 * ry0 + r1 * ry1) / n
    mean_cx = (c0 * cx0 + c1 * cx1) / n
    cov_rank = (
        a * (cx1 - mean_cx) * (ry1 - mean_ry)
        + b * (cx0 - mean_cx) * (ry1 - mean_ry)
        + c * (cx1 - mean_cx) * (ry0 - mean_ry)
        + d * (cx0 - mean_cx) * (ry0 - mean_ry)
    ) / n
    var_cx = (c0 * (cx0 - mean_cx) ** 2 + c1 * (cx1 - mean_cx) ** 2) / n
    var_ry = (r0 * (ry0 - mean_ry) ** 2 + r1 * (ry1 - mean_ry) ** 2) / n
    rho_sq = (cov_rank * cov_rank) / (var_cx * var_ry)

    acc = Fraction(a + d, a + b + c + d)
    pe = (r1 * c1 + r0 * c0) / (n * n)
    kappa = (acc - pe) / (1 - pe)
    return {
        "phi_sq": phi_sq,
        "pearson_sq": pearson_sq,
        "spearman_sq": rho_sq,
        "tau_b_sq": tau_b_sq,
        "kappa": kappa,
        "acc": acc,
        "det_sign": Fraction(1 if det > 0 else (-1 if det < 0 else 0)),
        "kappa_denom": (r1 * c0 + r0 * c1),
    }


def main() -> int:
    rng = random.Random(SEED)
    all_ok = True

    # T1: Binary redundancy over 500 random 2x2 contingency tables
    t1_ok = True
    t1_bicond_ok = True
    t1_kappa_matches = 0
    for _ in range(500):
        a = rng.randint(1, 30)
        b = rng.randint(1, 30)
        c = rng.randint(1, 30)
        d = rng.randint(1, 30)
        st = stats_2x2(a, b, c, d)
        if not (st["phi_sq"] == st["pearson_sq"] == st["spearman_sq"] == st["tau_b_sq"]):
            t1_ok = False
        if (a * d - b * c) != 0:
            eq_k_phi = (st["kappa"] * st["kappa"] == st["phi_sq"])
            if eq_k_phi != (b == c):
                t1_bicond_ok = False
            if b != c and not eq_k_phi:
                t1_kappa_matches += 1
    all_ok &= check(t1_ok and t1_bicond_ok and t1_kappa_matches > 0, "T1_binary_equivalence_500_tables", f"skewed_diffs={t1_kappa_matches}")
    # Claimed-false check for T1: "Cohen's kappa always equals MCC/phi"
    st_skew = stats_2x2(40, 10, 30, 20)
    all_ok &= check(
        st_skew["kappa"] ** 2 != st_skew["phi_sq"],
        "T1_claimed_false_kappa_eq_phi_counterexample_found",
        f"kappa={st_skew['kappa']} phi^2={st_skew['phi_sq']}",
    )
    # Claimed-false check for unguarded biconditional when ad - bc = 0: (4, 2, 6, 3) has b != c yet kappa = phi = 0
    st_zero = stats_2x2(4, 2, 6, 3)
    all_ok &= check(
        st_zero["kappa"] == 0 and st_zero["phi_sq"] == 0 and 2 != 6,
        "T1_claimed_false_biconditional_without_nonzero_det",
        f"(4,2,6,3) gives kappa={st_zero['kappa']}, phi^2={st_zero['phi_sq']} despite b!=c",
    )

    # T2: Binary threshold blindness vs strict Brier propriety (all 400 distributions checked)
    t2_ok = True
    t2_checked = 0
    for _ in range(400):
        p = Fraction(rng.randint(1, 19), 20)
        if p > Fraction(1, 2):
            q1 = Fraction(rng.randint(11, 19), 20)
            if q1 == p:
                q1 = Fraction(11, 20) if p != Fraction(11, 20) else Fraction(12, 20)
            q2 = Fraction(1, 1)
        else:
            q1 = Fraction(rng.randint(1, 9), 20)
            if q1 == p:
                q1 = Fraction(1, 20) if p != Fraction(1, 20) else Fraction(2, 20)
            q2 = Fraction(0, 1)
        # Compute the score against both rating outcomes, independently of its excess-risk identity.
        brier_p, brier_q1, brier_q2 = [p * (1 - q) ** 2 + (1 - p) * q ** 2 for q in (p, q1, q2)]
        verdicts = [q > Fraction(1, 2) for q in (p, q1, q2)]
        if not (verdicts[0] == verdicts[1] == verdicts[2] and brier_p < brier_q1 and brier_p < brier_q2):
            t2_ok = False
        t2_checked += 1
    all_ok &= check(t2_ok and t2_checked == 400, "T2_binary_threshold_blindness_vs_brier_400_laws", f"checked={t2_checked}")

    # T3a: Per-item max(p, 1-p) >= p^2 + (1-p)^2 over 600 rational p in [0,1]
    t3a_ok = True
    for num in range(0, 601):
        p = Fraction(num, 600)
        a_hm = max(p, 1 - p)
        a_hh = p * p + (1 - p) * (1 - p)
        if a_hm < a_hh:
            t3a_ok = False
        if (a_hm > a_hh) != (p not in (Fraction(0), Fraction(1, 2), Fraction(1))):
            t3a_ok = False
    all_ok &= check(t3a_ok, "T3a_per_item_hm_ge_hh_601_grid")
    # Claimed-false check: "strict inequality holds at p = 1/2" -> counterexample found
    p_half = Fraction(1, 2)
    all_ok &= check(
        max(p_half, 1 - p_half) == p_half * p_half + (1 - p_half) * (1 - p_half),
        "T3a_claimed_false_strict_at_half_counterexample_found",
        "at p=1/2 both equal 1/2",
    )

    # T3b: Exact 5x Super-Human kappa with strictly negative Brier skill (-0.60)
    p1, p2 = Fraction(3, 5), Fraction(2, 5)
    p_bar = (p1 + p2) / 2
    brier_base = p_bar * (1 - p_bar)
    a_hh = ((p1 * p1 + (1 - p1) ** 2) + (p2 * p2 + (1 - p2) ** 2)) / 2
    pe_hh = p_bar * p_bar + (1 - p_bar) ** 2
    kappa_hh = (a_hh - pe_hh) / (1 - pe_hh)
    # Hard Bayes-mode judge: predicts 1 on stratum 1, 0 on stratum 2
    a_hm = (p1 + (1 - p2)) / 2
    h_bar = Fraction(1, 2)
    pe_hm = h_bar * p_bar + (1 - h_bar) * (1 - p_bar)
    kappa_hm = (a_hm - pe_hm) / (1 - pe_hm)
    # Expected Brier score: 1/2 * ( (1-p1)*1 + p1*0 ) + 1/2 * ( p2*1 + (1-p2)*0 ) = 2/5
    brier_hard = ((p1 * (1 - 1) ** 2 + (1 - p1) * (0 - 1) ** 2) + (p2 * (1 - 0) ** 2 + (1 - p2) * (0 - 0) ** 2)) / 2
    skill_hard = 1 - brier_hard / brier_base
    # Truthful probabilistic judge: predicts q1=3/5, q2=2/5
    brier_truth = (p1 * (1 - p1) + p2 * (1 - p2)) / 2
    skill_truth = 1 - brier_truth / brier_base
    t3b_ok = (
        kappa_hh == Fraction(1, 25)
        and kappa_hm == Fraction(1, 5)
        and kappa_hm == 5 * kappa_hh
        and a_hm == Fraction(3, 5)
        and a_hh == Fraction(13, 25)
        and brier_hard == Fraction(2, 5)
        and brier_base == Fraction(1, 4)
        and skill_hard == Fraction(-3, 5)
        and brier_truth == Fraction(6, 25)
        and skill_truth == Fraction(1, 25)
    )
    all_ok &= check(
        t3b_ok,
        "T3b_superhuman_kappa_negative_brier_skill_exact",
        f"kappa_HM={kappa_hm} (5x kappa_HH={kappa_hh}), skill_hard={skill_hard}, skill_truth={skill_truth}",
    )
    all_ok &= check(
        kappa_hm > kappa_hh and skill_hard < 0,
        "T3b_claimed_false_superhuman_kappa_implies_positive_skill_counterexample_found",
        f"kappa_HM={kappa_hm} > kappa_HH={kappa_hh} while skill_hard={skill_hard} < 0",
    )

    # T4: M=3 systems x 4 items each -> r_sys = rho_sys = 1 with negative item Brier skill
    # System 0 human probs: [3/5, 3/5, 0, 0] -> sys win rate = 3/10 (0.30)
    # System 1 human probs: [3/5, 3/5, 3/5, 0] -> sys win rate = 9/20 (0.45)
    # System 2 human probs: [3/5, 3/5, 3/5, 3/5] -> sys win rate = 3/5 (0.60)
    # Judge hard preds:
    # Sys 0: [1, 0, 0, 0] -> pred rate = 1/4 (0.25)
    # Sys 1: [1, 1, 0, 0] -> pred rate = 1/2 (0.50)
    # Sys 2: [1, 1, 1, 0] -> pred rate = 3/4 (0.75)
    item_probs = [Fraction(3, 5), Fraction(3, 5), 0, 0, Fraction(3, 5), Fraction(3, 5), Fraction(3, 5), 0, Fraction(3, 5), Fraction(3, 5), Fraction(3, 5), Fraction(3, 5)]
    judge_preds = [1, 0, 0, 0, 1, 1, 0, 0, 1, 1, 1, 0]
    sys_human = [sum(item_probs[i:i + 4]) / 4 for i in range(0, 12, 4)]
    sys_judge = [Fraction(sum(judge_preds[i:i + 4]), 4) for i in range(0, 12, 4)]
    mh = sum(sys_human) / 3
    mj = sum(sys_judge) / 3
    cov = sum((h - mh) * (j - mj) for h, j in zip(sys_human, sys_judge))
    vh = sum((h - mh) ** 2 for h in sys_human)
    vj = sum((j - mj) ** 2 for j in sys_judge)
    r_sys_sq = (cov * cov) / (vh * vj)
    # Pooled item Brier score vs marginal base rate:
    # 12 items: 9 items with p=3/5, 3 items with p=0 -> p_bar = 9*(3/5)/12 = 27/60 = 9/20.
    # Base-rate Brier = (9/20)*(11/20) = 99/400 = 0.2475.
    # Judge preds on the 9 items with p=3/5: 6 get y_hat=1 (loss 2/5), 3 get y_hat=0 (loss 3/5).
    # On the 3 items with p=0: all 3 get y_hat=0 (loss 0).
    # Mean Brier = (6*(2/5) + 3*(3/5) + 0) / 12 = (21/5)/12 = 7/20 = 0.35 > 99/400!
    p_bar_t4 = sum(Fraction(x) for x in item_probs) / 12
    brier_base_t4 = p_bar_t4 * (1 - p_bar_t4)
    brier_judge_t4 = sum(p * (1 - y) + (1 - p) * y for p, y in zip(item_probs, judge_preds)) / 12
    skill_t4 = 1 - brier_judge_t4 / brier_base_t4
    t4_ok = (
        cov > 0
        and r_sys_sq == Fraction(1)
        and sys_human[0] < sys_human[1] < sys_human[2]
        and sys_judge[0] < sys_judge[1] < sys_judge[2]
        and brier_base_t4 == Fraction(99, 400)
        and brier_judge_t4 == Fraction(7, 20)
        and skill_t4 == Fraction(-41, 99)
    )
    all_ok &= check(
        t4_ok,
        "T4_perfect_system_corr_negative_item_skill_exact",
        f"r_sys^2={r_sys_sq}, item_Brier={brier_judge_t4} > base={brier_base_t4}, skill={skill_t4}",
    )

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
