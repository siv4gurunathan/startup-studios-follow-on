#!/bin/sh
# =============================================================================
# Reproduce every dataset and table of the project, top to bottom, from the raw
# files. Writes everything into a NEW folder (output/rerun_<date>) so the
# original outputs are never overwritten.
#
# Raw inputs (never modified):
#   data/raw/formd/*.zip            SEC Form D data sets 2012-2025
#   data/raw/yc/yc_all.json         Y Combinator directory (yc-oss)
#   data/studio_portfolios.csv      hand-collected studio portfolios
#   data/studio_people.csv          studio team names (matching only)
# =============================================================================
set -e
cd "$(dirname "$0")"
OUT="output/rerun_$(date +%Y-%m-%d)"
mkdir -p "$OUT/yc" "$OUT/master" "$OUT/v2"
PY="python3 -I"

echo "== 1. Match studio portfolios to Form D";   $PY scripts/match_test.py data/studio_portfolios.csv data/raw/formd "$OUT"
echo "== 2. Classify built/invested, count raises"; $PY scripts/outcome_check.py "$OUT/match_results.csv" data/raw/formd data/studio_people.csv
echo "== 3. Filter YC directory";                  $PY scripts/yc_filter.py data/raw/yc/yc_all.json "$OUT/yc_us_2012_2023.csv"
echo "== 4. Match YC companies to Form D";          $PY scripts/match_test.py "$OUT/yc_us_2012_2023.csv" data/raw/formd "$OUT/yc"
echo "== 5. Build master dataset (3 groups)";       $PY scripts/build_master.py data/raw/formd "$OUT/outcome_check.csv" "$OUT/yc/match_results.csv" "$OUT/master"
echo "== 6. Build analysis sample v2 (plan v1)";    $PY scripts/build_v2.py "$OUT/master/master_dataset.csv" "$OUT/v2"
echo "== 7. Descriptive statistics";                $PY scripts/descriptives_v2.py "$OUT/v2/analysis_sample_v2.csv" "$OUT/v2"
echo "== 8. Univariate tests";                      $PY scripts/univariate_v2.py "$OUT/v2/analysis_sample_v2.csv" "$OUT/v2"
echo "== 9. Correlations and VIF";                  $PY scripts/correlations_v2.py "$OUT/v2/analysis_sample_v2.csv" "$OUT/v2"
echo "== 10. Main logit (H1, H2)";                  $PY scripts/main_logit_v2.py "$OUT/v2/analysis_sample_v2.csv" "$OUT/v2"
echo "== 11. Robustness checks";                    $PY scripts/robustness_v2.py "$OUT/v2/analysis_sample_v2.csv" "$OUT/v2"
echo "All outputs written to $OUT"
