#!/usr/bin/env python3
"""Write REGISTRATION.json for Exp 100 from the files as they are now (hashes of prompt, pins, protocol, manifests, code, inputs).
Run once at registration time: python3 scripts/write_registration_json.py   (from the experiment folder). The frozen test and the launcher compare against it."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(HERE))
import exp100_lib as L
import exp100_pilot_lib as PL
import run_exp100_pilot as RP

CODE = RP.REGISTERED_CODE
# Private-input hashes recorded on the CPU/GPU host when the items were built (items_report*.json, sha256sum of the human counts).
ITEMS = dict(pilot_inputs_sha256="d186ed6f079d8d128e911301ece28ffd821ab291a9267c390aa7d6704b5929f0",
             analysis_inputs_sha256="3892a86cc3c40220f617cb010c854f9e93eff845d3487cdf0a1ccfc807b6f86c",
             pilot_human_counts_sha256="30fabf9080fb10ec3f9c33933daf0f7dc8fc326ff5a4891e458015257737b1bd",
             analysis_human_counts_sha256="714c64b6f4c9b42c44b7efb5e259976bb2e64c34125d37a7d1678f2519133175")
summ = json.loads((EXP / "manifest" / "manifest_summary.json").read_text())
# the sizes the launcher (NEED) and the protocol state; a mismatch means the manifest or the documents drifted
assert summ["per_set_split"]["xsumfaith"] == dict(pilot=364, analysis=1494) and summ["articles_per_split"] == dict(pilot=99, analysis=396), summ["per_set_split"]
assert summ["full_manifest_sha256"] == "ebc7f4a3e9d362a4f6493062e65e914046b51fa66522adf7e9881e496089e0d7", "full manifest hash differs from the one computed on the GPU host"
pins = json.loads((EXP / "pilot" / "model_pins.json").read_text())
reg = dict(
    registered_on="2026-12-21",   # date the written package was completed; the freeze commit carries its own date
    registered_by="ub9sc (ultimate brando9 scalable coworker, Claude Code, claude-sonnet-5-5), at Brando Miranda's instruction of 12-19-2026 13:23 PST: 'sure do them, make progress, go!'",
    status="PENDING FREEZE: becomes REGISTERED only by the commit named in REGISTRATION.md's Freeze commit line (recorded in a follow-up commit); no forecast, GPU run or human-vote analysis of Exp 100 exists at this commit",
    design_commit_before_prior_experiment_result="eb4f70f (19 Dec 2026); Exp 99 primary result 15a6472 (21 Dec 2026); PROTOCOL.md and this registration were written after it",
    prior_experiment_gpu_hours_recorded="about 2.9 (Exp 99 results.md, rounded; pilot inclusion not stated); combined 6-hour cap is checked by the operator, not by code",
    prompt_version=PL.PROMPT_VERSION, prompt_template_sha256=PL.prompt_template_hash(),
    pins_sha256=PL.sha256_file(EXP / "pilot" / "model_pins.json"),
    protocol_sha256=PL.sha256_file(EXP / "PROTOCOL.md"),
    task_manifest_sha256=PL.sha256_file(EXP / "manifest" / "task_manifest.jsonl.gz"),
    full_manifest_sha256=summ["full_manifest_sha256"],
    release=summ["release"], release_revision=summ["release_revision"],
    annotations=summ["annotations"], annotations_commit=summ["annotations_commit"],
    code_sha256={f: PL.sha256_file(HERE / f) for f in CODE},
    items=ITEMS,
    exp98_protocol_sha256=PL.sha256_file(next(EXP.parent.glob("98_*/PROTOCOL.md"))),
    confirmatory_set="xsumfaith", labels="1 = not factual, 2 = factual (human counts are [no, yes] votes)",
    primary_seed=20261411, pilot_gate_seed=L.GATE_SEED, pilot_gate_draws=L.GATE_DRAWS, pilot_gate_threshold=L.GATE_THRESHOLD,
    n_labeled=100, replicates=1000, splits_per_replicate=50, floor=L.EPS_FLOOR, margin_points=L.MARGIN_POINTS,
    sets=list(L.SETS), groups="source articles (BBC ids)", summaries_total=364 + 1494, articles_total=99 + 396,
    pilot_summaries=364, analysis_summaries=1494, pilot_articles=99, analysis_articles=396,
    pilot_gate="one gate on the whole pilot (364 summaries, 99 articles; the one set)",
    holm="one family of two (the one set xsumfaith x {spearman, pearson}), raw-RPS regret, alpha 0.05; CE and TVD each their own descriptive family of two",
    gpu_hour_cap=2.0, token_cap=16384,
    judges=[f"{j['model_id']}@{j['revision']}" for j in pins["judges"]],
)
# every key the Python and launcher checks compare (single source: run_exp100_pilot.EXTRA_HASHED)
for _key, _rel in RP.EXTRA_HASHED.items():
    reg[_key] = PL.sha256_file(EXP / _rel)
(EXP / "REGISTRATION.json").write_text(json.dumps(reg, indent=1) + "\n")
print(json.dumps({k: reg[k] for k in ("prompt_template_sha256", "pins_sha256", "protocol_sha256", "task_manifest_sha256")}, indent=1))
