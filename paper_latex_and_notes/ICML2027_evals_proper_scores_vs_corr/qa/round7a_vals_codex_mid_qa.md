**TLDR-end:** [corr-vs-ce: ICML 2027 Mid QA, Reviewer 1] The headline results and numerical checks pass. Experiment 109 remains unsafe to launch, and two sampling descriptions need correction.

### Critical

- **Exp 109 provenance remains bypassable.** `run_exp109.py:445–478,532–545` accepts a passing pilot status without requiring the registration commit or forecast hashes. I reproduced this and separately demonstrated acceptance of one unrelated forecast hash for seven pinned judges. `exp109_lib.py:209–236` also accepts an incomplete freeze manifest. Require all registered files and all seven expected judge hashes.
- **Exp 109 freeze remains pending.** `REGISTRATION.json` and `pilot/token_stats.json` are absent. The launcher also checks out the same commit that its embedded registration must identify (`launch109.sh:42,96`). Use a separate registration-pointer commit as in 113A.

### Major

- **Exp 113A’s secondary `n=200` is mislabeled.** `run_exp113.py:414` silently caps the budget. Replaying the registered bootstrap showed 967/1,000 replicates below 200, averaging 187.36 distinct validation summaries. The primary `n=100` is unaffected.
- **Exp 113B samples repeated validation items.** `run_exp113_hs2_recal_downstream.py:181–196` samples from bootstrap-expanded indices. Both pools’ first registered split contained 83 distinct responses among 100 draws. Disclose this distinction from 113A.
- **Supplement reproducibility is incomplete.** The archived 113A runner requires an absent registration and external `/tmp/frank_raw_audit` inputs. The 113B runner expects the original Exp 112 directory name, which the archive renames.

### Minor

- Appendix Table 16 claims complete secondary coverage but omits 113A selective-abstention results and 113B Frontier-6 results. Its significance bolding is inconsistent.
- The 113A top-choice implementation excludes only complete human ties. It retains 54/198 articles with two tied winners. Clarify the estimand.

### Verified passes

| Check | Result |
|---|---|
| 113A freeze | `fe72b3e` → `7dbf5bf`, all 5 hashes match, push precedes forecast creation |
| 113A usability | 6/6 usable, five at 594/594 and Opus at 576/594 |
| 113A numerical agreement | Primary +4.42/+2.77, recalibrated +3.78/+1.18, validation-filtered +4.37/+2.75 skill points. Downstream numbers match |
| 113B | Explicitly post hoc. Reported Frontier-5 numbers match |
| 101e | Exact in-memory reproduction. 19-set +12.43/+8.57 and 22-set +12.20/+8.17 match |
| 109 accounting and tests | Unclosed START charges elapsed time plus 60 seconds. 7/7 pytest passed using an in-memory temporary fixture |
| ICML PDF | 16 pages, body ends on page 8, zero overfull warnings, 236/236 checks |
| Supplement | 78 unique files, archive integrity passed, zero forbidden-token matches, embedded PDF identical |

Read-only audit completed. No files modified or GPU jobs launched.

**VERDICT: NO-GO**