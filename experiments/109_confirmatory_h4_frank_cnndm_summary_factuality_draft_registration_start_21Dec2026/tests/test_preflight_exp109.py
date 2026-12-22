"""Unit tests for Exp 109 FRANK CPU preflight audit report."""
from __future__ import annotations

import json
from pathlib import Path

EXP109_DIR = Path(__file__).resolve().parents[1]
REPORT_PATH = EXP109_DIR / "results/preflight_audit_12-21-2026.json"


def test_preflight_report_exists_and_complete():
    assert REPORT_PATH.exists(), "Run scripts/preflight_frank_audit.py first"
    data = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    assert len(data["pinned_commit_sha"]) == 40
    assert data["raw_files"]["LICENSE"]["is_mit"] is True
    assert data["cnndm"]["n_summaries"] > 0
    assert data["cnndm"]["k_articles"] > 0
    assert isinstance(data["annotations"]["per_annotator_labels_released"], bool)
    assert isinstance(data["cnndm"]["sec6_floor_pass"], bool)
    assert "cnndm_overlap_with_summeval" in data["overlap_audit"]
    assert data["overall_preflight_verdict"] in {
        "READY_FOR_FREEZE_PENDING_OWNER_GO",
        "BLOCKERS_FOUND",
    }


def test_draft_registration_untouched():
    draft = EXP109_DIR / "DRAFT_REGISTRATION_109.md"
    assert draft.exists()
    text = draft.read_text(encoding="utf-8")
    assert "NOT frozen, NOT registered, nothing run" in text


def test_frank_79_factuality_edge_cases_audit_receipt():
    receipt = EXP109_DIR / "results/frank_factuality_79_edge_cases_audit.json"
    assert receipt.exists(), "Run scripts/audit_frank_factuality_edge_cases.py first"
    data = json.loads(receipt.read_text(encoding="utf-8"))
    assert data["total_cnndm_summaries"] == 1250
    assert data["exact_binary_majority_noe"] == 1171
    assert data["total_discrepancies_vs_binary_majority"] == 79
    assert data["exact_counter_most_common_1"] == 1231
    assert data["explained_by_counter_mc1_annotator0_tie_break"] == 61
    assert data["remaining_upstream_file_disagreements"] == 19
    assert len(data["upstream_disagreement_rows"]) == 19
