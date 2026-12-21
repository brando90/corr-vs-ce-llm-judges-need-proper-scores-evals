# Exp 100 (XSumFaith summary factuality): DRAFT, NOT REGISTERED (status 21 Dec 2026)

**Not frozen, nothing has run on a model, no vote analysis exists.** Files here may still change until a registration commit is made.

Done: code adapted to one set `xsumfaith` (K = 2, 1 = not factual, 2 = factual), binary prompt, manifest from google-research-datasets/xsum_hallucination_annotations @4abdbb2c (factuality csv) + EdinburghNLP/xsum @7d4d486c (1,858 summaries, 495 articles; pilot 364 / analysis 1,494 summaries, 99 / 396 articles), launcher counts and private-input hashes, unit tests, power planning (`stage1_sample_size_plan/`: power unknown, roughly 0 to 1, driven by calibration heterogeneity), PROTOCOL.md, REGISTRATION.md (last line `Freeze commit: PENDING`), README.md.
Tokenizer preflight: `pilot/token_stats.json` saved (all seven judges pass, longest prompt 2,962 tokens).
Done 21 Dec 2026: independent review applied (see "QA of this registration" in REGISTRATION.md; the review text is still to be saved as `REVIEW_REGISTRATION.md`); `scripts/write_registration_json.py` run (status PENDING FREEZE).
To do: save the review text, freeze on main and the follow-up commit naming the freeze hash, go note naming it, pilot, primary, analysis.
