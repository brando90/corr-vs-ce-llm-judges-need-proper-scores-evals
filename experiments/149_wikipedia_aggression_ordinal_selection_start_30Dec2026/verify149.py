"""Check the full saved record, including probability integrals and signed decisions."""
from pathlib import Path
import json
import sys
import numpy as np
from threadpoolctl import threadpool_limits
from analyze import read_stage, calibrate, NAMES, HERE


def verify(root):
    x, c, w, ids = read_stage(root, "pilot")
    z, d, v, other = read_stage(root, "main")
    ans = json.loads((HERE / "results.json").read_text())
    pilot = json.loads((HERE / "pilot.json").read_text())
    n = pilot["n"]
    assert n == next((m for m in (1536, 2304, 3072)
                      if 2.242*pilot["pilot_s"]*(400/m)**.5 <= .5), 3072)
    assert not set(ids) & set(other)
    texts = [json.loads(line)["comment"] for part in ["pilot", "main"]
             for line in (root / f"{part}.jsonl").read_text().splitlines()]
    assert len(set(" ".join(t.casefold().split()) for t in texts)) == len(ids) + len(other)
    assert ans["forecasts"] == len(texts)*4 == sum(a["items"]*4 for a in ans["splits"].values())
    for key, counts in zip(["calibration", "pilot", "validation", "test"],
                           [c[:1024], c[1024:], d[:n], d[n:]]):
        assert counts.sum() == ans["splits"][key]["votes"]
        assert counts.sum(0).tolist() == ans["splits"][key]["grades"]
    constant = (c[:1024] / c[:1024].sum(1, keepdims=True)).mean(0)
    with threadpool_limits(limits=1):
        q = calibrate(x[:1024], c[:1024], z[n:])
    # Independently sum over each held-out vote without using the loss tensor.
    risk = []
    for pred in [*q.transpose(1, 0, 2), np.tile(constant, (n, 1))]:
        terms = []
        for i, count in enumerate(d[n:]):
            labels = np.repeat(np.arange(7), count)
            targets = labels[:, None] <= np.arange(6)
            terms.append(np.square(np.cumsum(pred[i])[:6] - targets).mean())
        risk.append(np.mean(terms))
    np.testing.assert_allclose(risk, [ans["models_test"][k]["nrps"] for k in NAMES] +
                               [ans["constant"]], rtol=0, atol=1e-12)
    print("Phi minus Qwen, test nRPS in skill points:", 100 * (risk[2]-risk[0])/risk[-1])
    table = np.array(ans["paired_table"])
    assert table.sum() == 20000 and table.trace() == ans["same"]
    assert sum(ans[k] for k in ["same", "better", "worse"]) == table.sum()
    risks = {}
    for name, stats in ans["selection"].items():
        counts = np.array(stats["counts"])
        assert counts.sum() == 20000
        if name in ("nRPS", "MSE"):
            np.testing.assert_array_equal(counts, table.sum(axis=int(name == "nRPS")))
        risks[name] = np.average(ans["raw_test"] if name.startswith("raw") else risk[:4], weights=counts)
        assert abs(risks[name] - stats["nrps"]) < 1e-12
    risks["constant"] = risk[-1]
    for name, row in ans["contrast"].items():
        gain = 100*(risks[name] - risks["nRPS"])/risk[-1]
        assert abs(gain-row["gain"]) < 1e-10
        l, h = row["simultaneous"]
        assert l <= row["marginal"][0] <= row["marginal"][1] <= h
        assert row["p"] <= row["p_holm"] <= min(1, 2*row["p"])
    print("PASS: disjoint text, model manifest, vote counts, test risks, choices and gains")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
