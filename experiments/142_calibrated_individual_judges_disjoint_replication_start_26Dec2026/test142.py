"""Synthetic-only tests. No use of the human labels, forecasts, manifest or model roster."""
import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("analysis142", Path(__file__).with_name("analyze142.py"))
a = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(a)
np = a.np


def blob(rows):
    return b"".join(json.dumps(row).encode()+b"\n" for row in rows)


@pytest.fixture
def study(tmp_path, monkeypatch):
    data, pred, out = [tmp_path/key for key in ("data", "pred", "out")]
    data.mkdir()
    pred.mkdir()
    monkeypatch.setattr(a, "HERE", tmp_path)
    for key in ("prepare142.py", "predict142.py"):
        (tmp_path/key).write_text("# fixture\n")
    (tmp_path/"roster.json").write_bytes(a.canonical([{"id": str(i)} for i in range(12)]))
    ids = [f"private-id-{i}" for i in range(900)]
    items = blob([dict(id=uid, prompt="p"+uid, response="r"+uid) for uid in ids])
    records = [dict(id=uid, votes=[i % 5, (i+1) % 5]+[0]*(i % 3)) for i, uid in enumerate(ids)]
    dev, test = blob(records[:400][::-1]), blob(records[400:][::-1])
    (data/"items.jsonl").write_bytes(items)
    (data/"dev.jsonl").write_bytes(dev)
    manifest = dict(experiment=142, unique_prompts=900, unique_responses=900,
                    prior_prompt_overlap=0, prior_answer_overlap=0,
                    output_sha256={"items.jsonl": a.sha(items), "dev.jsonl": a.sha(dev), "test.jsonl": a.sha(test)})
    (tmp_path/"prep_manifest.json").write_bytes(a.canonical(manifest))
    for j, key in enumerate(a.IDS):
        probs = np.random.default_rng(j).dirichlet(np.ones(5), size=900)
        rows = [dict(id=uid, p=p.tolist(), tokens=77, mass=.4 if i == 0 else .7 if j == 1 else .8)
                for i, (uid, p) in enumerate(zip(ids, probs))]
        (pred/(key+".jsonl")).write_bytes(blob(rows[::-1]))
    return data, pred, out, test


def test_lock_recreates_before_opening_test(study):
    data, pred, out, test = study
    assert not (data/"test.jsonl").exists()
    with pytest.raises(ValueError, match="Missing decision lock"):
        a.run("score", data, pred, out)
    a.run("lock", data, pred, out)
    path = out/"lock.json"
    original = path.read_bytes()
    lock = json.loads(original)
    assert lock["digit_mass_gate_pass"] is False
    assert lock["elicitation"]["00"]["mass"]["below_half"] == 1
    assert set(lock["sha256"]["forecasts"]) == set(a.IDS)
    a.run("lock", data, pred, out)
    assert original == path.read_bytes()
    path.write_bytes(original+b" ")
    with pytest.raises(ValueError, match="lock mismatch"):
        a.run("score", data, pred, out)
    with pytest.raises(ValueError, match="Refusing"):
        a.run("lock", data, pred, out)
    path.write_bytes(original)
    for f in (pred/"07.jsonl", data.parent/"predict142.py"):
        old = f.read_bytes()
        f.write_bytes(old.replace(b'"tokens": 77', b'"tokens": 78') if f.suffix == ".jsonl" else b"# changed")
        with pytest.raises(ValueError, match="lock mismatch"):
            a.run("score", data, pred, out)
        f.write_bytes(old)
    (data/"test.jsonl").write_bytes(test+b" ")
    with pytest.raises(ValueError, match="Wrong test digest"):
        a.run("score", data, pred, out)
    assert not (out/"scores.json").exists()


def test_end_to_end_repeated_exact_output(study):
    data, pred, out, test = study
    a.run("lock", data, pred, out)
    (data/"test.jsonl").write_bytes(test)
    a.run("score", data, pred, out)
    raw = (out/"scores.json").read_bytes()
    a.run("score", data, pred, out)
    assert raw == (out/"scores.json").read_bytes()
    assert {p.name for p in out.iterdir()} == {"lock.json", "scores.json"}
    lock = (out/"lock.json").read_bytes()
    assert b"private-id-" not in raw+lock and b'"votes":' not in raw+lock
    result = json.loads(raw)
    assert result["lock_sha256"] == a.sha(lock)
    assert result["draws"] == 10_000 and result["stability"]["draws"] == 2_000
    assert result["test_votes"] == 1501
    assert result["digit_mass_gate_pass"] is False and not result["usable_deployment_support"]
    assert len(result["primary"]) == 4
    for arm in a.ARMS:
        record = result["arms"][arm]
        for s in a.SELECTORS:
            assert record["policies"][s] == record["judges"][record["selected"][s]]
            assert sum(result["stability"]["arms"][arm][s]["choices"].values()) == 2000
    for k in a.POLICIES:
        for metric in a.METRICS:
            x, y = [result["arms"][n]["policies"][k][metric]["value"] for n in a.ARMS]
            assert result["policies"][k][metric]["value"] == pytest.approx((x+y)/2)
            assert result["arm_B_minus_A"][k][metric]["value"] == pytest.approx(y-x)
    for key, row in result["primary"].items():
        expected = sum(arm["paired"][key]["rps"]["value"] for arm in result["arms"].values())/2
        ref = result["policies"]["constant"]["rps"]["value"]
        assert row["rps"]["value"] == pytest.approx(expected)
        assert row["rps_points"]["value"] == pytest.approx(100*expected/ref)
        s = result["stability"]["contrasts"][key]
        assert s["negative"]+s["positive"]+s["zero"] == pytest.approx(1.)


def test_missing_corrupt_forecasts_and_ballots(study):
    data, pred, out, _ = study
    row = dict(id="x", p=[.2]*5, tokens=5, mass=.9)
    for change in (dict(p=[0]*5), dict(p=[True, 0, 0, 0, 0]), dict(p=[.1, .9]),
                   dict(p=[.2]*4+[np.nan]), dict(p=[-.01, 1.01, 0, 0, 0]),
                   dict(mass=1.2), dict(mass=False), dict(tokens=0), dict(id="y")):
        with pytest.raises(ValueError):
            a.forecasts(blob([row | change]), ["x"])
    with pytest.raises(ValueError, match="Duplicate"):
        a.forecasts(blob([row, row]), ["x"])
    with pytest.raises(ValueError, match="Duplicate"):
        a.decode(b'{"id":"a","id":"b"}')
    for invalid in ([0], [True, 1], [4, 5], [0., 3]):
        with pytest.raises(ValueError, match="Invalid vote"):
            a.vote_lists(blob([dict(id="x", votes=invalid)]), ["x"])
    (pred/"09.jsonl").unlink()
    with pytest.raises(ValueError, match="Wrong forecast roster"):
        a.run("lock", data, pred, out)
    (data/"dev.jsonl").write_text("")
    with pytest.raises(ValueError, match="Development digest"):
        a.run("lock", data, pred, out)


def test_draw_order_and_no_selection_leakage(study):
    data, pred, _, _ = study
    digest, q, votes, _, diag = a.inputs(data, pred)
    assert votes[0] == [0, 1] and votes[399] == [4, 0]
    gen = np.random.default_rng(np.random.SeedSequence(202612260142).spawn(4)[0])
    indices = [int(gen.integers(len(v))) for v in votes]
    for meta in diag.values():
        meta["mass"]["median"] = .8
    lock, fitted, labels = a.decide(q[:, :400], votes, digest, diag)
    assert lock["digit_mass_gate_pass"] is True
    np.testing.assert_array_equal(labels, [v[j] for v, j in zip(votes, indices)])
    assert lock["sampled_indices_sha256"] == a.sha(a.canonical(indices))
    modified = list(votes)
    modified[100:200] = [[4, 4]]*100
    alt, refit, _ = a.decide(q[:, :400], modified, digest, diag)
    assert lock["arms"]["A"]["calibration"] == alt["arms"]["A"]["calibration"]
    assert lock["arms"]["A"]["constant"] != alt["arms"]["A"]["constant"]
    assert lock["arms"]["B"] == alt["arms"]["B"]
    np.testing.assert_array_equal(fitted["A"][0][1], refit["A"][0][1])
    with pytest.raises(ValueError, match="Development"):
        a.decide(q, votes, digest, diag)


def test_linear_quantiles_strict_thresholds_empty_bins_and_floor():
    means = np.stack([np.arange(100)/99, np.ones(100), np.r_[np.zeros(70), np.ones(30)], np.arange(100)[::-1]/99])
    labels = np.arange(100) % 4
    cuts, probs, sizes = a.fit(means, labels)
    np.testing.assert_allclose(cuts[0], [1/3, 2/3])
    np.testing.assert_array_equal(sizes[1], [100, 0, 0])
    np.testing.assert_array_equal(sizes[2], [70, 0, 30])
    lookup = np.broadcast_to([1., 1.0001, 0.9999], (4, 3))
    np.testing.assert_array_equal(a.bins(lookup, cuts)[1], [0, 2, 0])
    for j in range(4):
        for k in range(3):
            observed = [v for z, v in zip(means[j], labels) if sum(t < z for t in cuts[j]) == k]
            assert sizes[j, k] == len(observed)
            row = np.array([max((observed.count(i)+.2*list(labels).count(i))/(len(observed)+20), 1e-6)
                            for i in range(5)])
            np.testing.assert_allclose(probs[j, k], row/row.sum(), atol=1e-14)


def test_selection_ties_and_undefined():
    y = np.array([0, 2, 2, 3, 4])
    good = a.smooth(np.eye(5)[y])
    fixed = np.full_like(good, .2)
    choices, _, ties, undefined = a.select(np.stack([fixed, good, good, fixed]), y)
    assert set(choices.values()) == {1}
    assert all(tied == ["06", "07"] for tied in ties.values())
    assert undefined["pearson"] == undefined["spearman"] == ["00", "09"]
    choices, _, ties, undefined = a.select(np.stack([fixed]*4), y)
    assert set(choices.values()) == {0}
    assert undefined["spearman"] == list(a.IDS)
    np.testing.assert_array_equal(a.ranks(y), [1., 2.5, 2.5, 4., 5.])
    assert a.corr(y, -y, True) == pytest.approx(-1.)


def test_metrics_direct_individual_loss_and_arm_absolute_error():
    p = np.array([[.4, .1, .15, .05, .3], [.05, .2, .25, .2, .3]])
    votes = [[0, 4], [2, 2, 1, 3, 4]]
    h = np.stack([np.bincount(row, minlength=5)/len(row) for row in votes])
    w = np.array([[.5, .5], [1., 0], [0., 1.]])
    values, human = a.metrics(p[None], h, w)
    direct = [np.mean([sum((sum(q[:i+1])-int(y <= i))**2 for i in range(4))/4 for y in row])
              for q, row in zip(p, votes)]
    np.testing.assert_allclose(values[:, 0, 0], w @ direct, rtol=0, atol=1e-14)
    np.testing.assert_allclose(values[:, 0, 1], w @ [-np.log(q[row]).mean() for q, row in zip(p, votes)])
    np.testing.assert_allclose(values[:, 0, 2], w @ (.5*np.abs(p-h).sum(1)))
    np.testing.assert_allclose(human, [45, 50, 40])
    np.testing.assert_allclose(values[:, 0, 4], [2.5, 15, 10])


def test_shared_ratios_holm_and_zero_differences():
    assert a.holm([.05, .01, .001, .012]) == pytest.approx([.05, .03, .004, .03])
    base = np.linspace(.15, .4, 1001)[:, None]
    policy = dict(constant=base, rps=.8*base, spearman=.8*base, pearson=.7*base, mse=.9*base)
    result = a.infer(policy)
    assert result["constant_minus_rps"]["rps_points"]["ci95"] == pytest.approx([20., 20.])
    assert result["spearman_minus_rps"]["p"] == 1
    assert result["pearson_minus_rps"]["negative_support"]
    assert result["mse_minus_rps"]["material_advantage"]
    assert result["mse_minus_rps"]["p"] == pytest.approx(2/1001)
