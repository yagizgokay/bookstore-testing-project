#!/bin/sh
# Full end-to-end re-run in a fresh clone (with .venv installed from requirements.txt).
# Usage: git clone <repo> X && cd X && python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt && sh tools/verify_all.sh "$PWD"
R=$1; cd "$R" || exit 1
PY="$R/.venv/bin/python"
COV='--cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml'
h() { printf '\n######## %s\n' "$1"; }
cov_counts() { grep -o '\(lines\|branches\)-\(valid\|covered\)="[0-9]*"' coverage.xml | head -4 | tr '\n' ' '; echo; }
at() { # run a command at a given commit in a temporary worktree
  ref=$1; shift; W=$(mktemp -d); git worktree add -q --detach "$W" "$ref"; (cd "$W" && "$@"); git worktree remove --force "$W"; }

echo "# fresh clone verification $(date '+%Y-%m-%d %H:%M %Z') | HEAD $(git rev-parse --short HEAD) | $($PY --version)"

h "SETUP: starter tests and workflow untouched since baseline?"
git diff --stat baseline HEAD -- tests/test_starter.py .github/workflows/tests.yml; echo "(empty above = unchanged)"
git ls-files .github

h "BASELINE (tag baseline): pytest -v"
at baseline $PY -m pytest -v -p no:cacheprovider 2>&1 | tail -1
h "BASELINE: coverage (exact brief command)"
at baseline sh -c "$PY -m pytest $COV -p no:cacheprovider 2>&1 | sed -n '/^Name/,/^TOTAL/p'; grep -oE '(lines|branches)-(valid|covered)=.[0-9]+.' coverage.xml | head -4 | tr '\n' ' '; echo"

h "PHASE B: example suite (Phase A commit 3434073 tests) on ORIGINAL code"
W=$(mktemp -d); git worktree add -q --detach "$W" baseline
git show 3434073:tests/test_pricing.py > "$W/tests/test_pricing.py"; git show 3434073:tests/test_orders.py > "$W/tests/test_orders.py"
(cd "$W" && $PY -m pytest -q -rf -p no:cacheprovider 2>&1 | grep -E '^FAILED|passed|failed')
h "PHASE B: expanded example suite coverage on ORIGINAL code"
(cd "$W" && $PY -m pytest $COV -q -p no:cacheprovider 2>&1 | grep TOTAL; grep -o '\(lines\|branches\)-\(valid\|covered\)="[0-9]*"' coverage.xml | head -4 | tr '\n' ' '; echo)
h "PROPERTY tests on ORIGINAL code"
cp tests/test_properties.py "$W/tests/"
(cd "$W" && $PY -m pytest tests/test_properties.py -q -rf -p no:cacheprovider 2>&1 | grep -E '^FAILED|passed|failed')
git worktree remove --force "$W"

for c in 5757a17 94c85c1 2b730e2; do
  h "PHASE B: after fix commit $c ($(git log -1 --format=%s $c | cut -c1-40))"
  at $c sh -c "$PY -m pytest -q -rf -p no:cacheprovider 2>&1 | grep -E '^FAILED|passed|failed'"
done

h "MUTANT SAFETY: implementation at HEAD == corrected (2b730e2)?"
git diff --stat 2b730e2 HEAD -- bookstore; echo "(empty above = identical, no active mutant committed)"

h "HEAD: full suite (exact brief coverage command)"
$PY -m pytest $COV -p no:cacheprovider 2>&1 | sed -n '/^Name/,/^TOTAL/p;/passed\|failed/p'
grep -o '\(lines\|branches\)-\(valid\|covered\)="[0-9]*"' coverage.xml | head -4 | tr '\n' ' '; echo
h "HEAD: starter suite coverage on corrected code"
$PY -m pytest tests/test_starter.py $COV -q -p no:cacheprovider 2>&1 | grep -E 'TOTAL|passed'
grep -o '\(lines\|branches\)-\(valid\|covered\)="[0-9]*"' coverage.xml | head -4 | tr '\n' ' '; echo
h "HEAD: test counts per file"
for f in tests/*.py; do echo "$f $($PY -m pytest --collect-only -q $f 2>/dev/null | grep -c '::')"; done
echo "default collection: $($PY -m pytest --collect-only -q 2>/dev/null | tail -1)"

h "MUTATION: re-run all suites (labels verify_*)"
for s in starter examples properties expanded; do $PY tools/mutation/run_mutation.py --suite $s --label verify_$s | tail -1 | sed "s/^/$s: /"; done
h "MUTATION: compare per-mutant outcome + killing tests with recorded evidence"
$PY - <<'EOF'
import json
pairs=[('round1_starter','verify_starter'),('round2_examples','verify_examples'),('round2_properties','verify_properties'),('round2_expanded','verify_expanded')]
for old,new in pairs:
    a=json.load(open(f'evidence/mutation/{old}.json'))['results']; b=json.load(open(f'evidence/mutation/{new}.json'))['results']
    diffs=[(x['id'],x['status'],y['status']) for x,y in zip(a,b) if x['status']!=y['status'] or x['killing_tests']!=y['killing_tests']]
    print(f'{old} vs {new}: {len(a)} mutants, differences: {diffs or "none"}')
EOF
rm -f evidence/mutation/verify_*

h "PROPERTY: 10x repeat on corrected code"
for i in 1 2 3 4 5 6 7 8 9 10; do $PY -m pytest tests/test_properties.py -q -p no:cacheprovider 2>&1 | tail -1; done | sort | uniq -c

h "FLAKY demo: 10 seeded runs before/after"
sh flaky_demo/run_demo.sh $PY > /dev/null
for v in before after; do echo "$v: $(grep -c ' 3 passed' evidence/flaky/runs_$v.txt)/10 runs fully passed"; done
for v in before after; do norm() { grep '^run' | sed 's/ in [0-9.]*s//'; }; if git show HEAD:evidence/flaky/runs_$v.txt | norm | diff -q - "$(echo evidence/flaky/runs_$v.txt)" >/dev/null 2>&1; then :; fi; git show HEAD:evidence/flaky/runs_$v.txt | norm > /tmp/_a_$$; norm < evidence/flaky/runs_$v.txt > /tmp/_b_$$; if diff -q /tmp/_a_$$ /tmp/_b_$$ >/dev/null; then echo "$v: per-seed order+outcome identical to recorded evidence"; else echo "$v: DIFFERS from recorded"; diff /tmp/_a_$$ /tmp/_b_$$; fi; rm -f /tmp/_a_$$ /tmp/_b_$$; done
git checkout -q -- evidence/flaky
