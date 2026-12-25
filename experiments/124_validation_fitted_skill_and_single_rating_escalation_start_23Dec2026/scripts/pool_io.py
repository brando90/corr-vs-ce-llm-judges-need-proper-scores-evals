#!/usr/bin/env python3
"""Strict, offline input loading for Experiment 124.

Every forecast must be present and valid for an item to enter the complete-case
analysis. Missing or invalid forecasts are counted and never uniform-filled.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable

import numpy as np

EPS_FLOOR = 1e-6
PRIMARY_7_ORDER = [
    "exp94_humicroedit",
    "exp94_sbic_offensive",
    "exp94_dynasent_r1",
    "exp94_dynasent_r2",
    "exp112b_helpsteer2_f6",
    "exp113a_frank_f6",
    "exp117_helpsteer3_f6",
]
F6_JUDGES = [
    "openai__gpt-6.3-astra",
    "openai__gpt-6.2-astra",
    "anthropic__claude-opus-5-5",
    "anthropic__claude-sonnet-5-5",
    "google__gemini-4-carbon-low",
    "google__gemini-4-neon-low",
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def array_sha256(array: np.ndarray) -> str:
    arr = np.ascontiguousarray(array)
    return sha256_bytes(arr.tobytes() + json.dumps([arr.shape, str(arr.dtype)]).encode("utf-8"))


def floor_renorm(probabilities: np.ndarray) -> np.ndarray:
    """Normalize positive rows, then apply the project's 1e-6 probability floor."""
    p = np.asarray(probabilities, dtype=np.float64)
    if p.ndim == 1:
        p = p[None, :]
        squeeze = True
    else:
        squeeze = False
    if not np.all(np.isfinite(p)) or np.any(p < 0.0):
        raise ValueError("Probabilities must be finite and nonnegative")
    totals = p.sum(axis=-1, keepdims=True)
    if np.any(totals <= 0.0):
        raise ValueError("Every probability row must have positive mass")
    p = p / totals
    k = p.shape[-1]
    p = (1.0 - k * EPS_FLOOR) * p + EPS_FLOOR
    p = p / p.sum(axis=-1, keepdims=True)
    return p[0] if squeeze else p


def read_jsonl(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def source_record(repo: Path, path: Path) -> dict:
    try:
        location = path.relative_to(repo).as_posix()
        scope = "repo"
    except ValueError:
        location = str(path)
        scope = "approved_local_input"
    return {
        "path": location,
        "scope": scope,
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
    }


def forecast_map(path: Path, id_field: str = "task_id", probability_field: str = "p") -> tuple[dict[str, list[float]], dict]:
    """Read forecasts without filling gaps; duplicate IDs invalidate that ID."""
    records = read_jsonl(path)
    probabilities: dict[str, list[float]] = {}
    invalid_ids: set[str] = set()
    duplicate_ids: set[str] = set()
    for record in records:
        item_id = str(record[id_field])
        if item_id in probabilities or item_id in invalid_ids:
            duplicate_ids.add(item_id)
            continue
        raw = record.get(probability_field)
        try:
            values = [float(x) for x in raw]
        except (TypeError, ValueError):
            invalid_ids.add(item_id)
            continue
        if (
            len(values) < 2
            or not np.all(np.isfinite(values))
            or any(x < 0.0 for x in values)
            or sum(values) <= 0.0
        ):
            invalid_ids.add(item_id)
            continue
        probabilities[item_id] = values
    for item_id in duplicate_ids:
        probabilities.pop(item_id, None)
        invalid_ids.add(item_id)
    report = {
        "records": len(records),
        "valid_unique_ids": len(probabilities),
        "invalid_or_duplicate_ids": len(invalid_ids),
        "duplicate_ids": len(duplicate_ids),
    }
    return probabilities, report


def _fingerprint(pool: dict) -> str:
    payload = {
        "name": pool["name"],
        "judges": pool["judges"],
        "complete_ids_sha256": pool["input_report"]["complete_ids_sha256"],
        "Q_sha256": array_sha256(pool["Q"]),
        "H_sha256": array_sha256(pool["H"]),
        "C_sha256": array_sha256(pool["C"]),
        "clusters_sha256": sha256_bytes(json.dumps(pool["clusters"].tolist()).encode("utf-8")),
        "sources": pool["input_report"]["source_files"],
    }
    return sha256_bytes(json.dumps(payload, sort_keys=True).encode("utf-8"))


def build_pool(
    *,
    name: str,
    family: str,
    pool_type: str,
    item_ids: list[str],
    clusters: list[str],
    counts: np.ndarray,
    judges: list[str],
    forecast_maps: dict[str, dict[str, list[float]]],
    forecast_reports: dict[str, dict],
    source_files: list[dict],
) -> dict:
    """Build a complete-case pool and record every exclusion."""
    counts = np.asarray(counts, dtype=np.float64)
    if counts.ndim != 2 or len(item_ids) != counts.shape[0] or len(clusters) != counts.shape[0]:
        raise ValueError(f"Invalid input shapes for {name}")
    k = counts.shape[1]
    count_ok = np.all(np.isfinite(counts), axis=1) & np.all(counts >= 0.0, axis=1) & (counts.sum(axis=1) > 0.0)
    cluster_ok = np.asarray([bool(str(c)) for c in clusters], dtype=bool)
    item_id_counts = Counter(item_ids)
    duplicate_item_ids = {item_id for item_id, count in item_id_counts.items() if count > 1}
    duplicate_ok = np.asarray([item_id not in duplicate_item_ids for item_id in item_ids], dtype=bool)
    forecast_ok = np.ones(len(item_ids), dtype=bool)
    missing_by_judge = {}
    for judge in judges:
        mapping = forecast_maps[judge]
        ok = np.asarray([
            item_id in mapping and len(mapping[item_id]) == k
            for item_id in item_ids
        ], dtype=bool)
        missing_by_judge[judge] = int(len(item_ids) - int(ok.sum()))
        forecast_ok &= ok
    complete_mask = count_ok & cluster_ok & duplicate_ok & forecast_ok
    complete_positions = np.flatnonzero(complete_mask)
    if len(complete_positions) == 0:
        raise ValueError(f"No complete items remain for {name}")
    complete_ids = [item_ids[i] for i in complete_positions]
    complete_counts = counts[complete_positions]
    h = complete_counts / complete_counts.sum(axis=-1, keepdims=True)
    q = np.stack([
        np.stack([floor_renorm(forecast_maps[judge][item_id]) for item_id in complete_ids], axis=0)
        for judge in judges
    ], axis=0)
    complete_clusters = np.asarray([clusters[i] for i in complete_positions], dtype=object)
    excluded_reason_counts = {
        "invalid_counts": int((~count_ok).sum()),
        "empty_cluster": int((~cluster_ok).sum()),
        "duplicate_item_ids": int((~duplicate_ok).sum()),
        "missing_or_invalid_forecast": int((~forecast_ok).sum()),
    }
    pool = {
        "name": name,
        "family": family,
        "pool_type": pool_type,
        "K": k,
        "judges": judges,
        "Q": q,
        "C": complete_counts,
        "H": h,
        "clusters": complete_clusters,
        "input_report": {
            "input_total_items": len(item_ids),
            "complete_items": len(complete_ids),
            "excluded_items": int(len(item_ids) - len(complete_ids)),
            "coverage": float(len(complete_ids) / len(item_ids)),
            "excluded_reason_counts_before_overlap": excluded_reason_counts,
            "duplicate_item_ids": sorted(duplicate_item_ids),
            "missing_or_invalid_by_judge": missing_by_judge,
            "forecast_file_reports": forecast_reports,
            "unique_clusters": int(len(set(complete_clusters.tolist()))),
            "complete_ids_sha256": sha256_bytes(json.dumps(complete_ids).encode("utf-8")),
            "source_files": source_files,
        },
    }
    pool["input_report"]["fingerprint"] = _fingerprint(pool)
    return pool


def _load_exp94(repo: Path) -> list[dict]:
    base = repo / "experiments/94_confirmatory_h4_four_unused_rating_sets_open_weight_judges_snap_start_13Dec2026/data_frozen"
    items_path = base / "items.jsonl.gz"
    forecast_paths = sorted((base / "forecasts").glob("*.jsonl.gz"))
    if not items_path.exists() or len(forecast_paths) != 7:
        raise FileNotFoundError("Experiment 94 strict inputs are incomplete; no download attempted")
    items_by_set = defaultdict(list)
    for record in read_jsonl(items_path):
        items_by_set[record["set"]].append(record)
    judges = [path.name.replace(".jsonl.gz", "") for path in forecast_paths]
    maps = {}
    reports = {}
    for judge, path in zip(judges, forecast_paths):
        maps[judge], reports[judge] = forecast_map(path, id_field="id", probability_field="p_raw")
    sources = [source_record(repo, items_path)] + [source_record(repo, path) for path in forecast_paths]
    family_map = {
        "humicroedit": "Humicroedit",
        "sbic_offensive": "SBIC",
        "dynasent_r1": "DynaSent",
        "dynasent_r2": "DynaSent",
    }

    def transform(setting: str, mapping: dict[str, list[float]]) -> dict[str, list[float]]:
        if not setting.startswith("dynasent"):
            return mapping
        return {
            item_id: ([p[0], p[1] + p[2], p[3]] if len(p) == 4 else p)
            for item_id, p in mapping.items()
        }

    pools = []
    for setting in sorted(items_by_set):
        items = items_by_set[setting]
        item_ids = [str(item["id"]) for item in items]
        counts = np.asarray([item["counts"] for item in items], dtype=np.float64)
        pools.append(build_pool(
            name=f"exp94_{setting}",
            family=family_map[setting],
            pool_type="open_weight",
            item_ids=item_ids,
            clusters=item_ids,
            counts=counts,
            judges=judges,
            forecast_maps={judge: transform(setting, maps[judge]) for judge in judges},
            forecast_reports=reports,
            source_files=sources,
        ))
    return pools


def _load_manifest_pool(
    repo: Path,
    *,
    name: str,
    family: str,
    manifest_relative: str,
    forecast_paths: dict[str, Path],
    extra_sources: list[Path] | None = None,
    counts_loader: Callable[[dict], np.ndarray] | None = None,
) -> dict:
    manifest_path = repo / manifest_relative
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    tasks = manifest["tasks"]
    item_ids = [str(task["task_id"]) for task in tasks]
    clusters = [str(task.get("group_id", task.get("article_hash", task["task_id"]))) for task in tasks]
    counts = counts_loader(manifest) if counts_loader else np.asarray([task["counts"] for task in tasks], dtype=np.float64)
    maps = {}
    reports = {}
    for judge, path in forecast_paths.items():
        maps[judge], reports[judge] = forecast_map(path)
    sources = [source_record(repo, manifest_path)]
    sources += [source_record(repo, path) for path in forecast_paths.values()]
    sources += [source_record(repo, path) for path in (extra_sources or [])]
    return build_pool(
        name=name,
        family=family,
        pool_type="frontier",
        item_ids=item_ids,
        clusters=clusters,
        counts=counts,
        judges=list(forecast_paths),
        forecast_maps=maps,
        forecast_reports=reports,
        source_files=sources,
    )


def _load_helpsteer2(repo: Path) -> dict:
    root = repo / "experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026"
    paths = {}
    for judge in F6_JUDGES:
        if judge == "anthropic__claude-opus-5-5":
            paths[judge] = root / "exp112b_frontier6_sensitivity/anthropic__claude-opus-5-5_complete.jsonl"
        else:
            paths[judge] = root / "forecasts" / f"{judge}.jsonl"
    missing = [str(path) for path in paths.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"HelpSteer2 strict inputs missing: {missing}")
    return _load_manifest_pool(
        repo,
        name="exp112b_helpsteer2_f6",
        family="HelpSteer2",
        manifest_relative="experiments/112_preregistered_multi_frontier_helpsteer2_model_output_selection_start_21Dec2026/manifest/exp112_sample_manifest.json",
        forecast_paths=paths,
    )


def _load_frank(repo: Path) -> dict:
    root = repo / "experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026"
    paths = {judge: root / "forecasts" / f"{judge}.jsonl" for judge in F6_JUDGES}
    raw_dir = Path(os.environ.get("FRANK_RAW_DIR", "/tmp/frank_raw_audit"))
    annotations_path = raw_dir / "human_annotations_sentence.json"
    benchmark_path = raw_dir / "benchmark_data.json"
    vote_script = root / "scripts/run_exp113.py"
    required = [*paths.values(), annotations_path, benchmark_path, vote_script]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"FRANK offline inputs missing; no download attempted: {missing}")

    sys.path.insert(0, str(root / "scripts"))
    import run_exp113 as R113

    annotations = json.loads(annotations_path.read_text(encoding="utf-8"))
    benchmark = json.loads(benchmark_path.read_text(encoding="utf-8"))
    article_by_hash = {
        str(record.get("hash")): str(record.get("article", ""))
        for record in benchmark
        if len(str(record.get("hash", ""))) == 40 and record.get("article")
    }
    by_task = {}
    for record in annotations:
        article_hash = str(record.get("hash", ""))
        if len(article_hash) != 40:
            continue
        system = str(record.get("model_name", ""))
        summary = str(record.get("summary", ""))
        task_id = "frk/" + hashlib.sha256(f"{article_hash}|{system}|{summary}".encode("utf-8")).hexdigest()[:16]
        by_task[task_id] = (article_hash, summary, record["summary_sentences_annotations"])
    manifest = json.loads((root / "manifest/exp113_sample_manifest.json").read_text(encoding="utf-8"))

    def counts_loader(manifest_data: dict) -> np.ndarray:
        rows = []
        for task in manifest_data["tasks"]:
            article_hash, summary, sentence_annotations = by_task[task["task_id"]]
            if article_hash != task["article_hash"]:
                raise ValueError(f"FRANK article hash mismatch for {task['task_id']}")
            if sha256_bytes(article_by_hash[article_hash].encode("utf-8")) != task["document_sha256"]:
                raise ValueError(f"FRANK document hash mismatch for {task['task_id']}")
            if sha256_bytes(summary.encode("utf-8")) != task["summary_sha256"]:
                raise ValueError(f"FRANK summary hash mismatch for {task['task_id']}")
            rows.append(R113.annotator_summary_votes(sentence_annotations))
        return np.asarray(rows, dtype=np.float64)

    return _load_manifest_pool(
        repo,
        name="exp113a_frank_f6",
        family="FRANK_CNNDM",
        manifest_relative="experiments/113_preregistered_multi_frontier_frank_cnndm_and_recal_downstream_start_22Dec2026/manifest/exp113_sample_manifest.json",
        forecast_paths=paths,
        extra_sources=[annotations_path, benchmark_path, vote_script],
        counts_loader=counts_loader,
    )


def _load_helpsteer3(repo: Path) -> dict:
    root = repo / "experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026"
    paths = {judge: root / "forecasts" / f"{judge}.jsonl" for judge in F6_JUDGES}
    missing = [str(path) for path in paths.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"HelpSteer3 strict inputs missing: {missing}")
    return _load_manifest_pool(
        repo,
        name="exp117_helpsteer3_f6",
        family="HelpSteer3_Preference",
        manifest_relative="experiments/117_preregistered_multi_frontier_helpsteer3_preference_and_prospective_diagnostic_start_22Dec2026/manifest/exp117_sample_manifest.json",
        forecast_paths=paths,
    )


def load_primary_pools(repo: Path) -> list[dict]:
    """Load exactly the seven deduplicated corpora, with no network access."""
    pools = [*_load_exp94(repo), _load_helpsteer2(repo), _load_frank(repo), _load_helpsteer3(repo)]
    by_name = {pool["name"]: pool for pool in pools}
    if set(by_name) != set(PRIMARY_7_ORDER) or len(pools) != 7:
        raise ValueError(f"Unexpected primary pool set: {sorted(by_name)}")
    return [by_name[name] for name in PRIMARY_7_ORDER]


def verify_registered_inputs(repo: Path, registration: dict, pools: list[dict]) -> None:
    """Fail if code or input bytes differ from the pre-analysis registration."""
    for relative, expected in registration["files"].items():
        path = repo / relative
        if not path.exists() or sha256_file(path) != expected:
            raise ValueError(f"Registered file hash mismatch: {relative}")
    registered_pools = {row["name"]: row["fingerprint"] for row in registration["pools"]}
    for pool in pools:
        if registered_pools.get(pool["name"]) != pool["input_report"]["fingerprint"]:
            raise ValueError(f"Registered input fingerprint mismatch: {pool['name']}")
