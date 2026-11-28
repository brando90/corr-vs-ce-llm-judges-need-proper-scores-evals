#!/bin/bash
# Recompile the Lean files cited by the paper and docs, 28 Nov 2026, from the committed sources at HEAD.
# Uses the Lean 4.36.0 toolchain (elan) and the Mathlib v4.36.0 build (rev fc4f59e5...) already present in /tmp/leanproj; nothing is rebuilt there.
export PATH=/root/.elan/bin:$PATH
R=/home/claude/judges-dont-need-psychometrics-or-corr
W=/tmp/lean_compile_28Nov2026
PK=/tmp/leanproj/.lake/packages
LP=""
for p in Cli batteries Qq aesop proofwidgets importGraph LeanSearchClient plausible mathlib; do LP="$LP:$PK/$p/.lake/build/lib/lean"; done
LP=${LP#:}
mkdir -p $W/out $W/p2/build/Point2 $W/ps/build/ProperScoring
: > $W/summary.txt
{ echo "date $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "lean $(lean --version | head -1)"; echo "head $(git -C $R rev-parse --short HEAD)"; echo "mathlib $(grep -B1 -A8 '"name": "mathlib"' /tmp/leanproj/lake-manifest.json | grep '"rev"' | tr -d ' ,')"; } >> $W/summary.txt
run() { name=$1; shift; s=$(date +%s); timeout 1800 "$@" > $W/out/$name.txt 2>&1; rc=$?; e=$(date +%s); echo "$name rc=$rc secs=$((e-s)) outlines=$(wc -l < $W/out/$name.txt)" >> $W/summary.txt; }
L() { env LEAN_PATH=$LP lean "$@"; }

# 1. core-Lean files (no Mathlib)
for f in paper_latex_and_notes/AAAI_2027_EvalAIScientists_JudgesKL/checks/HalfBrierRps.lean \
         docs/notes/point1_support_27Nov2026/Point1Checks.lean \
         docs/notes/point2_support_27Nov2026/Point2WorkedExamples.lean \
         experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/BrierCorr.lean \
         experiments/36_sanmi_distributional_pitch_anti_proper_corr_start_26Nov2026/SanmiPitch.lean; do
  run "$(basename $f .lean)" env LEAN_PATH=$LP lean $R/$f
done

# 2. single-file Mathlib files
run PlanClaims env LEAN_PATH=$LP lean $R/experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/gemini_plan_claims_audit_11-26-2026/PlanClaims.lean
run UncertaintyTerm env LEAN_PATH=$LP lean $R/experiments/53_exp41_heads_as_skill_scores_with_item_bootstrap_cis_start_27Nov2026/lean/UncertaintyTerm.lean

# 3. Point2 project (Mathlib v4.36.0), modules in dependency order
rm -rf $W/p2/src && mkdir -p $W/p2/src && cp -r $R/docs/notes/point2_support_27Nov2026/lean/Point2 $R/docs/notes/point2_support_27Nov2026/lean/Point2.lean $R/docs/notes/point2_support_27Nov2026/lean/Axioms.lean $W/p2/src/
cd $W/p2/src
LPP="$LP:$W/p2/build"
for m in Moments Encodings SampledReadout Murphy Ranks; do
  run p2_$m env LEAN_PATH=$LPP lean -R . -o $W/p2/build/Point2/$m.olean -i $W/p2/build/Point2/$m.ilean Point2/$m.lean
done
run p2_root env LEAN_PATH=$LPP lean -R . -o $W/p2/build/Point2.olean -i $W/p2/build/Point2.ilean Point2.lean
run p2_axioms env LEAN_PATH=$LPP lean -R . Axioms.lean

# 4. ProperScoring project (repo copy; leanproj's own build dir is left out of the search path)
rm -rf $W/ps/src && mkdir -p $W/ps/src && cp -r $R/experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/ProperScoring $R/experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/ProperScoring.lean $R/experiments/35_brier_vs_corr_math_l2_pearson_lean_start_26Nov2026/extended_checks_11-26-2026/lean/Axioms.lean $W/ps/src/
cd $W/ps/src
LPS="$LP:$W/ps/build"
for m in Basic Counterexamples; do
  run ps_$m env LEAN_PATH=$LPS lean -R . -o $W/ps/build/ProperScoring/$m.olean -i $W/ps/build/ProperScoring/$m.ilean ProperScoring/$m.lean
done
run ps_root env LEAN_PATH=$LPS lean -R . -o $W/ps/build/ProperScoring.olean -i $W/ps/build/ProperScoring.ilean ProperScoring.lean
run ps_axioms env LEAN_PATH=$LPS lean -R . Axioms.lean

# 5. other cited single files (best effort)
cd $R
for f in experiments/35_*/extended_checks_11-26-2026/claims_audit_11-26-2026/AuditClaims.lean \
         experiments/35_*/extended_checks_11-26-2026/brier_proper_6437_style_11-26-2026/Brier6437.lean \
         experiments/35_*/extended_checks_11-26-2026/squared_difference_vs_distribution_11-26-2026/MeanMatching.lean \
         experiments/37_*/CorrFirstMomentCCA.lean \
         experiments/38_*/CkaOpd.lean \
         experiments/39_*/checks/lean/VDelta.lean \
         experiments/41_*/lean/AllocationAndClosedForms.lean \
         experiments/41_*/lean/E40_theorems.lean \
         experiments/40_*/theory/GTheory.lean \
         experiments/42_*/theory/SimPop.lean \
         experiments/18_*/math/CEvsCorr.lean \
         experiments/18_*/conditional_shape_and_rating_budget/scripts/PearsonLoss.lean; do
  run "x_$(basename $f .lean)" env LEAN_PATH=$LP lean $R/$f
done
echo "ALL_DONE $(date -u +%H:%M:%SZ)" >> $W/summary.txt
