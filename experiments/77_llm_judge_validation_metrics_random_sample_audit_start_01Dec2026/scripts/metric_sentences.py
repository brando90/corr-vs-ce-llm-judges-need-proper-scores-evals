"""Second-coder helper: for a paper, print sentences that name any evaluation metric (no rule codes shown)."""
import re, sys, csv, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from code_papers import strip_refs, TXT
M = re.compile(r"pearson|spearman|kendall|correlat|accuracy|agreement|exact match|alignment|F1|kappa|κ|QWK|krippendorff|ICC|intra-?class|MAE|MSE|RMSE|mean (absolute|squared)|brier|log[- ]loss|cross[- ]entropy|NLL|RPS|calibration|ECE|KL|jensen|JSD|wasserstein|total variation", re.I)
rows = {r['frame_rank']: r for r in csv.DictReader(open(pathlib.Path(__file__).parent.parent / 'results' / 'rule_codes.csv'))}
for fr in sys.argv[1:]:
    r = rows[fr]; t = strip_refs((TXT / f"{r['source']}_{r['key']}.txt").read_text(errors='ignore'))
    t = re.sub(r"-\n", "", t); t = re.sub(r"\s+", " ", t)
    ss = [s for s in re.split(r"(?<=[.!?])\s+", t) if M.search(s) and re.search(r"human|annotat|expert|rater|crowd|judge|evaluator", s, re.I)]
    print(f"######## {fr} {r['title'][:80]}")
    for s in ss[:9]: print("  -", s[:260])
