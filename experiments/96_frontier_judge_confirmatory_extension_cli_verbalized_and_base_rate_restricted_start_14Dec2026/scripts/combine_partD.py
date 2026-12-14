import json
E="/lfs/skampere2/0/brando9/cevc_overnight_13dec/repo/experiments/96_frontier_judge_confirmatory_extension_cli_verbalized_and_base_rate_restricted_start_14Dec2026"
out={}
for d in ["dynasent_r1","dynasent_r2"]:
    h=json.load(open(f"{E}/results_partD_{d}/hypotheses.json"))
    p=h["H4_primary"]; out[d]=dict(judges=h["exp96"]["judges"])
    for k,v in [("vs_spearman",p["vs_spearman"]),("vs_pearson",p["vs_pearson"])]+[(kk,h["secondary"][kk]) for kk in ["n25_raw_A_minus_C","n25_raw_AP_minus_C","n100_tvd_A_minus_C","n100_tvd_AP_minus_C"]]:
        out[d][k]=dict(points=v["per_set_points"][d], p2=v["p_two_sided"][d])
for k in out["dynasent_r1"]:
    if k=="judges": continue
    ps=sorted([(out[d][k]["p2"],d) for d in out]); 
    adj={}; prev=0
    for i,(pv,d) in enumerate(ps):
        prev=max(prev,min(1,(2-i)*pv)); adj[d]=prev
    for d in out: out[d][k]["p_holm2"]=adj[d]
json.dump(out,open(f"{E}/results_partD_combined.json","w"),indent=1)
for d in out:
    print(d, len(out[d]["judges"]), {k:(round(v["points"][0],2),round(v["points"][1],2),round(v["points"][2],2),round(v["p_holm2"],4)) for k,v in out[d].items() if k!="judges"})
