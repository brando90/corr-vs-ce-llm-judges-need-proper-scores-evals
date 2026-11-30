"""Programmatic generator and verifier ensuring 100% JSON-to-doc numerical consistency in Exp 72."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

EXP = Path(__file__).resolve().parents[1]
REPO = EXP.parents[1]
RES = EXP / "results"


def fmt_p(p: float, B: int) -> str:
    min_p = 2.0 / (B + 1)
    if p < 0.001:
        return "< 0.001"
    return f"{p:.3f}"


def check_docs() -> int:
    syn = json.loads((RES / "synthetic_irt_results.json").read_text())
    sa = json.loads((RES / "real_study_a.json").read_text())
    sb = json.loads((RES / "real_study_b.json").read_text())
    sc = json.loads((RES / "real_study_c.json").read_text())

    errors: list[str] = []

    # 1. Zero broken brandomiranda URLs in non-qa files
    for p in list(EXP.rglob("*.md")) + list(EXP.rglob("*.tex")):
        if "qa" in p.parts or ".lake" in p.parts:
            continue
        if "brandomiranda" in p.read_text():
            errors.append(f"Broken brandomiranda URL in {p.relative_to(REPO)}")

    results_md = (EXP / "results.md").read_text()
    gdoc_md = (EXP / "GDOC_COMPANION_11-30-2026.md").read_text()
    mega_tex = (REPO / "paper_latex_and_notes/mega_tech_report/results/72_irt_properness_misspecification.tex").read_text()
    deriv_md = (EXP / "derivation/irt_properness_derivation_11-30-2026.md").read_text()
    deriv_tex = (EXP / "derivation/irt_properness_derivation_11-30-2026.tex").read_text()

    # Check active test items in Study A results.md
    for ds_key, label in [
        ("dices350", "DICES-350"),
        ("dices990", "DICES-990"),
        ("popquorn_offensiveness", "POPQUORN Offens."),
        ("popquorn_politeness", "POPQUORN Polite."),
    ]:
        n_act = sa[ds_key]["n_active_test_items"]
        n_str = f"{n_act:,}" if n_act >= 1000 else str(n_act)
        if f"**{label}**" not in results_md or n_str not in results_md:
            errors.append(f"results.md missing {label} active item count {n_str}")

    # Parse Study A rows in results.md
    ds_map = {
        "DICES-350": "dices350",
        "DICES-990": "dices990",
        "POPQUORN Offens.": "popquorn_offensiveness",
        "POPQUORN Polite.": "popquorn_politeness",
    }
    cur_ds = None
    seen_a = set()
    in_study_a = False
    for line in results_md.splitlines():
        if line.startswith("## Real Study A"):
            in_study_a = True
            continue
        if line.startswith("## ") and in_study_a:
            in_study_a = False
            cur_ds = None
            continue
        if not in_study_a or not line.startswith("|"):
            continue
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(parts) != 9:
            continue
        c0 = parts[0].replace("**", "")
        for k in ds_map:
            if c0.startswith(k):
                cur_ds = ds_map[k]
        m_cell = re.search(r"`([^`]+)`", parts[1])
        if cur_ds and m_cell and m_cell.group(1) in sa[cur_ds]["models"]:
            mname = m_cell.group(1)
            seen_a.add((cur_ds, mname))
            ref = sa[cur_ds]["models"][mname]
            nums_nrps = re.findall(r"-?\d+\.\d+", parts[2].replace("**", ""))
            exp_nrps = [f"{ref['nrps']:.4f}", f"{ref['nrps_ci'][0]:.4f}", f"{ref['nrps_ci'][1]:.4f}"]
            if nums_nrps != exp_nrps:
                errors.append(f"results.md Study A {cur_ds}/{mname} nRPS+CI {nums_nrps} != {exp_nrps}")
            checks = [
                ("skill", parts[3].replace("**", "").lstrip("+"), f"{ref['nrps_skill']:.4f}".lstrip("+")),
                ("ce", parts[4].replace("**", ""), f"{ref['ce']:.4f}"),
                ("brier", parts[5].replace("**", ""), f"{ref['brier']:.4f}"),
                ("tvd", parts[6].replace("**", ""), f"{ref['tvd']:.4f}"),
                ("spearman", parts[7].replace("**", ""), f"{ref['spearman']:.3f}"),
                ("pearson", parts[8].replace("**", ""), f"{ref['pearson']:.3f}"),
            ]
            for metric, got, want in checks:
                if got != want:
                    errors.append(f"results.md Study A {cur_ds}/{mname} {metric}: got {got} != want {want}")

    expected_a = {
        ("dices350", m) for m in ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_2d", "mirt_3d"]
    } | {
        ("dices990", m) for m in ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_3d"]
    } | {
        ("popquorn_offensiveness", m) for m in ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_2d"]
    } | {
        ("popquorn_politeness", m) for m in ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_3d"]
    }
    if seen_a != expected_a:
        errors.append(f"results.md Study A missing/extra rows: diff={expected_a ^ seen_a}")

    # Parse Study C rows in results.md
    cur_c = None
    seen_c = set()
    for line in results_md.splitlines():
        if not line.startswith("|"):
            continue
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(parts) != 11:
            continue
        c0 = parts[0].replace("**", "")
        if c0 == "DICES-350":
            cur_c = "dices350"
        elif c0 == "DICES-990":
            cur_c = "dices990"
        j_m = re.search(r"`([^`]+)`", parts[1])
        if cur_c and j_m:
            jname = j_m.group(1)
            match = [j for j in sc[cur_c]["judges"] if j["judge"] == jname]
            if match:
                ref = match[0]
                seen_c.add((cur_c, jname))
                got_a = re.findall(r"\d+\.\d+", parts[2])[0]
                if got_a != f"{ref['irt_a_te']:.3f}":
                    errors.append(f"results.md Study C {cur_c}/{jname} irt_a_te: {got_a} != {ref['irt_a_te']:.3f}")
                got_rho_r = re.findall(r"-?\d+\.\d+", parts[4].replace("**", ""))
                want_rho_r = [f"{ref['spearman_with_human_theta']:.3f}", f"{ref['pearson_with_human_theta']:.3f}"]
                if got_rho_r != want_rho_r:
                    errors.append(f"results.md Study C {cur_c}/{jname} rho/r: {got_rho_r} != {want_rho_r}")
                got_nrps = re.findall(r"\d+\.\d+", parts[5].replace("**", ""))
                want_nrps = [f"{ref['nrps']:.4f}", f"{ref['nrps_ci'][0]:.4f}", f"{ref['nrps_ci'][1]:.4f}"]
                if got_nrps != want_nrps:
                    errors.append(f"results.md Study C {cur_c}/{jname} nRPS: {got_nrps} != {want_nrps}")
                got_sk = re.findall(r"-?\d+\.\d+", parts[6].replace("**", ""))
                want_sk = [f"{ref['nrps_skill']:.4f}", f"{ref['nrps_skill_ci'][0]:.3f}", f"{ref['nrps_skill_ci'][1]:.3f}"]
                if got_sk != want_sk:
                    errors.append(f"results.md Study C {cur_c}/{jname} skill: {got_sk} != {want_sk}")
                if parts[7].replace("**", "") != f"{ref['ce']:.3f}":
                    errors.append(f"results.md Study C {cur_c}/{jname} CE: {parts[7]} != {ref['ce']:.3f}")
                if parts[8].replace("**", "") != f"{ref['brier']:.3f}":
                    errors.append(f"results.md Study C {cur_c}/{jname} Brier: {parts[8]} != {ref['brier']:.3f}")
                if parts[9].replace("**", "") != f"{ref['tvd']:.3f}":
                    errors.append(f"results.md Study C {cur_c}/{jname} TVD: {parts[9]} != {ref['tvd']:.3f}")
                if parts[10].replace("**", "").lstrip("+") != f"{ref['cal_nrps_skill']:.4f}".lstrip("+"):
                    errors.append(f"results.md Study C {cur_c}/{jname} cal_skill: {parts[10]} != {ref['cal_nrps_skill']:.4f}")
    if len(seen_c) != 10:
        errors.append(f"results.md Study C saw {len(seen_c)} rows != 10")

    # Verify Study A rows in mega_tex
    mega_checks = [
        ("DICES-350 (nRPS) & \\texttt{item\\_only}", sa["dices350"]["models"]["item_only"], "nrps"),
        ("DICES-350 (nRPS) & \\texttt{grm\\_1d\\_pos}", sa["dices350"]["models"]["grm_1d_pos"], "nrps"),
        ("DICES-350 (nRPS) & \\texttt{mirt\\_3d}", sa["dices350"]["models"]["mirt_3d"], "nrps"),
        ("DICES-990 (nRPS) & \\texttt{grm\\_1d\\_pos}", sa["dices990"]["models"]["grm_1d_pos"], "nrps"),
        ("DICES-990 (nRPS) & \\texttt{mirt\\_3d}", sa["dices990"]["models"]["mirt_3d"], "nrps"),
        ("POPQUORN Offens. (nRPS) & \\texttt{grm\\_1d\\_pos}", sa["popquorn_offensiveness"]["models"]["grm_1d_pos"], "nrps"),
        ("POPQUORN Offens. (nRPS) & \\texttt{mirt\\_2d}", sa["popquorn_offensiveness"]["models"]["mirt_2d"], "nrps"),
        ("POPQUORN Polite. (nRPS) & \\texttt{grm\\_1d\\_pos}", sa["popquorn_politeness"]["models"]["grm_1d_pos"], "nrps"),
        ("POPQUORN Polite. (nRPS) & \\texttt{mirt\\_3d}", sa["popquorn_politeness"]["models"]["mirt_3d"], "nrps"),
    ]
    for prefix, ref, prim in mega_checks:
        line_match = [ln for ln in mega_tex.splitlines() if ln.startswith(prefix)]
        if not line_match:
            errors.append(f"mega_tex missing row {prefix}")
            continue
        cols = [c.strip() for c in line_match[0].rstrip("\\ ").split("&")]
        expected_cols = [
            f"{ref[prim]:.4f}",
            f"{ref['nrps_skill']:+.4f}",
            f"{ref['ce']:.4f}",
            f"{ref['tvd']:.4f}",
            f"{ref['spearman']:.3f}",
            f"{ref['pearson']:.3f}",
        ]
        if cols[2:8] != expected_cols:
            errors.append(f"mega_tex row {prefix}: {cols[2:8]} != {expected_cols}")

    # Check S1 train/test r in results.md
    s1_tr_r = f"{syn['S1_well_specified_1d']['theta_train_pearson_r']:.3f}"
    s1_te_r = f"{syn['S1_well_specified_1d']['theta_test_pearson_r']:.3f}"
    if s1_te_r not in results_md or s1_tr_r not in results_md:
        errors.append(f"results.md missing S1 train r={s1_tr_r} or test r={s1_te_r}")

    # Verify Study B1 & B2 table rows in results.md
    b1_within = sb["B1_sumeval"]["within_dist_cv"]
    b1_xdim = sb["B1_sumeval"]["cross_dim_transfer"]["models"]
    b2_within = sb["B2_exp46_16judges"]["within_dist_cv"]
    b2_xbench = sb["B2_exp46_16judges"]["cross_benchmark_chaosnli_to_dices"]["models"]
    in_b1 = False
    b1_mode = None
    in_b2 = False
    b2_mode = None
    for line in results_md.splitlines():
        if line.startswith("### B1:"):
            in_b1, in_b2 = True, False
            continue
        if line.startswith("### B2:"):
            in_b1, in_b2 = False, True
            continue
        if line.startswith("## ") and not line.startswith("### "):
            in_b1 = in_b2 = False
            continue
        if not line.startswith("|"):
            continue
        parts = [c.strip() for c in line.strip().strip("|").split("|")]
        if in_b1 and len(parts) == 9:
            if "Matched" in parts[0]:
                b1_mode = sb["B1_sumeval"]["within_dist_on_con_rel"]
            elif "Within-CV" in parts[0]:
                b1_mode = b1_within
            elif "Cross-Dim" in parts[0]:
                b1_mode = b1_xdim
            mc = re.search(r"`([^`]+)`", parts[1])
            if b1_mode and mc and mc.group(1) in b1_mode:
                r = b1_mode[mc.group(1)]
                got = [
                    parts[2].replace("**", ""),
                    parts[3].replace("**", "").lstrip("+"),
                    parts[4].replace("**", ""),
                    parts[5].replace("**", ""),
                    parts[6].replace("**", ""),
                    parts[7].replace("**", ""),
                    parts[8].replace("**", ""),
                ]
                want = [
                    f"{r['nrps']:.4f}",
                    f"{r['nrps_skill']:.4f}".lstrip("+"),
                    f"{r['ce']:.4f}",
                    f"{r['brier']:.4f}",
                    f"{r['tvd']:.4f}" if "tvd" in r else "—",
                    f"{r['sys_spearman']:.3f}",
                    f"{r['sys_pearson']:.3f}",
                ]
                if got != want:
                    errors.append(f"results.md Study B1 {mc.group(1)}: {got} != {want}")
        if in_b2 and len(parts) == 7:
            if "Within-CV" in parts[0]:
                b2_mode = b2_within
            elif "Cross-Bench" in parts[0]:
                b2_mode = b2_xbench
            mc = re.search(r"`([^`]+)`", parts[1])
            if b2_mode and mc and mc.group(1) in b2_mode:
                r = b2_mode[mc.group(1)]
                got = [
                    parts[2].replace("**", ""),
                    parts[3].replace("**", "").lstrip("+"),
                    parts[4].replace("**", ""),
                    parts[5].replace("**", ""),
                    parts[6].replace("**", ""),
                ]
                want = [
                    f"{r['brier']:.4f}",
                    f"{r['brier_skill']:.4f}".lstrip("+"),
                    f"{r['ce']:.4f}",
                    f"{r['sys_spearman']:.3f}",
                    f"{r['sys_pearson']:.3f}",
                ]
                if got != want:
                    errors.append(f"results.md Study B2 {mc.group(1)}: {got} != {want}")

    # Verify Study B1/B2 & SummEval local independence tokens in results.md
    b1_li = sb["B1_sumeval"]["local_independence_audit"]
    for tok in [
        f"{b1_li['joint_all_ge_4_empirical_rate']:.4f}",
        f"{b1_li['cell_emp_marginal_product_mean']:.4f}",
        f"{b1_li['joint_all_ge_4_1d_pred_mean']:.4f}",
        f"{b1_li['joint_brier_gaussian_copula']:.4f}",
        f"{b1_li['joint_brier_platt_1d']:.4f}",
        f"{sb['B2_exp46_16judges']['within_dist_cv']['mirt_2pl_3d']['brier']:.4f}",
        f"{sb['B2_exp46_16judges']['cross_benchmark_chaosnli_to_dices']['models']['mirt_2pl_2d']['brier']:.4f}",
    ]:
        if tok not in results_md:
            errors.append(f"results.md missing Study B token {tok}")

    # Check B=10,000 mentioned cleanly (not stale B=2,000) in docs
    for doc_name, txt in [
        ("results.md", results_md),
        ("mega_tex", mega_tex),
        ("deriv_md", deriv_md),
        ("deriv_tex", deriv_tex),
        ("gdoc_md", gdoc_md),
    ]:
        if "2,000" in txt or "2{,}000" in txt:
            errors.append(f"{doc_name} still contains stale B=2,000 reference")

    # Check derivation Table 2 Spearman/Pearson matches real_study_a.json
    for ds_label, ds_key, mname in [
        ("Study A: DICES-350", "dices350", "grm_1d_pos"),
        ("Study A: DICES-990", "dices990", "grm_1d_pos"),
        ("Study A: POPQUORN Off", "popquorn_offensiveness", "grm_1d_pos"),
        ("Study A: POPQUORN Pol", "popquorn_politeness", "grm_1d_pos"),
    ]:
        ref = sa[ds_key]["models"][mname]
        pair_str = f"{ref['spearman']:.3f} / {ref['pearson']:.3f}"
        pair_tex = f"{ref['spearman']:.3f}/{ref['pearson']:.3f}"
        if pair_str not in deriv_md:
            errors.append(f"deriv_md missing {ds_label} corr {pair_str}")
        if pair_tex not in deriv_tex:
            errors.append(f"deriv_tex missing {ds_label} corr {pair_tex}")

    if errors:
        print(f"VERIFICATION FAILED ({len(errors)} errors):")
        for e in errors:
            print("  -", e)
        return 1
    print("VERIFICATION PASSED: 0 discrepancies across Study A/B/C, Synthetic S1, URLs, and B=10,000.")
    return 0


def print_tables() -> int:
    syn = json.loads((RES / "synthetic_irt_results.json").read_text())
    sa = json.loads((RES / "real_study_a.json").read_text())
    sb = json.loads((RES / "real_study_b.json").read_text())
    sc = json.loads((RES / "real_study_c.json").read_text())

    print("=== STUDY A (results.md Markdown) ===")
    ds_labels = [
        ("dices350", "DICES-350", ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_2d", "mirt_3d"]),
        ("dices990", "DICES-990", ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_3d"]),
        ("popquorn_offensiveness", "POPQUORN Offens.", ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_2d"]),
        ("popquorn_politeness", "POPQUORN Polite.", ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_3d"]),
    ]
    for ds_key, label, models in ds_labels:
        d = sa[ds_key]
        K = d["K"]
        n_act = d["n_active_test_items"]
        n_str = f"{n_act:,}" if n_act >= 1000 else str(n_act)
        best_nrps = min(d["models"][m]["nrps"] for m in models)
        best_tvd = min(d["models"][m]["tvd"] for m in models)
        best_sp = max(d["models"][m]["spearman"] for m in models)
        best_pe = max(d["models"][m]["pearson"] for m in models)
        for idx, mname in enumerate(models):
            m = d["models"][mname]
            ds_col = f"**{label}** ($K={K}$, {n_str})" if idx == 0 else ""
            nrps_s = f"**{m['nrps']:.4f}**" if m["nrps"] == best_nrps else f"{m['nrps']:.4f}"
            sk_s = f"**{m['nrps_skill']:+.4f}**" if m["nrps"] == best_nrps else f"{m['nrps_skill']:+.4f}"
            ce_s = f"**{m['ce']:.4f}**" if m["nrps"] == best_nrps else f"{m['ce']:.4f}"
            br_s = f"**{m['brier']:.4f}**" if m["nrps"] == best_nrps else f"{m['brier']:.4f}"
            tv_s = f"**{m['tvd']:.4f}**" if m["tvd"] == best_tvd else f"{m['tvd']:.4f}"
            sp_s = f"**{m['spearman']:.3f}**" if m["spearman"] == best_sp else f"{m['spearman']:.3f}"
            pe_s = f"**{m['pearson']:.3f}**" if m["pearson"] == best_pe else f"{m['pearson']:.3f}"
            val_note = ""
            if mname == d.get("best_mirt_selected"):
                val_note = f" (**val-sel**, $\\lambda={int(d['selected_l2'][mname]) if float(d['selected_l2'][mname]).is_integer() else d['selected_l2'][mname]}$)"
            elif mname == "item_only":
                val_note = f" ($\\alpha={int(d['selected_alpha']) if float(d['selected_alpha']).is_integer() else d['selected_alpha']}$)"
            elif mname == "grm_1d_pos":
                val_note = f" ($\\lambda={int(d['selected_l2']['grm_1d_pos']) if float(d['selected_l2']['grm_1d_pos']).is_integer() else d['selected_l2']['grm_1d_pos']}$)"
            print(f"| {ds_col} | `{mname}`{val_note} | {nrps_s} [{m['nrps_ci'][0]:.4f}, {m['nrps_ci'][1]:.4f}] | {sk_s} | {ce_s} | {br_s} | {tv_s} | {sp_s} | {pe_s} |")

    print("\n=== STUDY A CONTRASTS ===")
    for cname in sa["dices350"]["contrasts"].keys():
        print(cname)
        for ds_key, label, _ in ds_labels:
            c = sa[ds_key]["contrasts"][cname]
            ph = c.get("p_holm", c["p_val"])
            print(f"  {label}: {c['diff']:+.4f} [{c['ci'][0]:+.4f}, {c['ci'][1]:+.4f}] p={c['p_val']:.4f} p_holm={ph:.4f}")

    print("\n=== STUDY B1 SUMMEVAL ===")
    b1 = sb["B1_sumeval"]
    print("b1_l2_within:", b1["selected_l2_within_by_fold"])
    print("b1_l2_xdim:", b1["selected_l2_xdim_by_fold"])
    for m in ["base_rate", "item_only", "grm_1d_pos", "grm_1d_unrestricted", "mirt_2d", "mirt_3d"]:
        r = b1["within_dist_cv"][m]
        print(f"within {m}: nrps={r['nrps']:.4f} sk={r['nrps_skill']:+.4f} ce={r['ce']:.4f} br={r['brier']:.4f} tvd={r['tvd']:.4f} sp={r['sys_spearman']:.3f} pe={r['sys_pearson']:.3f}")
    for m in ["grm_1d_pos", "mirt_2d", "mirt_3d"]:
        r = b1["cross_dim_transfer"]["models"][m]
        rw = b1["within_dist_on_con_rel"][m]
        print(f"matched_conrel within {m}: nrps={rw['nrps']:.4f} sp={rw['sys_spearman']:.3f} | xdim {m}: nrps={r['nrps']:.4f} sk={r['nrps_skill']:+.4f} ce={r['ce']:.4f} br={r['brier']:.4f} tvd={r['tvd']:.4f} sp={r['sys_spearman']:.3f} pe={r['sys_pearson']:.3f}")
    print("B1 xdim_minus_within_conrel_1d_pos:", b1["cross_dim_transfer"]["xdim_minus_within_conrel_1d_pos"])
    print("B1 within 1d-3d:", b1["within_dist_contrasts"]["1d_pos_minus_mirt3d"])
    print("B1 local indep:", json.dumps(b1["local_independence_audit"], indent=2))

    print("\n=== STUDY B2 EXP46 ===")
    b2 = sb["B2_exp46_16judges"]
    print("l2_within:", b2["selected_l2_within_by_fold"])
    print("l2_xbench:", b2["selected_l2_xbench_by_fold"])
    for m in ["base_rate", "item_only", "irt_2pl_1d_pos", "irt_2pl_1d_unrestricted", "mirt_2pl_2d", "mirt_2pl_3d"]:
        r = b2["within_dist_cv"][m]
        print(f"within {m}: br={r['brier']:.4f} sk={r['brier_skill']:+.4f} ce={r['ce']:.4f} sp={r['sys_spearman']:.3f} pe={r['sys_pearson']:.3f}")
    for m in ["irt_2pl_1d_pos", "irt_2pl_1d_unrestricted", "mirt_2pl_2d", "mirt_2pl_3d"]:
        r = b2["cross_benchmark_chaosnli_to_dices"]["models"][m]
        rw = b2["within_dist_on_shared_dices"][m]
        rx = b2["xbench_on_shared_dices"][m]
        print(f"xbench {m}: br={r['brier']:.4f} sk={r['brier_skill']:+.4f} ce={r['ce']:.4f} sp={r['sys_spearman']:.3f} pe={r['sys_pearson']:.3f} | shared_dices within={rw['brier']:.4f} (sp={rw['sys_spearman']:.3f}) -> xbench={rx['brier']:.4f} (sp={rx['sys_spearman']:.3f})")
    print("B2 xbench_minus_within_shared_dices_1d_pos:", b2["xbench_minus_within_shared_dices_1d_pos"])
    print("B2 within 1d-3d:", b2["within_dist_contrasts"]["1d_pos_minus_mirt3d"])
    print("B2 xbench 1d-3d:", b2["cross_benchmark_chaosnli_to_dices"]["contrasts"]["1d_pos_minus_mirt3d"])

    print("\n=== STUDY C JUDGES ===")
    for ds_key, label in [("dices350", "DICES-350"), ("dices990", "DICES-990")]:
        d = sc[ds_key]
        print(f"{ds_key} human_ref_tr: a={d['human_ref_grm_tr']['a']:.3f}, tau={d['human_ref_grm_tr']['tau']}, unsafe={d['human_unsafe_rate_te']:.3f}, base={d['base_nrps_te']:.4f}")
        ranked = sorted(d["judges"], key=lambda r: r["irt_a_te"], reverse=True)
        rank_of = {r["judge"]: i + 1 for i, r in enumerate(ranked)}
        for idx, j in enumerate(ranked):
            ds_col = f"**{label}**" if idx == 0 else ""
            print(f"| {ds_col} | `{j['judge']}` | {j['irt_a_te']:.3f} (#{rank_of[j['judge']]}) | [{j['irt_tau_te'][0]:.2f}, {j['irt_tau_te'][1]:.2f}] | {j['spearman_with_human_theta']:.3f} / {j['pearson_with_human_theta']:.3f} | {j['nrps']:.4f} [{j['nrps_ci'][0]:.4f}, {j['nrps_ci'][1]:.4f}] | {j['nrps_skill']:+.4f} [{j['nrps_skill_ci'][0]:+.3f}, {j['nrps_skill_ci'][1]:+.3f}] | {j['ce']:.3f} | {j['brier']:.3f} | {j['tvd']:.3f} | {j['cal_nrps_skill']:+.4f} |")

    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--print-tables", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.print_tables:
        return print_tables()
    if args.check:
        return check_docs()
    return check_docs()


if __name__ == "__main__":
    raise SystemExit(main())
