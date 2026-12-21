# Exp 100 (XSumFaith summary factuality): DRAFT, NOT REGISTERED (status 21 Dec 2026)

**Not frozen, nothing has run on a model, no vote analysis exists.** Files here may still change until a registration commit is made.

Done: code adapted to one set `xsumfaith` (K = 2, 1 = not factual, 2 = factual), binary prompt, manifest from google-research-datasets/xsum_hallucination_annotations @4abdbb2c (factuality csv) + EdinburghNLP/xsum @7d4d486c (1,858 summaries, 495 articles; pilot 364 / analysis 1,494 summaries, 99 / 396 articles), launcher counts and private-input hashes, unit tests, power planning (`stage1_sample_size_plan/`: power at most about 0.5), PROTOCOL.md, REGISTRATION.md (last line `Freeze commit: PENDING`), README.md.
Tokenizer preflight: `pilot/token_stats.json` saved (all seven judges pass, longest prompt 2,962 tokens).
To do: independent review by a second model (`REVIEW_REGISTRATION.md`) and fixes, `scripts/write_registration_json.py` to write REGISTRATION.json, freeze on main and the follow-up commit naming the freeze hash, go note naming it, pilot, primary, analysis.
