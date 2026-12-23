#!/usr/bin/env python3
"""Generate camera-ready vector TikZ Figure 2 (figures/fig_phase_diagram.tex) directly from verified JSON results.

Panel (a): Pool-dependence phase diagram — pool rank alignment rho_pool (Spearman correlation between
           judge proper-score skill and judge Spearman correlation across the pool) vs n=100
           Spearman-minus-proper regret (symlog skill points), plotting all 20 Exp 106 cells plus
           the 6 preregistered model-output studies (Exps 99, 100, 112, 113A, 114, 117).
Panel (b): Exp 115B ordinal dispersion skill over exact mean-matched sharp collapse (Delta rho = 0)
           and cluster-grouped 5-fold nested CV recalibration (Raw vs 1p vs 2p) across frontier pools.
"""
from __future__ import annotations

import glob
import json
import math
from pathlib import Path
from scipy.stats import spearmanr

PAPER = Path(__file__).resolve().parents[1]
REPO = PAPER.parents[1]
OUT_TEX = PAPER / "figures/fig_phase_diagram.tex"


def symlog(v: float, linthresh: float = 2.0) -> float:
    return math.copysign(math.log1p(abs(v) / linthresh), v)


def pool_rho_from_pairs(skills: list[float], corrs: list[float]) -> float:
    r = spearmanr(skills, corrs).statistic
    return float(r) if math.isfinite(r) else 0.0


def main() -> int:
    e106 = json.loads(
        (REPO / "experiments/106_multi_frontier_non_dominant_pool_and_pool_dependence_start_20Dec2026/results/pool_dependence_diagnostic.json").read_text(encoding="utf-8")
    )
    e99 = json.loads(
        Path(sorted(glob.glob(str(REPO / "experiments/99_*/primary_analysis/primary_results.json")))[0]).read_text(encoding="utf-8")
    )
    e100 = json.loads(
        Path(sorted(glob.glob(str(REPO / "experiments/100_*/primary_analysis/primary_results.json")))[0]).read_text(encoding="utf-8")
    )
    e112 = json.loads(
        (REPO / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/results/exp112_results.json").read_text(encoding="utf-8")
    )
    e113 = json.loads(
        (REPO / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/results/exp113a_results.json").read_text(encoding="utf-8")
    )
    e114 = json.loads(
        (REPO / "experiments/114_preregistered_multi_frontier_arena_pairwise_preference_selection_start_22Dec2026/results/exp114_results.json").read_text(encoding="utf-8")
    )
    e115b = json.loads(
        (REPO / "experiments/115_lean_ordinal_shape_blindness_and_nested_recal_phase_diagram_start_22Dec2026/results/exp115b_synthesis.json").read_text(encoding="utf-8")
    )
    e117 = json.loads(
        (REPO / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/results/exp117_results.json").read_text(encoding="utf-8")
    )

    # Compute exact rho_pool for the 5 preregistered model-output studies
    mp99 = next(v["arena"]["judges"] for v in e99.values() if isinstance(v, dict) and "arena" in v and isinstance(v["arena"], dict) and "judges" in v["arena"])
    rho99 = pool_rho_from_pairs([-mp99[j]["rps"] for j in e99["judges"]], [mp99[j]["spearman"] for j in e99["judges"]])
    mp100 = next(v["xsumfaith"]["judges"] for v in e100.values() if isinstance(v, dict) and "xsumfaith" in v and isinstance(v["xsumfaith"], dict) and "judges" in v["xsumfaith"])
    rho100 = pool_rho_from_pairs([-mp100[j]["rps"] for j in e100["judges"]], [mp100[j]["spearman"] for j in e100["judges"]])

    jp112 = e112["judge_panel"]
    u112 = e112["usable_judges"]
    rho112 = pool_rho_from_pairs([jp112[j]["nrps_skill_sp"] for j in u112], [jp112[j]["spearman"] for j in u112])

    jp113 = e113["judge_panel"]
    u113 = e113["usable_judges"]
    rho113 = pool_rho_from_pairs([jp113[j]["nrps_skill_sp"] for j in u113], [jp113[j]["spearman"] for j in u113])

    rho114 = pool_rho_from_pairs([j["skill_sp"] for j in e114["judges"]], [j["spearman"] for j in e114["judges"]])
    rho117 = pool_rho_from_pairs([j["skill_sp"] for j in e117["judges"]], [j["spearman"] for j in e117["judges"]])

    prereg_pts = [
        ("99 Arena (OW)", rho99, e99["selector_summary"]["arena"]["diff"]["rps|spearman"], "ow", (0.00, -0.14), "north"),
        ("100 XSum (OW)", rho100, e100["selector_summary"]["xsumfaith"]["diff"]["rps|spearman"], "ow", (-0.10, 0.14), "east"),
        ("112 HS2 (F5)", rho112, e112["primary_frontier_all"]["100"]["vs_spearman_nrps_sp"], "fr_ok", (-0.08, 0.22), "east"),
        ("113A FRANK (F6)", rho113, e113["primary_as_is"]["100"]["vs_spearman_nrps_sp"], "fr_ok", (0.10, -0.02), "west"),
        ("114 Arena (F4, REF.)", rho114, e114["primary_as_is"]["100"]["vs_spearman_nrps_sp"], "fr_ref", (-0.10, -0.14), "east"),
        ("117 HS3 (F6, INC.)", rho117, e117["primary_as_is"]["100"]["vs_spearman_nrps_sp"], "fr_inc", (-0.10, 0.44), "east"),
    ]

    def get_ci(d: dict) -> tuple[float, float]:
        lo = d.get("lo", d.get("ci95_lo", d.get("ci_lo", d.get("ci95", [0, 0])[0])))
        hi = d.get("hi", d.get("ci95_hi", d.get("ci_hi", d.get("ci95", [0, 0])[1])))
        return float(lo), float(hi)

    for name, rho, d, _, _, _ in prereg_pts:
        lo, hi = get_ci(d)
        print(f"Panel(a) {name:20s}: rho_pool={rho:+.3f}, sp={d['mean']:+.2f} [{lo:+.2f}, {hi:+.2f}]")

    # Panel (a) coordinate transforms: x in [0, 5.2] maps rho in [-1.0, 1.0]; y in [0, 3.6] maps symlog(v) in [-0.7, 3.8]
    def px(rho: float) -> float:
        return 2.60 + 2.40 * rho  # rho=-1 -> 0.20, rho=0 -> 2.60, rho=+1 -> 5.00

    y_min_s, y_max_s = symlog(-1.5), symlog(105.0)

    def py(v: float) -> float:
        s = symlog(v)
        return 0.35 + 3.15 * (s - y_min_s) / (y_max_s - y_min_s)

    lines = [
        r"\begin{tikzpicture}[font=\scriptsize]",
        r"% ==================== Panel (a): Pool-Dependence Phase Boundary ====================",
        r"\node[anchor=west,font=\scriptsize\bfseries] at (-0.15,3.82) {(a) Pool alignment vs.\ proper-score gain ($n{=}100$)};",
        # Practical-absence band [0, +1] sp
        f"\\fill[orange!12] ({px(-1.0):.3f},{py(0.0):.3f}) rectangle ({px(1.0):.3f},{py(1.0):.3f});",
        # Axes & gridlines
        f"\\draw[gray!35,very thin,dashed] ({px(-1.0):.3f},{py(0.0):.3f}) -- ({px(1.0):.3f},{py(0.0):.3f});",
        f"\\draw[orange!70!black,very thin,dotted] ({px(-1.0):.3f},{py(1.0):.3f}) -- ({px(1.0):.3f},{py(1.0):.3f});",
        f"\\draw[gray!25,very thin] ({px(0.0):.3f},{py(-1.5):.3f}) -- ({px(0.0):.3f},{py(105.0):.3f});",
        f"\\draw[thin] ({px(-1.0):.3f},{py(-1.5):.3f}) rectangle ({px(1.0):.3f},{py(105.0):.3f});",
    ]
    # X ticks
    for tick in (-1.0, -0.5, 0.0, 0.5, 1.0):
        x = px(tick)
        lines.append(f"\\draw[thin] ({x:.3f},{py(-1.5):.3f}) -- ({x:.3f},{py(-1.5)-0.07:.3f}) node[below,inner sep=1pt] {{{tick:g}}};")
    lines.append(f"\\node[font=\\tiny] at ({px(0.0):.3f},-0.12) {{Pool rank alignment $\\rho_{{\\mathrm{{pool}}}}$ (skill vs.\\ Spearman)}};")

    # Y ticks
    for tick in (0, 1, 5, 15, 50, 100):
        y = py(tick)
        lines.append(f"\\draw[thin] ({px(-1.0):.3f},{y:.3f}) -- ({px(-1.0)-0.07:.3f},{y:.3f}) node[left,inner sep=1pt] {{{tick}}};")
    lines.append(f"\\node[rotate=90,font=\\tiny] at (-0.42,{0.5*(py(-1.5)+py(105.0)):.3f}) {{Sp.\\ $-$ $\\nRPS$ regret (sp, symlog)}};")

    # Plot 20 Exp 106 background cells
    for c in e106["cells"]:
        x = px(float(c["rho_pool_sp"]))
        y = py(float(c["obs_regret_sp"]))
        col = "gray!55" if int(c["dominant_sp"]) == 1 else "blue!35"
        lines.append(f"\\fill[{col}] ({x:.3f},{y:.3f}) circle (1.1pt);")

    # Plot 6 preregistered model-output studies with 95% CIs
    styles = {
        "ow": ("blue!75!black", "circle (2.0pt)"),
        "fr_ok": ("teal!80!black", "regular polygon,regular polygon sides=3,inner sep=1.2pt"),
        "fr_ref": ("orange!90!black", "rectangle,inner sep=1.8pt"),
        "fr_inc": ("violet!80!black", "diamond,inner sep=1.6pt"),
    }
    for label, rho, d, kind, (dx, dy), anc in prereg_pts:
        x = px(rho)
        y = py(float(d["mean"]))
        lo_v, hi_v = get_ci(d)
        ylo = py(max(-1.45, lo_v))
        yhi = py(min(104.0, hi_v))
        col, _ = styles[kind]
        lines.append(f"\\draw[{col},semithick] ({x:.3f},{ylo:.3f}) -- ({x:.3f},{yhi:.3f});")
        if kind == "ow":
            lines.append(f"\\fill[{col}] ({x:.3f},{y:.3f}) circle (2.0pt);")
        elif kind == "fr_ok":
            lines.append(f"\\fill[{col}] ({x:.3f},{y+0.08:.3f}) -- ({x-0.07:.3f},{y-0.06:.3f}) -- ({x+0.07:.3f},{y-0.06:.3f}) -- cycle;")
        elif kind == "fr_inc":
            lines.append(f"\\fill[{col}] ({x:.3f},{y+0.08:.3f}) -- ({x+0.07:.3f},{y:.3f}) -- ({x:.3f},{y-0.08:.3f}) -- ({x-0.07:.3f},{y:.3f}) -- cycle;")
        else:
            lines.append(f"\\fill[{col}] ({x-0.065:.3f},{y-0.065:.3f}) rectangle ({x+0.065:.3f},{y+0.065:.3f});")
        lines.append(f"\\node[{col},font=\\tiny\\bfseries,anchor={anc},inner sep=1pt] at ({x+dx:.3f},{y+dy:.3f}) {{{label}}};")

    # Legend inside top-right of Panel (a) (cleanly inside x=5.00 frame)
    lines.extend([
        r"\fill[blue!75!black] (3.08,3.34) circle (1.6pt) node[right,black,font=\tiny] {OW (99, 100)};",
        r"\fill[teal!80!black] (3.08,3.12) -- (3.02,3.01) -- (3.14,3.01) -- cycle; \node[right,black,font=\tiny] at (3.12,3.07) {Frontier CONF.};",
        r"\fill[violet!80!black] (3.08,2.88) -- (3.14,2.82) -- (3.08,2.76) -- (3.02,2.82) -- cycle; \node[right,black,font=\tiny] at (3.12,2.82) {Frontier INC. (117)};",
        r"\fill[orange!90!black] (3.02,2.52) rectangle (3.14,2.64); \node[right,black,font=\tiny] at (3.12,2.58) {Frontier REF. (114)};",
        r"\fill[gray!55] (3.04,2.34) circle (1.1pt); \fill[blue!35] (3.14,2.34) circle (1.1pt) node[right,black,font=\tiny] {Exp 106 (dom./non)};",
    ])

    # ==================== Panel (b): Exp 115B Dispersion & Nested CV5 Recalibration ====================
    by_a = {r["dataset"]: r for r in e115b["audit_a_dispersion"]}
    by_b = {r["dataset"]: r for r in e115b["audit_b_recal_phase"]}

    hs2_disp = float(by_a["helpsteer2_frontier6"]["mean_full_minus_adj_sp"])
    ar_disp = float(by_a["arena140k_frontier6"]["mean_full_minus_adj_sp"])
    hs3_disp = float(e117["h117_dispersion_k7"]["mean_full_minus_adj_sp"])
    cs_disp = float(next(v["mean_full_minus_adj_sp"] for k, v in by_a.items() if "codespec" in k))

    fr_b = next(v for k, v in by_b.items() if "frank" in k)["by_n"]["100"]
    hs_b = next(v for k, v in by_b.items() if "helpsteer2" in k)["by_n"]["100"]
    ar_b = next(v for k, v in by_b.items() if "arena140k" in k)["by_n"]["100"]

    x0 = 6.95  # zero line for Panel (b)
    x_scale = 3.90 / 30.0  # 30 sp -> 3.90 cm (reaches 10.85)

    lines.extend([
        r"% ==================== Panel (b): Exp 115B Dispersion & CV5 Recal ====================",
        r"\node[anchor=west,font=\scriptsize\bfseries] at (5.65,3.82) {(b) Dispersion skill \& CV5 recal.\ (Exps 115B, 117)};",
        f"\\draw[thin] ({x0:.3f},0.35) -- ({x0:.3f},3.50);",
        f"\\draw[thin] ({x0-0.15:.3f},0.35) -- ({x0+3.95:.3f},0.35);",
    ])
    for tick in (0, 10, 20, 30):
        xt = x0 + tick * x_scale
        lines.append(f"\\draw[thin] ({xt:.3f},0.35) -- ({xt:.3f},0.28) node[below,inner sep=1pt] {{{tick}}};")
    lines.append(f"\\node[font=\\tiny] at ({x0+1.95:.3f},-0.12) {{Skill-point gain (sp)}};")

    # Top block: Dispersion skill over sharp mean-matched collapse (Delta rho = 0)
    lines.append(r"\node[anchor=west,font=\tiny\itshape,teal!70!black] at (7.02,3.44) {Full $-$ mean-matched sharp ($\Delta\rho{=}0$):};")
    disp_rows = [
        ("HS2 (F6)", hs2_disp, 3.18),
        ("Arena (F4)", ar_disp, 2.86),
        ("HS3 (F6)", hs3_disp, 2.54),
        ("CodeSpec (11)", cs_disp, 2.22),
    ]
    for lbl, val, yc in disp_rows:
        w = val * x_scale
        lines.append(f"\\fill[teal!70!black] ({x0:.3f},{yc-0.095:.3f}) rectangle ({x0+w:.3f},{yc+0.095:.3f});")
        lines.append(f"\\node[anchor=east,font=\\tiny] at ({x0-0.06:.3f},{yc:.3f}) {{{lbl}}};")
        lines.append(f"\\node[anchor=west,font=\\tiny\\bfseries,teal!70!black] at ({x0+w+0.04:.3f},{yc:.3f}) {{+{val:.1f}}};")

    # Divider
    lines.append(f"\\draw[gray!40,very thin,dashed] ({x0-1.25:.3f},2.00) -- ({x0+3.90:.3f},2.00);")
    lines.append(r"\node[anchor=west,font=\tiny\itshape,blue!70!black] at (7.02,1.84) {CV5 recal.\ (Raw / 1p / 2p vs.\ Sp.):};")

    # Bottom block: 3 frontier datasets x (Raw, CV5 1p, CV5 2p) grouped mini-bars
    recal_rows = [
        ("HS2 (F6)", hs_b["raw_sp_gain"]["mean"], hs_b["cv1p_sp_gain"]["mean"], hs_b["cv2p_sp_gain"]["mean"], 1.50),
        ("FRANK (F6)", fr_b["raw_sp_gain"]["mean"], fr_b["cv1p_sp_gain"]["mean"], fr_b["cv2p_sp_gain"]["mean"], 1.04),
        ("Arena (F4)", ar_b["raw_sp_gain"]["mean"], ar_b["cv1p_sp_gain"]["mean"], ar_b["cv2p_sp_gain"]["mean"], 0.58),
    ]
    for lbl, r0, r1, r2, yc in recal_rows:
        lines.append(f"\\node[anchor=east,font=\\tiny] at ({x0-0.06:.3f},{yc:.3f}) {{{lbl}}};")
        for off, val, col in ((0.10, r0, "blue!75!black"), (0.0, r1, "cyan!70!black"), (-0.10, r2, "orange!85!black")):
            x1 = x0
            x2 = x0 + val * x_scale
            xa, xb = min(x1, x2), max(x1, x2)
            if abs(xb - xa) < 0.02:
                if val >= 0:
                    xb = max(xb, x0 + 0.02)
                else:
                    xa = min(xa, x0 - 0.02)
            lines.append(f"\\fill[{col}] ({xa:.3f},{yc+off-0.042:.3f}) rectangle ({xb:.3f},{yc+off+0.042:.3f});")
        fmt = lambda v: "0.0" if abs(v) < 0.05 else f"{v:+.1f}"
        lines.append(
            f"\\node[anchor=west,font=\\tiny] at ({x0+max(r0,r1,r2,0)*x_scale+0.06:.3f},{yc:.3f}) "
            f"{{{fmt(r0)} / {fmt(r1)} / {fmt(r2)}}};"
        )

    # Mini legend for Panel (b) bottom-right (clean open whitespace below HS2/FRANK values)
    lines.extend([
        r"\fill[blue!75!black] (9.60,0.92) rectangle (9.76,1.02); \node[right,font=\tiny] at (9.78,0.97) {Raw};",
        r"\fill[cyan!70!black] (9.60,0.72) rectangle (9.76,0.82); \node[right,font=\tiny] at (9.78,0.77) {CV5 1p};",
        r"\fill[orange!85!black] (9.60,0.52) rectangle (9.76,0.62); \node[right,font=\tiny] at (9.78,0.57) {CV5 2p};",
        r"\end{tikzpicture}",
    ])

    OUT_TEX.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_TEX} ({len(lines)} lines)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
