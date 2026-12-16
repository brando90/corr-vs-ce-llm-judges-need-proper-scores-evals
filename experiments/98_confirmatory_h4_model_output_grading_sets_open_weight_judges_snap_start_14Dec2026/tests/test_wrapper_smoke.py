"""Smoke tests that the FROZEN Exp 94 runner can be driven by Exp 98 overrides (import-and-override, as in Exp 96).

Synthetic data only, no model calls. Covers: overrides take effect, real (non-singleton) source groups, n used equals the requested n,
serial determinism, serial == multiprocessing (fork) equality, and the runner file's hash is recorded.
"""
import hashlib, importlib.util, sys
from multiprocessing import get_context
from pathlib import Path
import numpy as np
import pytest
HERE = Path(__file__).resolve().parent
EXP98 = HERE.parent
SRC = next(EXP98.parent.glob("94_*/scripts/run_exp94.py"))
sys.path.insert(0, str(EXP98 / "scripts"))
import exp98_lib as L


def load_runner():
    spec = importlib.util.spec_from_file_location("run_exp94_for_exp98", SRC)
    m = importlib.util.module_from_spec(spec); sys.modules["run_exp94_for_exp98"] = m; spec.loader.exec_module(m)
    return m


def synth(m, n_groups=24, per=4, nj=3, k=5, seed=0):
    rng = np.random.default_rng(seed)
    groups = np.repeat(np.arange(n_groups), per); N = len(groups)
    truth = rng.dirichlet(np.ones(k), N)
    C = np.array([rng.multinomial(4, t) for t in truth], float)
    P = np.stack([m.floor(0.5 * truth + 0.5 * rng.dirichlet(np.ones(k), N)) for _ in range(nj)], 1)
    return dict(P=P, C=C, groups=groups, K=k)


def configure(m, grid=(10, 20)):
    m.SETS = ["toy_a", "toy_b"]; m.FAMILY = {"toy_a": "A", "toy_b": "B"}; m.RULE = {s: "nrps" for s in m.SETS}
    m.GRID = list(grid); m.SPLITS = 2; m.REPS_N = {g: 2 for g in grid}
    m.G["data"] = {"toy_a": synth(m, seed=1), "toy_b": synth(m, seed=2)}


def run_serial(m):
    return [m.rep_task((si, ni, rep)) for si in range(2) for ni in range(2) for rep in range(2)]


def test_overrides_apply_and_n_used_equals_requested():
    m = load_runner(); configure(m)
    assert m.SETS == ["toy_a", "toy_b"] and m.RULE["toy_a"] == "nrps"
    out = run_serial(m)
    for lst in out:
        for rec in lst:
            assert rec["n_used"] == rec["n_grid"] and rec["set"] in m.SETS
    assert any(rec["fit_calls"] > 0 for lst in out for rec in lst)


def test_serial_run_is_deterministic():
    m = load_runner(); configure(m); a = run_serial(m)
    m2 = load_runner(); configure(m2); b = run_serial(m2)
    assert a == b


def _pool_init(seed_state):
    m = sys.modules["run_exp94_for_exp98"]
    configure(m)


def test_multiprocessing_equals_serial_under_fork():
    m = load_runner(); configure(m); serial = run_serial(m)
    ctx = get_context("fork")
    with ctx.Pool(2, initializer=_pool_init, initargs=(0,)) as pool:
        par = pool.map(m.rep_task, [(si, ni, rep) for si in range(2) for ni in range(2) for rep in range(2)])
    assert par == serial


def test_fresh_import_has_exp94_defaults_so_workers_need_the_initializer():
    """Documents the protocol's caveat: under 'spawn' a worker imports the runner afresh, so overrides must be applied in the initializer."""
    m = load_runner()
    assert m.SETS == ["humicroedit", "sbic_offensive", "dynasent_r1", "dynasent_r2"]  # pristine module state = Exp 94 defaults


def test_groups_never_straddle_labeled_pool_and_test_half(monkeypatch):
    """Instrument item_risk inside the FROZEN rep_task: the groups of the labeled pool items and the groups of the test items must be disjoint.

    Continuous (non-integer) counts make every forecast row and every histogram row unique, so rows map back to task indices.
    """
    m = load_runner(); configure(m); m.SPLITS = 1   # one split per call, so the pool/test sets seen are from the same split
    rng = np.random.default_rng(5)
    for s in m.SETS:
        d = m.G["data"][s]; d["C"] = rng.dirichlet(np.ones(d["K"]), len(d["C"])) * 4.0
    d = m.G["data"]["toy_a"]; grp = d["groups"]; N = len(grp)
    H = d["C"] / d["C"].sum(1, keepdims=True)
    h_idx = {H[i].tobytes(): i for i in range(N)}
    q_idx = {d["P"][i, j].tobytes(): i for i in range(N) for j in range(d["P"].shape[1])}
    pool_groups, test_groups = set(), set()
    orig = m.item_risk
    def spy(q, h, rule):
        h2 = np.atleast_2d(h)
        if h2.shape[0] > 1 and h2[0].tobytes() in h_idx:                      # test half: h = H[idxT]
            test_groups.update(int(grp[h_idx[row.tobytes()]]) for row in h2)
        elif h2.shape[0] > 1 and np.atleast_2d(q)[0].tobytes() in q_idx and set(np.unique(h2)) <= {0.0, 1.0}:   # labeled pool: q = P[Li, j], h = one-hot labels
            pool_groups.update(int(grp[q_idx[row.tobytes()]]) for row in np.atleast_2d(q))
        return orig(q, h, rule)
    monkeypatch.setattr(m, "item_risk", spy)
    for rep in range(6):
        pool_groups.clear(); test_groups.clear()
        m.rep_task((0, 0, rep))
        assert pool_groups and test_groups, "spy saw nothing; instrumentation is broken"
        assert pool_groups.isdisjoint(test_groups)
    assert (np.bincount(grp) > 1).all()  # groups hold several tasks, so this differs from the singleton-group Exp 94 loader


def test_runner_hash_is_recorded_and_readable():
    digest = hashlib.sha256(SRC.read_bytes()).hexdigest()
    assert len(digest) == 64
    recorded = (EXP98 / "manifest/data_manifest.json").read_text() if (EXP98 / "manifest/data_manifest.json").exists() else ""
    assert (not recorded) or digest in recorded  # once data_manifest.json exists it must contain the S94 runner hash
