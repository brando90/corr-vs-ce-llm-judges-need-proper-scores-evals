# Exp 100 (XSumFaith summary factuality): DRAFT, NOT REGISTERED (19 Dec 2026)

Work in progress for the second summary-consistency set. **Not frozen, nothing has run on a model, no vote analysis exists.** Files here may still change until a registration commit is made.

Done: Arena-specific code removed (one set `xsumfaith`, K=2 labels 1 = not factual, 2 = factual), new binary prompt (version `exp100-prompts-v1-frozen-2026-12-19` is still to be frozen), manifest built from google-research-datasets/xsum_hallucination_annotations @4abdbb2c (factuality csv) + EdinburghNLP/xsum @7d4d486c (1,858 summaries, 495 articles, pilot 364 / analysis 1,494 summaries, 99 / 396 articles), unit tests (11 of 12 pass; the frozen-hash test needs REGISTRATION.json), power planning (`stage1_sample_size_plan/`: power at most about 0.5 even if an article is as informative as an MT-Bench group).
To do: PROTOCOL.md, REGISTRATION.md/.json, tokenizer preflight on the host, independent review by a second model, freeze on main, go note naming the freeze hash, pilot, primary, analysis.
