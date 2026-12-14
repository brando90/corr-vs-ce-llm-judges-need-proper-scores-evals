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

VOCAB = {}

def scan_vocab(tok):
    """AMENDMENT_01 fix: every single token whose decoded text, stripped, equals a label digit; and the whitespace-only tokens.
    SentencePiece tokenizers (Mistral, Phi-3.5) emit a lone space token before the digit, which the first version missed."""
    if VOCAB:
        return VOCAB
    dig, ws = {}, []
    for i in range(len(tok)):
        try:
            d = tok.decode([i])
        except Exception:
            continue
        s = d.strip()
        if s in "0123456789" and len(s) == 1:
            dig.setdefault(s, []).append(i)
        else:
            piece = tok.convert_ids_to_tokens(i) or ""
            if (d != "" and s == "" and "\n" not in d) or (piece != "" and set(piece) <= set("\u2581\u0120 ")):
                ws.append(i)
    VOCAB.update(dig=dig, ws=ws)
    return VOCAB

def cand_ids(tok, labels):
    v = scan_vocab(tok)
    return [sorted(v["dig"].get(s, [])) for s in labels]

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
        # AMENDMENT_01: two-step path through the most likely whitespace-only token w: P(digit) = P(digit) + P(w) P(digit | w)
        ws = torch.tensor(VOCAB["ws"]); wbest = ws[lp[:, ws].argmax(1)]
        enc2 = tok([t for t in texts], return_tensors="pt", padding=True, add_special_tokens=False)
        ids2 = torch.cat([enc2["input_ids"], wbest[:, None]], 1).to("cuda:0"); am2 = torch.cat([enc2["attention_mask"], torch.ones(len(bt), 1, dtype=enc2["attention_mask"].dtype)], 1).to("cuda:0")
        with torch.no_grad():
            lp2 = torch.log_softmax(model(input_ids=ids2, attention_mask=am2).logits[:, -1, :].float(), -1).cpu()
        for i, it in enumerate(bt):
            pw = math.exp(lp[i, wbest[i]].item())
            pd = [float(sum(math.exp(lp[i, t].item()) for t in ids)) for ids in cands[i]]
            pv = [pw * float(sum(math.exp(lp2[i, t].item()) for t in ids)) for ids in cands[i]]
            pr = [a + b for a, b in zip(pd, pv)]
            mass = sum(pr); p = [x / mass for x in pr]
            top = int(lp[i].argmax())
            fh.write(json.dumps(dict(id=it["id"], set=it["set"], p_raw=p, cand_mass=mass, mass_direct=sum(pd), mass_via_space=sum(pv), ws_token=tok.decode([int(wbest[i])]), top_token=tok.decode([top]))) + "\n"); n += 1
        fh.flush()
        if (s0 // a.batch) % 20 == 0:
            print(f"{a.model} {s0 + len(bt)}/{len(items)} {time.time() - t0:.0f}s", flush=True)
    print("DONE", a.model, n, f"{time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    main()
