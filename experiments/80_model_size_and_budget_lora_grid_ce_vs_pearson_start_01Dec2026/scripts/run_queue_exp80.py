#!/usr/bin/env python3
"""Experiment 80 GPU queue on skampere1: one chain per model (sanity -> extract -> train chaos3, alpha2, dices3, hs2).

GPU policy (user instructions, 12-01-2026): a GPU is used only if this script verifies it idle itself (0 MiB used and no
compute apps) in two checks at least 5 minutes apart, or if every compute app on it already belongs to this user's
Experiment 80 jobs. GPU 2 is never used (PROTOCOL.md Section 2: an active job that is transiently 0 MiB). Every launch
re-reads nvidia-smi immediately before starting the process and pins it with an explicit CUDA_VISIBLE_DEVICES.
All steps are resumable: finished sanity JSONs, prefix caches and per-draw records are skipped by train_exp80_lora.py.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

EXP = Path(__file__).resolve().parent.parent
PY = "/lfs/skampere1/0/brando9/uv_envs/veribench/bin/python"
LOGS = EXP / "logs"
CHAIN_ORDER = ["qwen3_14b", "llama31_8b", "qwen3_8b", "qwen3_4b", "llama32_3b", "qwen3_1p7b", "qwen3_0p6b", "qwen3_4b_gen"]
SUITES = {m: ["chaos3", "alpha2", "dices3", "hs2"] for m in CHAIN_ORDER}
SUITES["qwen3_4b_gen"] = ["dices3"]
NEVER = {2}
MAX_PER_GPU = int(os.environ.get("EXP80_MAX_PER_GPU", "3"))
STATE = LOGS / "queue_state.json"
ME = os.environ.get("USER", "brando9")


def env() -> dict:
    e = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY", "XAI_API_KEY")}
    e.update({"HF_HOME": "/lfs/skampere1/0/brando9/.cache/huggingface", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1",
              "PYTHONPATH": "", "PYTHONHASHSEED": "0", "TOKENIZERS_PARALLELISM": "false"})
    return e


def gpu_state() -> dict[int, dict]:
    q = subprocess.run(["nvidia-smi", "--query-gpu=index,uuid,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    gpus = {}
    for line in q.strip().splitlines():
        i, uuid, mem = [x.strip() for x in line.split(",")]
        gpus[int(i)] = {"uuid": uuid, "mem": int(mem), "pids": []}
    a = subprocess.run(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid", "--format=csv,noheader"], capture_output=True, text=True).stdout
    by_uuid = {g["uuid"]: i for i, g in gpus.items()}
    for line in a.strip().splitlines():
        if not line.strip():
            continue
        uuid, pid = [x.strip() for x in line.split(",")]
        if uuid in by_uuid:
            gpus[by_uuid[uuid]]["pids"].append(int(pid))
    return gpus


def owner(pid: int) -> str:
    r = subprocess.run(["ps", "-o", "user=,args=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return r


def ours(pid: int) -> bool:
    r = owner(pid)
    return r.startswith(ME) and "exp80" in r.split(" ", 1)[-1]


def eligible(gpus: dict, idle_seen: dict[int, float], running_on: dict[int, int]) -> list[int]:
    now = time.time()
    out = []
    for i, g in gpus.items():
        if i in NEVER:
            continue
        foreign = [p for p in g["pids"] if not ours(p)]
        if foreign:
            idle_seen.pop(i, None)
            continue
        if g["pids"] or running_on.get(i, 0):
            out.append(i)
            continue
        if g["mem"] == 0:
            first = idle_seen.setdefault(i, now)
            if now - first >= 300:
                out.append(i)
        else:
            idle_seen.pop(i, None)
    return out


def chain_cmds(m: str) -> list[list[str]]:
    script = str(EXP / "scripts" / "train_exp80_lora.py")
    cmds = []
    if not (EXP / "results" / "sanity" / f"{m}_sanity.json").exists():
        cmds.append([PY, script, "--phase", "sanity", "--model-key", m])
    cmds.append([PY, script, "--phase", "extract", "--model-key", m, "--suites", ",".join(SUITES[m])])
    for s in SUITES[m]:
        cmds.append([PY, script, "--phase", "train", "--model-key", m, "--suites", s, "--gpu-cache-gb", "10"])
    return cmds


def main() -> None:
    LOGS.mkdir(exist_ok=True)
    pending = [m for m in (sys.argv[1].split(",") if len(sys.argv) > 1 else CHAIN_ORDER)]
    active: dict[str, dict] = {}
    idle_seen: dict[int, float] = {}
    done, failed = [], []
    while pending or active:
        for m, st in list(active.items()):
            rc = st["proc"].poll()
            if rc is None:
                continue
            st["log"].close()
            if rc != 0:
                failed.append({"model": m, "step": st["cmds"][st["k"]], "rc": rc, "time": time.ctime()})
                print(f"[queue] {m} FAILED rc={rc} at step {st['k']}", flush=True)
                del active[m]
                continue
            st["k"] += 1
            if st["k"] >= len(st["cmds"]):
                done.append(m)
                del active[m]
                print(f"[queue] {m} chain done {time.ctime()}", flush=True)
                continue
            st["proc"], st["log"] = launch(m, st["cmds"][st["k"]], st["gpu"])
        gpus = gpu_state()
        running_on: dict[int, int] = {}
        for st in active.values():
            running_on[st["gpu"]] = running_on.get(st["gpu"], 0) + 1
        elig = eligible(gpus, idle_seen, running_on)
        while pending:
            cand = [i for i in elig if running_on.get(i, 0) < MAX_PER_GPU]
            if not cand:
                break
            g = sorted(cand, key=lambda i: (running_on.get(i, 0), i))[0]
            fresh = gpu_state()[g]  # re-check right before launch
            if any(not ours(p) for p in fresh["pids"]) or (not fresh["pids"] and running_on.get(g, 0) == 0 and fresh["mem"] != 0):
                print(f"[queue] GPU {g} no longer eligible at launch time; skip", flush=True)
                break
            m = pending.pop(0)
            cmds = chain_cmds(m)
            proc, log = launch(m, cmds[0], g)
            active[m] = {"cmds": cmds, "k": 0, "gpu": g, "proc": proc, "log": log}
            running_on[g] = running_on.get(g, 0) + 1
        STATE.write_text(json.dumps({"time": time.ctime(), "pending": pending, "done": done, "failed": failed,
                                     "active": {m: {"gpu": st["gpu"], "step": st["k"], "cmd": " ".join(st["cmds"][st["k"]][2:])} for m, st in active.items()},
                                     "idle_seen": {str(k): time.ctime(v) for k, v in idle_seen.items()}}, indent=1) + "\n")
        time.sleep(30)
    print(f"[queue] finished; done={done} failed={failed}", flush=True)


def launch(m: str, cmd: list[str], gpu: int):
    e = env()
    e["CUDA_VISIBLE_DEVICES"] = str(gpu)
    tag = cmd[cmd.index("--phase") + 1] + ("_" + cmd[cmd.index("--suites") + 1].replace(",", "-") if cmd[cmd.index("--phase") + 1] == "train" else "")
    log = open(LOGS / f"{m}__{tag}.log", "a")
    log.write(f"\n=== {time.ctime()} GPU {gpu}: {' '.join(cmd)}\n")
    log.flush()
    print(f"[queue] {time.ctime()} launch {m} {tag} on GPU {gpu}", flush=True)
    return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=e, cwd=str(EXP)), log


if __name__ == "__main__":
    main()
