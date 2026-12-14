# Licences and attribution for the frozen data in this folder

Checked 14 Dec 2026. All three source datasets are released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, which permits redistribution and adaptation with attribution. The files here are derived subsets (item text, per-item human label counts, and model forecasts), so they are kept in the repo with this attribution notice instead of being replaced by download scripts.

| Dataset | Where the licence is stated | Licence | Citation |
|---|---|---|---|
| Humicroedit (SemEval-2020 Task 7 data) | Zenodo record 3969509 (`license: cc-by-4.0`) | CC BY 4.0 | Hossain, Krumm, Gamon (2019), "President Vows to Cut <Taxes> Hair": Dataset and Analysis of Creative Text Editing for Humorous Headlines, NAACL; Hossain et al. (2020), SemEval-2020 Task 7 |
| Social Bias Inference Corpus (SBIC) | Hugging Face dataset card allenai/social_bias_frames (`license:cc-by-4.0`) | CC BY 4.0 | Sap et al. (2020), Social Bias Frames, ACL |
| DynaSent (rounds 1 and 2) | github.com/cgpotts/dynasent README and datasheet (data CC BY 4.0; code Apache 2.0) | CC BY 4.0 | Potts, Wu, Geiger, Kiela (2021), DynaSent, ACL |

Changes made: items were subset and reformatted to JSONL, human labels were aggregated to per-item counts, and DynaSent labels were collapsed from 4 to 3 classes for the main analysis (the 4-class counts are kept as `counts4`). The SBIC posts are third-party social media text that may be offensive.

Hugging Face lists the `SemEvalWorkshop/humicroedit` mirror as "license: unknown". The original Zenodo release is CC BY 4.0, and that release is the one cited here.

## SHA-256 of the frozen files (Exp 94 data_frozen)

```
d01f85b03081d5ba96525ae0921884929d5128f762c35335c2397d6a456d3517  items.jsonl.gz
c3efe2bf0f434c244aa70b86e00dc57c5632ab812f668394853f5674363627da  forecasts/Qwen__Qwen2.5-1.5B-Instruct.jsonl.gz
c8cc4ce9e1881abd4bf2fff9f0ace3d9fcb815b90bbaac4578b2197bc23cff64  forecasts/Qwen__Qwen2.5-7B-Instruct.jsonl.gz
cf83795e8a0d6244d663b61e6efabd7885510dc9291ea70ce17b64d8f59644c6  forecasts/google__gemma-3-12b-it.jsonl.gz
cf936e7a5b88a496504f32459c61425ac0ce7dc682f22095b9b85009fb415846  forecasts/google__gemma-3-27b-it.jsonl.gz
648870e408eec333a77e71c6f92d85a08f10ed97b54cfa272e5f6c180714fbfc  forecasts/meta-llama__Llama-3.1-8B-Instruct.jsonl.gz
edac1c5d725fe4a99bb0a369db1e364f3b7005b799a96e18017c6db364102f15  forecasts/microsoft__Phi-3.5-mini-instruct.jsonl.gz
86aa4e81979a9e8255583cec1fee53fb2089443179bbc2a471213d2a75d579f9  forecasts/mistralai__Mistral-7B-Instruct-v0.3.jsonl.gz
```

## SHA-256 of the Exp 96 frozen files (data_frozen of Exp 96; Codex forecasts and 4x300 subset)

```
be02f9301976cc58294f3c10089b3e7d27e0f0ea635ab4fdf7321ce5a819f758  codex__gpt-6.3-astra.jsonl
3323014a867cc6f60da2ed22f0d7478146dab4ae1bad60788aa2806bd2cf62a7  subset96.jsonl.gz
```
