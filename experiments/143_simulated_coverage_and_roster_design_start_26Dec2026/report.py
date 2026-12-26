"""Render all prespecified design cases from the simulated counts."""
from pathlib import Path
import json
j=json.loads(Path(__file__).with_name('simulation.json').read_bytes())
def freq(d):
    lo,hi=d['mc95']
    return f"{100*d['value']:.2f} [{100*lo:.2f}, {100*hi:.2f}]"
print("""# Simulated coverage and roster design, 12-26-2026

**Status** Complete · [Dated document](https://docs.google.com/document/d/14yp9AFjen82V4WVoXqbPdPKo5i_4YB9FUvWEQANpc7o/edit)

**Last updated** 12-26-2026 12:57 CST

**TLDR** These examples illustrate why the nominal coverage of a test-only interval and the value of six new rosters depend on the design. No human-data estimate follows from the simulation.

| Phase | Evidence |
|---|---|
| Protocol | [21f6889](PROTOCOL.md) before execution |
| Simulation | Two byte-identical runs, [all counts](simulation.json) |
| Independent check | [Verified](verification.txt) all 33 scenarios including interval widths and counts |

## Simulated loss differences on a fixed split

Values are percentages [95% Wilson Monte Carlo intervals] over 2,000 simulated studies in each row. The nominal 95% percentile interval for a mean uses 1,999 resamples per study. The target is either zero across studies or the mean for the realized validation draw. The model adds a common validation effect with standard deviation 0.5 points in the validation rows. In the pairs rows, each adjacent pair shares a random effect with standard deviation one point. All groups have independent Gaussian noise with standard deviation one point.

| Groups | Scenario | Unit resampled | Coverage of zero | Coverage given validation | Mean width (points) |
|---:|---|---|---:|---:|---:|""")
for r in j['split']:
    for key,unit in [('ordinary','Group'),('intact','Intact pair')]:
        if key not in r:continue
        x=r[key]
        print(f"| {r['groups']} | {r['scenario']} | {unit} | {freq(x['population'])} | {freq(x['conditional'])} | {x['width']:.3f} |")
print("""
With a shared validation effect, larger test sets gave tighter intervals around the realized validation choice. Their coverage of the across-study target fell. Treating a pair of groups as one unit helped in the paired cases, with limited improvement at five pairs. These simulations do not supply a correction for the actual panels.

## Crossing new rosters with new tasks

Each simulated cell is the correlation-selected loss minus the proper-score-selected loss in points, positive favoring proper selection. The roster effect has the listed standard deviation (SD) and is shared over tasks. Task effects have SD 2 and are shared across rosters. Cell noise has SD 3. All components are independent centered Gaussian draws. Each row uses 5,000 studies for calibration and 5,000 further studies for evaluation. Each design is paired across effect sizes and methods. Percentages include 95% Wilson Monte Carlo intervals.

The calibrated interval uses the simulated distribution of the mean under that exact design. This is an illustration with known settings. The naive Student interval treats cells as independent. Coverage targets 95%. The last three columns show how often the lower endpoint exceeded a one-point margin at the listed true gain. At one point this is a false positive. At two and four it measures detection in that scenario, for one comparator only.

| Rosters | Tasks | Roster SD | Method | Coverage (%) | Median width | Gain 1 (%) | Gain 2 (%) | Gain 4 (%) |
|---:|---:|---:|---|---:|---:|---:|---:|---:|""")
for r in j['grid']:
    for method in ['calibrated','naive']:
        v=r['methods'][method]
        print(f"| {r['rosters']} | {r['tasks']} | {r['roster_sd']} | {method} | {freq(v['coverage'])} | {v['median_width']:.2f} | "+' | '.join(freq(v['power'][k]) for k in ['1','2','4'])+' |')
print("""
The historical rosters cannot identify the new-roster variance used here. A fixed number of new rosters is a design proposal. To justify a power statement, obtain external pilot estimates for this target and account for the number of planned comparisons. See the [reading guide](HOW_TO_READ_RESULTS.md) for scope.

**TLDR-end:** [Selection study design] Calibration only describes the stated simulated settings. Shared task and roster effects can make independent-cell intervals misleading.""")
