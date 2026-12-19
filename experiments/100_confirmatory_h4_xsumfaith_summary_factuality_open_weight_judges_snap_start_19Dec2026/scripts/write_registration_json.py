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
ITEMS = dict(pilot_inputs_sha256="e8eafa4014427b64f621bd5f78b4c40c0b4162f4660c38570d6e007d48201f5e",
             analysis_inputs_sha256="dfd4029dd0b3a30fa6a63b85c00cfeb2daeda95c2554ab2ddf2170e60284c2a2",
             pilot_human_counts_sha256="f2ab1d7be22aed2865b8c13dadab421c8df0dcfd8d10d815c867008c67f14239",
             analysis_human_counts_sha256="5f77f3fdbbc454332137fd709df3e6e4462ee0ffecb41523a5e019147c116d3c")
summ = json.loads((EXP / "manifest" / "manifest_summary.json").read_text())
pins = json.loads((EXP / "pilot" / "model_pins.json").read_text())
reg = dict(
    registered_on="2026-12-19",
    registered_by="ub9sc (ultimate brando9 scalable coworker, Claude Code, claude-sonnet-5-5), at Brando Miranda's instruction of 12-19-2026 13:23 PST: 'sure do them, make progress, go!'",
    status="REGISTERED BEFORE ANY MODEL OUTPUT: no forecast, no GPU run and no human-vote analysis of Exp 100 exists at this commit",
    prompt_version=PL.PROMPT_VERSION, prompt_template_sha256=PL.prompt_template_hash(),
    pins_sha256=PL.sha256_file(EXP / "pilot" / "model_pins.json"),
    protocol_sha256=PL.sha256_file(EXP / "PROTOCOL.md"),
    task_manifest_sha256=PL.sha256_file(EXP / "manifest" / "task_manifest.jsonl.gz"),
    full_manifest_sha256=summ["full_manifest_sha256"],
    release=summ["release"], release_revision=summ["revision"],
    code_sha256={f: PL.sha256_file(HERE / f) for f in CODE},
    items=ITEMS, launcher_sha256=PL.sha256_file(EXP / "pilot" / "launch100.sh"), tests_sha256=PL.sha256_file(EXP / "tests" / "test_exp100.py"),
    write_registration_json_sha256=PL.sha256_file(HERE / "write_registration_json.py"),
    exp98_protocol_sha256=PL.sha256_file(next(EXP.parent.glob("98_*/PROTOCOL.md"))),
    manifest_summary_sha256=PL.sha256_file(EXP / "manifest" / "manifest_summary.json"), token_stats_sha256=PL.sha256_file(EXP / "pilot" / "token_stats.json"),
    confirmatory_set="arena", descriptive_thirds_seed=20261400,
    primary_seed=20261399, pilot_gate_seed=L.GATE_SEED, pilot_gate_draws=L.GATE_DRAWS, pilot_gate_threshold=L.GATE_THRESHOLD,
    n_labeled=100, replicates=1000, splits_per_replicate=50, floor=L.EPS_FLOOR, margin_points=L.MARGIN_POINTS,
    sets=list(L.SETS), groups_per_set=2000, pilot_per_set=400, analysis_per_set=1600, pilot_gate="pooled pilot (1,200 groups), one gate",
    holm="one family of two (pooled set arena x {spearman, pearson}), raw-RPS regret, alpha 0.05; CE and TVD each their own descriptive family of two",
    gpu_hour_cap=6.0, token_cap=16384,
    judges=[f"{j['model_id']}@{j['revision']}" for j in pins["judges"]],
)
(EXP / "REGISTRATION.json").write_text(json.dumps(reg, indent=1) + "\n")
print(json.dumps({k: reg[k] for k in ("prompt_template_sha256", "pins_sha256", "protocol_sha256", "task_manifest_sha256")}, indent=1))
