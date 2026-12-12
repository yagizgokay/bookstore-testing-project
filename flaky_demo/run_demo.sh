#!/bin/sh
# Run demo_before.py and demo_after.py 10 times each with seeds 1..10 and
# record test order + outcome. Usage (from bookstore_project/):
#   sh flaky_demo/run_demo.sh [python]
cd "$(dirname "$0")/.." || exit 1
PY=${1:-.venv/bin/python}
OUT=evidence/flaky
mkdir -p $OUT
for v in before after; do
  f=$OUT/runs_$v.txt
  echo "# $(date '+%Y-%m-%d %H:%M %Z') | flaky_demo/demo_$v.py | 10 runs, FLAKY_SEED=1..10" > $f
  for s in 1 2 3 4 5 6 7 8 9 10; do
    res=$(FLAKY_SEED=$s $PY -m pytest flaky_demo/demo_$v.py -v -p no:cacheprovider 2>&1)
    order=$(echo "$res" | grep -oE '::test_[a-z_]+ (PASSED|FAILED)' | sed 's/^:://' | tr '\n' ';')
    summary=$(echo "$res" | tail -1 | tr -d '=' | sed 's/^ *//;s/ *$//')
    echo "run $s (seed $s): $summary | $order" >> $f
  done
  cat $f
done
