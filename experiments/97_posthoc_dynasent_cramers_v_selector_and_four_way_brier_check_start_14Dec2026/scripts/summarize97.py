import csv, json
out = {}
for d in ["results_3way_with_V", "results_4way_brier_with_V"]:
    rows = list(csv.DictReader(open(d + "/part3_selection.csv")))
    out[d] = {}
    for n in ("25", "100"):
        rs = [r for r in rows if r["n_grid"] == n]
        res = {"reps": {r["set"]: int(r["reps"]) for r in rs}}
        for t in ("raw", "tvd"):
            for x in ("V", "A", "AP", "K", "Acc"):
                key = f"{t}_{x}_minus_C"
                if key + "_lo" not in rs[0]:
                    continue
                p2 = [min(1.0, 2 * min(float(r[key + "_p_up"]), float(r[key + "_p_dn"]))) for r in rs]
                o = sorted(range(len(p2)), key=lambda i: p2[i]); adj = [0] * len(p2); run = 0
                for k, i in enumerate(o):
                    run = max(run, min(1, (len(p2) - k) * p2[i])); adj[i] = run
                res[key] = {r["set"]: [round(100 * float(r[key]), 2), round(100 * float(r[key + "_lo"]), 2), round(100 * float(r[key + "_hi"]), 2), round(adj[i], 4)] for i, r in enumerate(rs)}
        res["undef_V"] = {r["set"]: round(float(r["undef_V"]), 4) for r in rs}
        res["share_oracle_raw"] = {r["set"]: {k: round(float(r["share_oracle_raw_" + k]), 3) for k in ("C", "V", "A", "AP")} for r in rs}
        out[d]["n" + n] = res
json.dump(out, open("results_summary_holm2.json", "w"), indent=1)
for d in out:
    for n in out[d]:
        print("##", d, n)
        for k, v in out[d][n].items():
            print(" ", k, v)
