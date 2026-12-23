#!/usr/bin/env python3
"""Independent fail-closed scanner for a built anonymous supplement archive."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import zipfile
import zlib
from pathlib import Path

HEX_RUN = re.compile(rb"[0-9a-fA-F]{7,}")
IDENTITY_TOKENS = (
    b"brando",
    b"miranda",
    b"koyejo",
    b"sanmi",
    b"stanford",
    b"brando90",
    b"corr-vs-ce-llm-judges",
    b"trustworthy-theorem-judges",
    b"/users/",
)
KNOWN_REGISTRATION_HASHES = (
    "21a64203b37504e5fe147632091d5545fe599fe8",
    "eafd57451008d550499620639ecc3df426dddde7",
    "c1f0f88cae8f9af0cd78fec073333c84f87c6a08",
    "730a2a9",
)


def commit_prefixes(repo: Path) -> tuple[int, dict[int, set[str]]]:
    output = subprocess.check_output(["git", "-C", str(repo), "rev-list", "--all"], text=True)
    commits = {line.strip().lower() for line in output.splitlines() if re.fullmatch(r"[0-9a-fA-F]{40}", line.strip())}
    if not commits:
        raise RuntimeError("no project commits found")
    prefixes = {length: {commit[:length] for commit in commits} for length in range(7, 41)}
    return len(commits), prefixes


def hex_findings(payload: bytes, prefixes: dict[int, set[str]]) -> list[str]:
    findings: list[str] = []
    for match in HEX_RUN.finditer(payload):
        run = match.group(0).decode("ascii").lower()
        for length in range(7, min(40, len(run)) + 1):
            if run[:length] in prefixes[length]:
                findings.append(run[:length])
                break
    return findings


def pdf_payloads(raw: bytes) -> list[bytes]:
    payloads = []
    for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.DOTALL):
        try:
            payloads.append(zlib.decompress(match.group(1)))
        except zlib.error:
            pass
    return payloads


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    commit_count, prefixes = commit_prefixes(args.repo)
    findings: list[dict] = []
    decoded_pdf_streams = 0
    registration_values: dict[str, int] = {}
    with zipfile.ZipFile(args.archive) as archive:
        bad_member = archive.testzip()
        if bad_member is not None:
            findings.append({"member": bad_member, "kind": "crc-failure"})
        names = archive.namelist()
        if len(names) != len(set(names)):
            findings.append({"member": "archive", "kind": "duplicate-name"})
        for name in names:
            raw = archive.read(name)
            payloads = [("filename", name.encode("utf-8")), ("raw", raw)]
            if name.lower().endswith(".pdf"):
                streams = pdf_payloads(raw)
                decoded_pdf_streams += len(streams)
                payloads.extend((f"pdf-stream-{index}", stream) for index, stream in enumerate(streams))
            for where, payload in payloads:
                lowered = payload.lower()
                for token in IDENTITY_TOKENS:
                    if token in lowered:
                        findings.append({"member": name, "where": where, "kind": "identity", "token": token.decode()})
                for prefix in hex_findings(payload, prefixes):
                    findings.append({"member": name, "where": where, "kind": "project-commit", "token": prefix})
                for known in KNOWN_REGISTRATION_HASHES:
                    if known.encode() in lowered:
                        findings.append({"member": name, "where": where, "kind": "known-registration-hash"})
            if name.endswith(".json"):
                try:
                    obj = json.loads(raw.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    continue
                stack = [obj]
                while stack:
                    value = stack.pop()
                    if isinstance(value, dict):
                        for key, child in value.items():
                            if "registration" in key.lower() and "commit" in key.lower() and isinstance(child, str):
                                registration_values[child] = registration_values.get(child, 0) + 1
                            stack.append(child)
                    elif isinstance(value, list):
                        stack.extend(value)

    unexpected_registration_values = {
        value: count for value, count in registration_values.items() if value != "anonymous_frozen_commit"
    }
    if unexpected_registration_values:
        findings.append({"member": "json", "kind": "unredacted-registration-field", "values": unexpected_registration_values})
    receipt = {
        "status": "PASS" if not findings else "FAIL",
        "archive": args.archive.name,
        "sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest(),
        "members": len(names),
        "project_commits_checked": commit_count,
        "commit_prefix_lengths_checked": [7, 40],
        "decoded_pdf_streams": decoded_pdf_streams,
        "registration_field_values": registration_values,
        "findings": findings,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if not findings else 1


if __name__ == "__main__":
    raise SystemExit(main())
