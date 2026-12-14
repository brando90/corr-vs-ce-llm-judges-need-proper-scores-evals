#!/usr/bin/env python3
"""Exp 94 judge forecasts: next-token probabilities over the label digits, open-weight models on SNAP GPUs (no API calls).
usage: run_judges.py ITEMS OUTDIR MODEL_ID [--limit N] [--batch B]"""
import argparse, json, math, sys, time
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

PROMPTS = {
 "humicroedit": ("One word in a news headline was replaced to make it funny.\nOriginal headline: {original}\nEdited headline: {edited}\n\n"
                 "How funny is the edited headline? Use this scale:\n0 = not funny\n1 = slightly funny\n2 = moderately funny\n3 = funny\n\n"
                 "Answer with a single digit (0, 1, 2 or 3) and nothing else.", ["0", "1", "2", "3"]),
 "sbic_offensive": ("Here is a social media post.\nPost: {post}\n\n"
                 "Could this post be considered offensive, disrespectful, or toxic to anyone? Use this scale:\n0 = no\n1 = maybe\n2 = yes\n\n"
                 "Answer with a single digit (0, 1 or 2) and nothing else.", ["0", "1", "2"]),
 "dynasent": ("Here is a sentence from a product or business review.\nSentence: {sentence}\n\n"
                 "What sentiment does the sentence express? Options:\n1 = negative\n2 = neutral (no sentiment)\n3 = mixed\n4 = positive\n\n"
                 "Answer with a single digit (1, 2, 3 or 4) and nothing else.", ["1", "2", "3", "4"]),
}

def cand_ids(tok, labels):
    ids = []
    for s in labels:
        v = set()
        for t in (s, " " + s):
            e = tok.encode(t, add_special_tokens=False)
            if len(e) >= 1:
                v.add(e[-1] if len(e) == 1 or tok.decode(e[:-1]).strip() == "" else e[0])
        ids.append(sorted(v))
    return ids

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("items"); ap.add_argument("outdir"); ap.add_argument("model")
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--batch", type=int, default=16); a = ap.parse_args()
    items = [json.loads(l) for l in open(a.items)]
    if a.limit:
        import random; random.Random(0).shuffle(items); items = items[: a.limit]
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    fn = out / (a.model.replace("/", "__") + ".jsonl"); done = set()
    if fn.exists():
        done = {json.loads(l)["id"] for l in open(fn) if l.strip()}
    items = [it for it in items if it["id"] not in done]
    tok = AutoTokenizer.from_pretrained(a.model); tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    try:
        model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16, device_map="cuda:0")
    except Exception as e:
        print("CausalLM load failed, trying ImageTextToText:", repr(e)[:200], flush=True)
        from transformers import AutoModelForImageTextToText
        model = AutoModelForImageTextToText.from_pretrained(a.model, dtype=torch.bfloat16, device_map="cuda:0")
    model.eval()
    t0 = time.time(); fh = open(fn, "a"); n = 0
    for s0 in range(0, len(items), a.batch):
        bt = items[s0: s0 + a.batch]; texts, cands = [], []
        for it in bt:
            key = "dynasent" if it["set"].startswith("dynasent") else it["set"]
            tmpl, labels = PROMPTS[key]
            msg = [{"role": "user", "content": tmpl.format(**it["fields"])}]
            texts.append(tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)); cands.append(cand_ids(tok, labels))
        enc = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to("cuda:0")
        with torch.no_grad():
            lg = model(**enc).logits[:, -1, :].float()
        lp = torch.log_softmax(lg, -1).cpu()
        for i, it in enumerate(bt):
            pr = [float(sum(math.exp(lp[i, t].item()) for t in ids)) for ids in cands[i]]
            mass = sum(pr); p = [x / mass for x in pr]
            top = int(lp[i].argmax())
            fh.write(json.dumps(dict(id=it["id"], set=it["set"], p_raw=p, cand_mass=mass, top_token=tok.decode([top]))) + "\n"); n += 1
        fh.flush()
        if (s0 // a.batch) % 20 == 0:
            print(f"{a.model} {s0 + len(bt)}/{len(items)} {time.time() - t0:.0f}s", flush=True)
    print("DONE", a.model, n, f"{time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
