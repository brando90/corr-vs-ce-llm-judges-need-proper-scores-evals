# Licences and attribution for the frozen data in this folder

Checked 14 Dec 2026. All three source datasets are released under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, which permits redistribution and adaptation with attribution. The files here are derived subsets (item text, per-item human label counts, and model forecasts), so they are kept in the repo with this attribution notice instead of being replaced by download scripts.

| Dataset | Where the licence is stated | Licence | Citation |
|---|---|---|---|
| Humicroedit (SemEval-2020 Task 7 data) | Zenodo record 3969509 (`license: cc-by-4.0`) | CC BY 4.0 | Hossain, Krumm, Gamon (2019), "President Vows to Cut <Taxes> Hair": Dataset and Analysis of Creative Text Editing for Humorous Headlines, NAACL; Hossain et al. (2020), SemEval-2020 Task 7 |
| Social Bias Inference Corpus (SBIC) | Hugging Face dataset card allenai/social_bias_frames (`license:cc-by-4.0`) | CC BY 4.0 | Sap et al. (2020), Social Bias Frames, ACL |
| DynaSent (rounds 1 and 2) | github.com/cgpotts/dynasent README and datasheet (data CC BY 4.0; code Apache 2.0) | CC BY 4.0 | Potts, Wu, Geiger, Kiela (2021), DynaSent, ACL |

Changes made: items were subset and reformatted to JSONL, human labels were aggregated to per-item counts, and DynaSent labels were collapsed from 4 to 3 classes for the main analysis (the 4-class counts are kept as `counts4`). The SBIC posts are third-party social media text that may be offensive.

Hugging Face lists the `SemEvalWorkshop/humicroedit` mirror as "license: unknown". The original Zenodo release is CC BY 4.0, and that release is the one cited here.

## SHA-256 of the frozen files

```
d01f85b03081d5ba96525ae0921884929d5128f762c35335c2397d6a456d3517 items.jsonl.gz
```
