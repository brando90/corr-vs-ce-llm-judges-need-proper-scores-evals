"""Exp 77 analysis: hypotheses H1-H3 with Wilson CIs, descriptive shares, second-coding agreement."""
import csv, json, math, pathlib, sys, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from stats_utils import wilson, fisher_greater, cohen_kappa
R = pathlib.Path(__file__).resolve().parent.parent / "results"
rows = list(csv.DictReader(open(R / "rule_codes.csv")))
ver = {r["frame_rank"]: r for r in csv.DictReader(open(R / "proper_verification.csv"))}
CODES = "CORR AGREE F1 KAPPA ALPHA_ICC ERR PROPER CALIB DIV".split()
CA = "CORR AGREE F1 KAPPA ALPHA_ICC".split()
def pi_primary(r):  # protocol: only rule-flagged papers are verified; manual verdict overrides
    v = ver.get(r["frame_rank"])
    return int(v is not None and v["flag_source"] == "rule" and v["manual_PROPER_ITEM"] == "1")
def pi_sens(r, upper=False):
    v = ver.get(r["frame_rank"])
    if v is None: return 0
    return int(v["manual_PROPER_ITEM"] == "1" or (upper and v["manual_PROPER_ITEM"] == "ambiguous"))
def fmt(k, n):
    lo, hi = wilson(k, n); return dict(k=k, n=n, p=round(k / n, 4) if n else None, lo=round(lo, 4), hi=round(hi, 4))
out = {}
N = len(rows)
for name, f in [("primary", pi_primary), ("sensitivity", pi_sens), ("sensitivity_upper", lambda r: pi_sens(r, True))]:
    pi = [f(r) for r in rows]
    h1 = sum(1 for r, p in zip(rows, pi) if any(r[c] == "1" for c in CA) and p == 0)
    h2 = sum(pi)
    dist = [p for r, p in zip(rows, pi) if r["output_type"] == "distribution"]
    nond = [p for r, p in zip(rows, pi) if r["output_type"] != "distribution"]
    a, b, c, d = sum(dist), len(dist) - sum(dist), sum(nond), len(nond) - sum(nond)
    out[name] = dict(H1=fmt(h1, N), H2=fmt(h2, N),
        H3=dict(proper_given_distribution=fmt(a, len(dist)), proper_given_other=fmt(c, len(nond)),
                fisher_one_sided_p=round(fisher_greater(a, b, c, d), 4), underpowered=h2 < 3))
    out[name]["H1_supported"] = out[name]["H1"]["lo"] > 0.5
    out[name]["H2_verdict"] = "supported" if out[name]["H2"]["hi"] < 0.10 else ("point estimate only" if h2 / N < 0.10 else "not supported")
out["metric_shares"] = {c: fmt(sum(r[c] == "1" for r in rows), N) for c in CODES}
out["any_proper_calib_div_before_verification"] = fmt(sum(any(r[c] == "1" for c in ("PROPER", "CALIB", "DIV")) for r in rows), N)
out["output_type"] = dict(collections.Counter(r["output_type"] for r in rows))
out["level"] = dict(collections.Counter(r["level"] for r in rows))
out["system_level_only"] = fmt(sum(r["level"] == "system" for r in rows), N)
sc = [r for r in rows if r["output_type"] == "scalar"]
out["corr_among_scalar"] = fmt(sum(r["CORR"] == "1" for r in sc), len(sc))
lpi = [r["labels_per_item"] for r in rows]
out["labels_per_item"] = dict(reported=sum(x != "unreported" for x in lpi), unreported=lpi.count("unreported"),
                             values=sorted(int(x) for x in lpi if x != "unreported"))
out["corr_or_agree_family_any"] = fmt(sum(any(r[c] == "1" for c in CA) for r in rows), N)
out["posthoc_corr_kappa_alpha_without_AGREE"] = fmt(sum(any(r[c] == "1" for c in ("CORR", "KAPPA", "ALPHA_ICC")) for r in rows), N)
out["kappa_or_alpha_icc"] = fmt(sum(r["KAPPA"] == "1" or r["ALPHA_ICC"] == "1" for r in rows), N)
# screening
log = list(csv.DictReader(open(R / "screening_log.csv")))
out["screening"] = dict(screened=len(log), included=N, reasons=dict(collections.Counter(r["reason"] for r in log if r["decision"] == "EXCLUDED")))
# second coding
s2 = list(csv.DictReader(open(R / "second_coding.csv")))
by = {r["frame_rank"]: r for r in rows}
elig = [s for s in s2 if s["eligible"] == "1"]
out["second_coding"] = dict(n=len(s2), eligible_by_second_coder=fmt(len(elig), len(s2)))
agree = {}
dis = []
for c in CODES + ["output_type", "level"]:
    x = [by[s["frame_rank"]][c] for s in elig]; y = [s[c] for s in elig]
    k = cohen_kappa(x, y)
    agree[c] = dict(percent_agreement=round(sum(i == j for i, j in zip(x, y)) / len(x), 3),
                    kappa=None if math.isnan(k) else round(k, 3), rule_yes=sum(v == "1" for v in x) if c in CODES else None,
                    second_yes=sum(v == "1" for v in y) if c in CODES else None)
    dis += [dict(frame_rank=s["frame_rank"], code=c, rule=by[s["frame_rank"]][c], second=s[c]) for s in elig if by[s["frame_rank"]][c] != s[c]]
out["second_coding"]["per_code"] = agree
# H1/H2 among second-coder eligible papers using second-coder codes
h1b = sum(1 for s in elig if any(s[c] == "1" for c in CA) and s["PROPER_ITEM"] == "0")
out["second_coding"]["H1_second_coder"] = fmt(h1b, len(elig))
out["second_coding"]["H2_second_coder"] = fmt(sum(s["PROPER_ITEM"] == "1" for s in elig), len(elig))
with open(R / "second_coding_disagreements.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["frame_rank", "code", "rule", "second"]); w.writeheader(); w.writerows(dis)
json.dump(out, open(R / "summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
