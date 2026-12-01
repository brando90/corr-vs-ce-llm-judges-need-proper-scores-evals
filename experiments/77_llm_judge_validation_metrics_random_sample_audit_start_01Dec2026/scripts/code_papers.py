"""Exp 77 rule-based screener/coder. Downloads full texts in frame order, applies the pre-registered
eligibility rule and codebook, stops at N=120 eligible or 600 screened. Deterministic given the texts."""
import csv, json, re, subprocess, sys, time, pathlib, requests
HERE = pathlib.Path(__file__).resolve().parent.parent
TXT = HERE / "data" / "fulltext"; TXT.mkdir(parents=True, exist_ok=True)
N_TARGET, MAX_SCREEN, WIN = 120, 600, 400

HUMAN = re.compile(r"human[- ]annotat\w*|human[- ]judg\w*|human[- ]ratings?|human[- ]preferences?|human[- ]evaluat\w*|"
                   r"human[- ]labels?|expert[- ]annotat\w*|annotators|crowd\w*|human[- ]scores?", re.I)
JUDGE = re.compile(r"judge|autorater|evaluator", re.I)
SURVEY = re.compile(r"\b(survey|position|review|tutorial|perspective)\b", re.I)
METRICS = {
    "CORR": r"pearson|spearman|kendall|correlation",
    "AGREE": r"accuracy|agreement|exact[- ]match|alignment rate|consistency with human",
    "F1": r"\bF1\b|\bF-1\b|f1[- ]score|macro[- ]F1|precision and recall",
    "KAPPA": r"kappa|κ|\bQWK\b",
    "ALPHA_ICC": r"krippendorff|\bICC\b|intra-?class|gwet",
    "ERR": r"\bMAE\b|\bMSE\b|\bRMSE\b|mean absolute error|mean squared error|root mean squared?",
    "PROPER": r"brier|log[- ]loss|negative log[- ]likelihood|\bNLL\b|cross[- ]entropy|ranked probability score|\bRPS\b|\bCRPS\b",
    "CALIB": r"expected calibration error|\bECE\b|calibration error|reliability diagram",
    "DIV": r"KL[- ]divergence|kullback|jensen[- ]shannon|\bJSD\b|total variation|wasserstein|earth mover",
}
METRICS = {k: re.compile(v, re.I) for k, v in METRICS.items()}
DIST = re.compile(r"probability distribution|distribution over (scores|labels|ratings|classes|outcomes|options)|soft labels?|"
                  r"token probabilit\w*|log[- ]?probs?\b|logprobs|verbalized confidence|predicted distribution", re.I)
PAIR = re.compile(r"pairwise|pair-wise|preference between|which (response|answer|output) is better|win[- ]rate", re.I)
SYSLVL = re.compile(r"system[- ]level|leaderboard|chatbot arena|\belo\b", re.I)
ITEMLVL = re.compile(r"(instance|item|sample|segment|summary|turn|response|example)[- ]level|per[- ](item|instance|sample|example)", re.I)
NUMW = dict(two=2, three=3, four=4, five=5, six=6, seven=7, eight=8, nine=9, ten=10)
LPI = [re.compile(r"\b(\d{1,3}|two|three|four|five|six|seven|eight|nine|ten) (?:independent |human |expert |different )*(?:annotators|raters|experts|workers|crowdworkers|annotations|ratings|labels|judgments)(?: per| for each| each| for every)", re.I),
       re.compile(r"(?:annotated|rated|labeled|labelled|judged|evaluated|scored) by (\d{1,3}|two|three|four|five|six|seven|eight|nine|ten) (?:independent |human |expert |different )*(?:annotators|raters|experts|workers|crowdworkers|humans|people)", re.I)]

def strip_refs(t):
    lines = t.split("\n")
    idx = [i for i, l in enumerate(lines) if l.strip() in ("References", "REFERENCES", "Bibliography", "R EFERENCES")]
    idx = [i for i in idx if i > 0.25 * len(lines)]
    if not idx: return t
    s = idx[0]
    app = re.compile(r"^(Appendix|APPENDIX|A\s+[A-Z][\w ,:-]{2,70}|A\.\d?\s?[A-Z][\w ,:-]{2,70}|A PPENDIX.*)$")
    e = next((j for j in range(s + 1, len(lines)) if app.match(lines[j].strip())), len(lines))
    return "\n".join(lines[:s] + lines[e:])

def near(t, pat, anchor, win=WIN):
    """True if pat occurs within win chars of an anchor match. Returns first context snippet."""
    anchors = [m.start() for m in anchor.finditer(t)]
    if not anchors: return None
    import bisect
    for m in pat.finditer(t):
        i = bisect.bisect_left(anchors, m.start() - win)
        if i < len(anchors) and anchors[i] <= m.start() + win:
            return t[max(0, m.start() - 150): m.end() + 150].replace("\n", " ")
    return None

def get_text(row):
    key = row["key"].replace("/", "_"); p = TXT / f"{row['source']}_{key}.txt"
    if p.exists(): return p.read_text(errors="ignore")
    pdf = TXT / f"tmp.pdf"
    try:
        r = requests.get(row["url"], timeout=120, headers={"User-Agent": "exp77-audit (research; brando90)"})
        if not r.ok or not r.content.startswith(b"%PDF"): p.write_text(""); return ""
        pdf.write_bytes(r.content)
        subprocess.run(["pdftotext", "-q", str(pdf), str(p)], timeout=180)
    except Exception as ex:
        print("ERR", row["key"], ex, file=sys.stderr); p.write_text("")
    time.sleep(2 if row["source"] == "arxiv" else 1)
    return p.read_text(errors="ignore") if p.exists() else ""

def code(t):
    t = strip_refs(t)
    c = {}
    for k, pat in METRICS.items():
        s = near(t, pat, HUMAN); c[k] = int(s is not None); c[k + "_ctx"] = (s or "")[:400]
    c["output_type"] = "distribution" if near(t, DIST, JUDGE) else ("pairwise" if near(t, PAIR, JUDGE) else "scalar")
    c["level"] = "system" if (near(t, SYSLVL, HUMAN) and not ITEMLVL.search(t)) else "item"
    nums = []
    for pat in LPI:
        for m in pat.finditer(t):
            v = m.group(1).lower(); nums.append(NUMW.get(v) or int(v))
    nums = [n for n in nums if 1 <= n <= 200]
    c["labels_per_item"] = max(nums) if nums else "unreported"
    return t, c

def main():
    frame = list(csv.DictReader(open(HERE / "results" / "frame.csv")))
    log, coded, n_inc = [], [], 0
    for row in frame[:MAX_SCREEN]:
        if n_inc >= N_TARGET: break
        t = get_text(row)
        dec, reason = "INCLUDED", ""
        if len(t) < 2000: dec, reason = "EXCLUDED", "no_fulltext"
        elif SURVEY.search(row["title"]): dec, reason = "EXCLUDED", "survey_or_position_title"
        elif not JUDGE.search(t): dec, reason = "EXCLUDED", "no_judge_term"
        else:
            tt, c = code(t)
            if not HUMAN.search(tt): dec, reason = "EXCLUDED", "no_human_reference"
            elif not any(c[k] for k in METRICS): dec, reason = "EXCLUDED", "no_metric_near_human_reference"
        log.append(dict(frame_rank=row["frame_rank"], source=row["source"], key=row["key"], title=row["title"], decision=dec, reason=reason))
        if dec == "INCLUDED":
            n_inc += 1
            coded.append(dict(frame_rank=row["frame_rank"], source=row["source"], key=row["key"], title=row["title"], year=row["year"], **c))
        print(row["frame_rank"], dec, reason, n_inc, row["title"][:70], flush=True)
    with open(HERE / "results" / "screening_log.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(log[0])); w.writeheader(); w.writerows(log)
    with open(HERE / "results" / "rule_codes.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(coded[0])); w.writeheader(); w.writerows(coded)
    print("screened", len(log), "included", n_inc)
if __name__ == "__main__": main()
