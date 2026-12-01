# Experiment 77: random-sample audit of how LLM and agent judges are validated (2026-12-01)

**Question.** In 2025–2026 papers that validate an LLM-based judge against humans, how often is the judge scored with a strictly proper score (Brier, log loss, RPS) instead of correlation, agreement, or kappa?

**Answer.** Almost never. In a uniform random sample of 120 eligible papers from a 3,906-paper arXiv + ACL Anthology frame:

- 0/120 compute an item-level strictly proper score against human labels (Wilson 95% CI 0% to 3.1%). A post-hoc full-text scan finds 1 clear and 1 ambiguous case.
- 119/120 report correlation, agreement, F1, or kappa/alpha. With only correlation, kappa, or alpha/ICC, the count is 73/120 (60.8%, 95% CI 51.9% to 69.1%).
- H1 and H2 are supported; H3 cannot be tested.
- Every citation in the pasted literature summary exists. One venue is wrong (Auto-Arena is ACL 2025), and one claim is not in its source ("zero proper scoring rules" in Rao & Callison-Burch).

Read [results.md](results.md) for the tables, second-coding agreement and limitations, [VERIFICATION.md](VERIFICATION.md) for the citation check, and [PROTOCOL.md](PROTOCOL.md) for the pre-registration (commit `52f93fe`).

**Reproduce:** `python scripts/build_frame.py && python scripts/code_papers.py && python scripts/make_second_coding_packets.py && python scripts/analyze.py && python -m pytest -q tests/`. This needs network access, `pdftotext`, `numpy` and `requests`, and it takes about 25 minutes. Re-downloaded texts can differ if arXiv versions change.
