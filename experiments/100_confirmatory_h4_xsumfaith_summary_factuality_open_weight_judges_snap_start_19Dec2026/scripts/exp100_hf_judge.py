#!/usr/bin/env python3
"""Exp 100 Hugging Face judge backend (GPU host only). NOT RUN, NOT TESTED against a real model: written to be exercised first by the 20-task preflight
that follows Brando's go ('sure do them, make progress, go!', Dec 19) and the registration commit. Importing this module needs torch and transformers; nothing else in the pilot package does.

Same interface as exp100_pilot_lib.FakeBackend (cand_ids, ws_ids, render, n_tokens, logprobs, max_tokens), so the extraction, the token cap, the resume logic
and the analysis are the code the dry run already exercised. The label-token scan is the Exp 94 AMENDMENT_01 logic (run_judges.py, scan_vocab): every single
token whose stripped decoded text is a label digit, plus the whitespace-only tokens used for the two-step path through a lone space.
Differences from Exp 94, all required by PROTOCOL sections 4 and 5: pinned revisions, no truncation (the caller stops above 16,384 tokens), only the last
position's logits are materialized (long prompts), prompts come from exp100_pilot_lib.render_user_message.
"""
from __future__ import annotations
import numpy as np
import exp100_pilot_lib as PL


class HFBackend:
    def __init__(self, model_id, revision, device_map="cuda:0", max_tokens=PL.TOKEN_CAP):
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        if not revision:
            raise ValueError(f"no pinned revision for {model_id}: pin weight and tokenizer revisions before the first call (PROTOCOL section 5)")
        self.torch, self.name, self.max_tokens, self.revision = torch, model_id, max_tokens, revision
        self.tok = AutoTokenizer.from_pretrained(model_id, revision=revision)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        self._vocab = None
        try:
            self.model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision, dtype=torch.bfloat16, device_map=device_map)
        except Exception as e:  # Gemma 3 checkpoints load as image-text models, as in Exp 94
            print("CausalLM load failed, trying ImageTextToText:", repr(e)[:200], flush=True)
            from transformers import AutoModelForImageTextToText
            self.model = AutoModelForImageTextToText.from_pretrained(model_id, revision=revision, dtype=torch.bfloat16, device_map=device_map)
        self.model.eval()
        self.device = next(self.model.parameters()).device

    # ---- tokenizer side (also used alone by the preflight)
    @staticmethod
    def scan_vocab(tok):
        dig, ws = {}, []
        for i in range(len(tok)):
            try:
                d = tok.decode([i])
            except Exception:
                continue
            s = d.strip()
            if len(s) == 1 and s in "0123456789":
                dig.setdefault(s, []).append(i)
            else:
                piece = tok.convert_ids_to_tokens(i) or ""
                if (d != "" and s == "" and "\n" not in d) or (piece != "" and set(piece) <= set("▁Ġ ")):
                    ws.append(i)
        return dict(dig=dig, ws=ws)

    def _v(self):
        if self._vocab is None:
            self._vocab = self.scan_vocab(self.tok)
        return self._vocab

    def cand_ids(self, labels):
        return [sorted(set(self._v()["dig"].get(l, []))) for l in labels]

    def ws_ids(self):
        return list(self._v()["ws"])

    def render(self, item):
        msg = [{"role": "user", "content": PL.render_user_message(item)}]
        return self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def n_tokens(self, texts):
        return [len(self.tok(t, add_special_tokens=False)["input_ids"]) for t in texts]

    # ---- model side
    def logprobs(self, texts, labels_list, append_ids=None):
        torch = self.torch
        enc = self.tok(texts, return_tensors="pt", padding=True, add_special_tokens=False)
        ids, am = enc["input_ids"], enc["attention_mask"]
        if append_ids is not None:
            ids = torch.cat([ids, torch.tensor(append_ids, dtype=ids.dtype)[:, None]], 1)
            am = torch.cat([am, torch.ones(len(texts), 1, dtype=am.dtype)], 1)
        with torch.no_grad():
            out = self.model(input_ids=ids.to(self.device), attention_mask=am.to(self.device), logits_to_keep=1)
        return torch.log_softmax(out.logits[:, -1, :].float(), -1).cpu().numpy()

    def free_cache(self):
        import gc
        gc.collect()
        self.torch.cuda.empty_cache()

    def free(self):
        del self.model
        import gc
        gc.collect()
        self.torch.cuda.empty_cache()


def tokenizer_preflight(model_id, revision, inputs_by_set, max_tokens=PL.TOKEN_CAP):
    """Tokenizer only, no model weights and no forward pass: label-token candidates per set and the exact token count of every pilot prompt."""
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(model_id, revision=revision)
    v = HFBackend.scan_vocab(tok)
    report = dict(model=model_id, revision=revision, n_whitespace_tokens=len(v["ws"]), sets={})
    for s, items in inputs_by_set.items():
        labels = PL.SET_LABELS[s]
        cands = [sorted(set(v["dig"].get(l, []))) for l in labels]
        lens = [len(tok(tok.apply_chat_template([{"role": "user", "content": PL.render_user_message(i)}], tokenize=False, add_generation_prompt=True),
                       add_special_tokens=False)["input_ids"]) for i in items]
        report["sets"][s] = dict(labels=labels, candidates_per_label=[len(c) for c in cands], every_label_has_a_candidate=all(len(c) > 0 for c in cands),
                                 n_prompts=len(items), max_tokens=int(max(lens)), mean_tokens=float(np.mean(lens)), n_over_cap=int(sum(x > max_tokens for x in lens)))
    report["passes"] = all(d["every_label_has_a_candidate"] and d["n_over_cap"] == 0 for d in report["sets"].values())
    return report
