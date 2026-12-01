"""Draw the 20-paper blind-recode sample from Exp 77's INCLUDED papers (seed 796). Deterministic."""
import csv, pathlib, random
H = pathlib.Path(__file__).resolve().parent.parent
E77 = next((H.parent).glob("77_llm_judge_validation*"))
inc = [r for r in csv.DictReader(open(E77 / "results" / "screening_log.csv")) if r["decision"] == "INCLUDED"]
frame = {r["key"]: r for r in csv.DictReader(open(E77 / "results" / "frame.csv"))}
inc.sort(key=lambda r: int(r["frame_rank"]))
rng = random.Random(796)
pick = rng.sample(inc, 20)
with open(H / "results" / "blind_sample_20.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["slot", "frame_rank", "source", "key", "title", "year", "url"])
    for i, r in enumerate(pick, 1):
        fr = frame.get(r["key"], {})
        w.writerow([i, r["frame_rank"], r["source"], r["key"], r["title"], fr.get("year", ""), fr.get("url", "")])
print(len(inc), "included;", len(pick), "drawn")
