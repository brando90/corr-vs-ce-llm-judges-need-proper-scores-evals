"""Independent numerical replay of Experiment 143, Part 2 only.

Run python3 -B verify_grid.py beside simulation.json. No input from Part 1
or the generating program is needed. This checker never writes files.
"""
from itertools import product
import json
import math
from pathlib import Path
from statistics import NormalDist, fmean, median, stdev

import numpy as np
from scipy.special import stdtrit

SEED = 202612260143
N = 5000
EFFECTS = (1, 2, 4)
DESIGNS = tuple(product((2, 6, 12, 24), (2, 8, 16), (1, 4)))
TOL = 2e-12


def check(ok, where):
    if not ok:
        raise ValueError("Grid verification failed at " + where)


def close(actual, expected, where):
    check(not isinstance(actual, bool) and math.isfinite(actual) and
          math.isclose(actual, expected, rel_tol=TOL, abs_tol=TOL),
          f"{where}: observed {actual}, expected {expected}")


def unique_keys(pairs):
    values = dict(pairs)
    check(len(values) == len(pairs), "duplicate key in JSON")
    return values


def percentile95_abs(x):
    ordered = sorted(abs(float(v)) for v in x)
    index = (len(ordered)-1)*.95
    lo = math.floor(index)
    return ordered[lo] + (index-lo)*(ordered[math.ceil(index)]-ordered[lo])


def wilson(count, n):
    # Solve the quadratic for the endpoints of the binomial score interval.
    z2 = NormalDist().inv_cdf(.975)**2
    a, b, c = n+z2, -(2*count+z2), count*count/n
    delta = math.sqrt(max(0., b*b-4*a*c))
    return (-b-delta)/(2*a), (-b+delta)/(2*a)


def effects(gen, r, t, sd, n):
    roster = sd*gen.standard_normal((n, r, 1))
    task = 2*gen.standard_normal((n, 1, t))
    cell = 3*gen.standard_normal((n, r, t))
    return roster, task, cell


def decompose(roster, task, cell):
    """Compute the grand mean and naive standard error without forming a study table."""
    n, r, t = cell.shape
    row_mean = cell.mean(axis=2, keepdims=True)
    col_mean = cell.mean(axis=1, keepdims=True)
    overall = row_mean.mean(axis=1, keepdims=True)
    grand = (roster.mean(axis=1, keepdims=True)+task.mean(axis=2, keepdims=True)+overall).reshape(n)
    row = roster+row_mean
    col = task+col_mean
    row -= row.mean(axis=1, keepdims=True)
    col -= col.mean(axis=2, keepdims=True)
    residual = cell-row_mean-col_mean+overall
    ss = (t*np.einsum("ijk,ijk->i", row, row) + r*np.einsum("ijk,ijk->i", col, col)
          + np.einsum("ijk,ijk->i", residual, residual))
    return grand, np.sqrt(ss/((r*t-1)*r*t))


def direct_spots(parts, grand, stderr, where):
    """Independent scalar replay includes first, interior and last generated studies."""
    roster, task, cell = parts
    n, r, t = cell.shape
    spots = sorted({0, 1, n//7, n//2, n-1})
    for k in spots:
        entries = [float(roster[k, i, 0])+float(task[k, 0, j])+float(cell[k, i, j])
                   for i in range(r) for j in range(t)]
        close(grand[k], fmean(entries), f"{where} study {k} mean")
        close(stderr[k], stdev(entries)/math.sqrt(r*t), f"{where} study {k} standard error")
    return len(spots)


def check_fraction(record, count, where):
    check(type(record["count"]) is int and record["count"] == count,
          f"{where} count, observed {record['count']}, expected {count}")
    check(type(record["n"]) is int and record["n"] == N, where+" denominator")
    close(record["value"], count/N, where+" fraction")
    bounds = record["mc95"]
    check(isinstance(bounds, list) and len(bounds) == 2, where+" Wilson shape")
    for i, expected in enumerate(wilson(count, N)):
        close(bounds[i], expected, where+f" mc95[{i}]")


def verify_design(row, design, stream):
    r, t, sd = design
    where = f"r={r}, tasks={t}, roster_sd={sd}"
    check((row["rosters"], row["tasks"], row["roster_sd"]) == design, where+" row order")
    check(set(row["methods"]) == {"calibrated", "naive"}, where+" methods")
    # The first nine children are the Part 1 scenarios. Address this child directly.
    child = np.random.SeedSequence(SEED, spawn_key=(stream,))
    gen = np.random.Generator(np.random.PCG64(child))
    calibration = effects(gen, r, t, sd, N)
    grand, se = decompose(*calibration)
    spots = direct_spots(calibration, grand, se, where+" calibration")
    width = percentile95_abs(grand)
    del calibration
    sample = effects(gen, r, t, sd, N)
    grand, se = decompose(*sample)
    spots += direct_spots(sample, grand, se, where+" evaluation")
    del sample
    critical = float(stdtrit(r*t-1, .975))
    for name, half in (("calibrated", np.full(N, width)), ("naive", se*critical)):
        entry = row["methods"][name]
        label = where+" "+name
        close(entry["median_width"], 2*median(half.tolist()), label+" median total width")
        check(set(entry["power"]) == {str(e) for e in EFFECTS}, label+" effect grid")
        count = sum(-h <= x <= h for x, h in zip(grand.tolist(), half.tolist()))
        check_fraction(entry["coverage"], count, label+" coverage")
        lower = grand-half
        for effect in EFFECTS:
            # Strict exceedance. Effect 1 measures a false positive at the margin.
            count = sum(x > 1-effect for x in lower.tolist())
            check_fraction(entry["power"][str(effect)], count, label+f" effect {effect}")
    return spots


def main():
    result = json.loads(Path(__file__).with_name("simulation.json").read_bytes(), object_pairs_hook=unique_keys)
    rows = result["grid"]
    check(isinstance(rows, list) and len(rows) == len(DESIGNS), "expected exactly 24 scenarios")
    spots = sum(verify_design(row, design, index) for index, (row, design)
                in enumerate(zip(rows, DESIGNS), start=9))
    print(f"PASS: {len(rows)} designs, {len(rows)*8} exact counts with rates and Wilson intervals, "
          f"{len(rows)*2} median widths and {spots} scalar study checks (tolerance {TOL:g}).")


if __name__ == "__main__":
    main()
