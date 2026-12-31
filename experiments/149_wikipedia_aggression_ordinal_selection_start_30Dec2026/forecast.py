"""One forward-only process per pinned judge. Never reads ratings."""
import argparse
import hashlib
import json
import os
import re
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAN = (HERE / "PREREG.md").read_text()
ROSTER = re.findall(r"^\d\. (\S+/\S+) ([a-f0-9]{40})$", PLAN, re.M)
TEMPLATE = PLAN.split("```text\n")[1].split("\n```")[0]


def main():
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("index", type=int, choices=range(4))
    p.add_argument("inputs", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("hubs", type=Path, nargs="+")
    a = p.parse_args()
    assert len(ROSTER) == 4 and torch.cuda.device_count() == 1
    assert torch.__version__.split("+")[0] == "2.7.0" and transformers.__version__ == "4.55.4"
    digest = hashlib.sha256(a.inputs.read_bytes()).hexdigest()
    receipt = json.loads((HERE / f"{a.inputs.stem}_receipt.json").read_text())
    assert digest == receipt["prompts_sha256"]
    torch.manual_seed(149)
    name, revision = ROSTER[a.index]
    rel = Path("models--" + name.replace("/", "--")) / "snapshots" / revision
    folder = next(h / rel for h in a.hubs if (h / rel).is_dir())
    tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True, padding_side="left")
    ids = [tokenizer.encode(str(i), add_special_tokens=False) for i in range(7)]
    assert all(len(x) == 1 for x in ids) and len({x[0] for x in ids}) == 7
    token_ids = [x[0] for x in ids]
    items = []
    for line in a.inputs.read_text().splitlines():
        row = json.loads(line)
        tid = row.pop("task_id")
        assert set(row) == {"comment"}
        tokens = tokenizer.apply_chat_template(
            [{"role": "user", "content": TEMPLATE.format(**row)}],
            tokenize=True, add_generation_prompt=True, enable_thinking=False)
        items.append((len(tokens), tid, tokens))
    items.sort()
    assert len(items) == len({i[1] for i in items}) == sum(receipt["parts"].values())
    a.output.mkdir(parents=True, exist_ok=True)
    path = a.output / f"{a.index}.jsonl"
    previous = [json.loads(r)["task_id"] for r in path.read_text().splitlines()] if path.exists() else []
    assert previous == [i[1] for i in items[:len(previous)]]
    assert len(previous) % 8 == 0 or len(previous) == len(items)
    info = dict(model=name, revision=revision, digit_ids=token_ids, min_length=items[0][0],
                max_length=items[-1][0], input_tokens=sum(i[0] for i in items),
                gpu=torch.cuda.get_device_name(), torch=torch.__version__,
                transformers=transformers.__version__, input_digest=digest)
    print(os.getpid(), info, flush=True)
    model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True,
            torch_dtype=torch.bfloat16, attn_implementation="sdpa").eval().to("cuda")
    assert items[-1][0] <= model.config.max_position_embeddings
    start = time.monotonic()
    with path.open("a") as f, torch.inference_mode():
        for j in range(len(previous), len(items), 8):
            batch = items[j:j + 8]
            inputs = tokenizer.pad({"input_ids": [i[2] for i in batch]}, padding=True,
                                   return_tensors="pt").to("cuda")
            pos = (inputs.attention_mask.cumsum(-1) - 1).clamp_min(0)
            out = model(input_ids=inputs.input_ids, attention_mask=inputs.attention_mask,
                        position_ids=pos, use_cache=False, logits_to_keep=1)
            logits = out.logits[:, -1, token_ids].float().cpu()
            assert logits.isfinite().all()
            rows = [dict(task_id=i[1], tokens=i[0], logits=x) for i, x in zip(batch, logits.tolist())]
            f.write("".join(json.dumps(r) + "\n" for r in rows))
            f.flush()
            if j % 200 == 0 or j + 8 >= len(items):
                print(j+len(batch), round(time.monotonic()-start, 2), "seconds", flush=True)
    info.update(records=len(items), peak_bytes=torch.cuda.max_memory_allocated(),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (a.output / f"{a.index}.json").write_text(json.dumps(info, sort_keys=True, indent=2)+"\n")


if __name__ == "__main__":
    main()
