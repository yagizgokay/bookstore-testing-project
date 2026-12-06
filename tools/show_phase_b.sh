#!/bin/sh
# Print the recorded Phase B terminal outputs (evidence/phase_b, evidence/mutation).
cd "$(dirname "$0")/.." || exit 1
E=evidence/phase_b
h() { printf '\n\033[1;36m==================== %s ====================\033[0m\n' "$1"; }

h "1) Expanded suite on ORIGINAL code (before fixes)"
head -1 $E/expanded_suite_on_original.txt
sed -n '/short test summary/,$p' $E/expanded_suite_on_original.txt

for d in D-01 D-02 D-03; do
  h "2) After fix $d"
  head -1 $E/after_fix_$d.txt
  grep '^FAILED' $E/after_fix_$d.txt
  tail -1 $E/after_fix_$d.txt
done

for f in coverage_expanded_on_original coverage_starter_on_corrected coverage_expanded_on_corrected; do
  h "3) Coverage: $f"
  head -1 $E/$f.txt
  sed -n '/^Name/,/^TOTAL/p' $E/$f.txt
done

for s in starter expanded; do
  h "4) Mutation: $s suite"
  sed -n '3,7p' evidence/mutation/round1_$s.md
done
