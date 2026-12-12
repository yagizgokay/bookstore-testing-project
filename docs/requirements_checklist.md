# Brief Requirements Checklist (end-to-end re-verification)

Re-verified on 2026-11-30 from a **fresh clone** of the GitHub repository, in a new virtual environment installed only from `requirements.txt` (Python 3.12.6). Every phase was re-run from scratch.

- Log: `evidence/verification/full_rerun_fresh_clone.txt`
- Script: `tools/verify_all.sh`

All re-run results matched the recorded evidence exactly. That includes, for every mutant in all four mutation runs, the outcome and the list of killing tests, and for each flaky-demo seed, the execution order and the outcome.

✅ = done and verified · ⏳ = still to do (final submission)

## §2 Setup and baseline

| Requirement | Status | Evidence |
|---|---|---|
| Python 3.12, install `requirements.txt`, run `pytest -v` and coverage | ✅ | `evidence/baseline/`; re-run: 2 passed; statements 30/50, branches 11/26 |
| GitHub repo (private) and original code in the initial commit, including `.github` | ✅ | commit `71abd17`, tag `baseline`; `.github/workflows/tests.yml` tracked; repo private |
| Baseline recorded without changing the starter tests or implementation | ✅ | `git diff baseline HEAD -- tests/test_starter.py .github/workflows/tests.yml` is empty |

## §5 Phase A: test design

| Requirement | Status | Evidence |
|---|---|---|
| EP and BVA for pricing, quantities and stock, with valid and invalid inputs | ✅ | `docs/test_design.md` §2 |
| Complete and reduced decision tables for discount and shipping **separately**, each with a threshold condition and two booleans; negative subtotals handled separately; don't-care symbols; reductions justified | ✅ | `docs/test_design.md` §3.1–3.4 |
| State-transition table including invalid transitions | ✅ | `docs/test_design.md` §4 (13 rows) |
| pytest tests derived from the designs; meaningful assertions; `pytest.raises`; independent fixtures or fresh objects | ✅ | `tests/test_pricing.py` (65), `tests/test_orders.py` (28), function-scoped `shop` fixture |
| Each test mapped to its requirement | ✅ | `docs/traceability.md`; requirement IDs in test names and ids |

## §6 Phase B: test effectiveness

| Requirement | Status | Evidence |
|---|---|---|
| Expanded tests run on the original code, with **all failures recorded before fixing** | ✅ | `evidence/phase_b/expanded_suite_on_original.txt`: 5 failed, 90 passed (re-run identical) |
| Defect report for each defect: requirement, reproducing test, expected, actual, correction | ✅ | `docs/defect_reports.md` (D-01..D-03) |
| Each fix in a **separate commit**; baseline still accessible | ✅ | `8b214a4`, `38a0079`, `d2498db`; tag `baseline`. Re-run after each fix: 2 failed → 1 failed → 0 failed |
| No requirement changed and no assertion weakened | ✅ | `git diff 91d3353 HEAD -- tests/test_pricing.py tests/test_orders.py tests/test_starter.py` is empty: the tests were never edited after Phase A |
| Statement and branch coverage before and after extending, calculated **separately**; combined column explained | ✅ | `docs/coverage_and_mutation.md` §1: starter 60.0% / 42.3% (combined 54%); expanded 100% / 100% (from `coverage.xml` counts) |
| Missed statements and branches identified, targeted tests added, remaining gaps explained | ✅ | `docs/coverage_and_mutation.md` §1 table; no gaps remain |
| The exact command from the brief run on one line | ✅ | used in the re-run |
| Mutation baseline is the corrected code with a passing suite | ✅ | the runner checks the baseline passes first; `bookstore/` at HEAD is identical to `d2498db` |
| At least 8 distinct single-change mutants using relational, arithmetic, Boolean and constant operators | ✅ | 27 mutants: ROR, AOR, LCR, CRP (`tools/mutation/mutants.json`) |
| One mutant at a time, baseline restored after each run, no active mutant committed | ✅ | each mutant runs in a temporary copy; `git diff d2498db HEAD -- bookstore` is empty |
| For each mutant: ID, file and line, original and modified expression, outcome, classification | ✅ | `evidence/mutation/*.md` and `*.json` |
| Starter and expanded suites compared on the same mutants with the same baseline; killing tests recorded | ✅ | `round1_starter` / `round1_expanded` / `round2_*`; killing tests listed in the JSON |
| Score = killed / (killed + non-equivalent survived); equivalent, invalid and timeout counted separately; survivors not assumed equivalent | ✅ | starter 8.0% (2/25), expanded 100% (25/25); 1 equivalent (M14, justified), 1 invalid (M21), 0 timeout |
| Additional tests for surviving mutants, and the experiment repeated | ✅ with a caveat | Round 1: the 23 starter survivors are all killed by the Phase A tests. Round 2 was repeated with the added property-based tests. The expanded suite had **no** surviving non-equivalent mutants, so no further mutant-driven tests were needed. This is stated openly in the report. |
| Explanation of how coverage and mutation score differ | ✅ | `docs/coverage_and_mutation.md` §2 |

## Instructor addition: property-based testing

| Requirement | Status | Evidence |
|---|---|---|
| Property-based tests | ✅ | `tests/test_properties.py` (13 tests, Hypothesis), `docs/property_based_testing.md`; they find all 3 original defects; mutation score 100%; 10 repeats, all passed |

## §7 Phase C: CI and reliability

| Requirement | Status | Evidence |
|---|---|---|
| Corrected application and tests pushed | ✅ | `main`, Phase C commit `7bcceb2` |
| Workflow inspected: trigger, runner, Python version, installation, tests, coverage, artifact upload | ✅ | `docs/ci_and_flaky.md` §1 |
| Successful CI run recorded | ✅ | run 46374351863 (108 passed), log in `evidence/ci/` |
| Temporary fault pushed and logs inspected | ✅ | run 46374913789 (6 failed), log and analysis in `docs/ci_and_flaky.md` §2 |
| Correct code restored and the next run recorded | ✅ | run 46375009133 (108 passed); restored code is byte-identical |
| Evidence of all three runs kept | ✅ | logs, `runs_summary.json` and coverage artifacts (still available) |
| Separate flaky or order-dependent demo, cause explained, repaired by isolation | ✅ | `flaky_demo/`, `docs/ci_and_flaky.md` §3 |
| At least 10 runs before and after the repair, outcomes recorded | ✅ | before: 2/10 fully pass; after: 10/10 (`evidence/flaky/`, re-run identical) |
| No intentionally unstable tests in the final suite | ✅ | `pytest.ini` `testpaths = tests`: CI and a plain run collect only the 108 real tests |

## §8 Final submission

| Requirement | Status | Note |
|---|---|---|
| ZIP with the final app, all tests, `requirements.txt`, README and the workflow; no venv, caches or credentials | ⏳ | Nothing unwanted is tracked in git (checked). The ZIP will be built from a clean `git archive`. |
| README with instructions for running the final tests | ✅ | `README.md` updated in `9b25c91`. Every command in it was executed: sections 2–6 locally, and section 7 (`tools/verify_all.sh`) in a new fresh clone, with all results matching. |
| English report (PDF or DOCX): names, student IDs, repository link, contribution statement, designs, traceability, defects, coverage, mutation table, CI evidence, flaky study | ⏳ | All content exists in `docs/`. **Needed from the students:** names, student IDs, team members and the contribution statement. |
| Supporting evidence: terminal outputs, coverage reports, CI screenshots **or** run links, mutation log | ✅ / ⏳ | Outputs, coverage reports, run links and the mutation log are all present. CI screenshots are optional, since the brief says "or run links", but are recommended for the report. |
| Conclusion: most effective tests, whether coverage guaranteed fault detection, how CI helped, limitations | ⏳ | The material is in `docs/coverage_and_mutation.md` and `docs/ci_and_flaky.md`; the conclusion is written in the report. |
| All numbers from our own experiments | ✅ | Every number in `docs/` was re-produced in the fresh-clone re-run |

## Observations noticed during re-verification

1. The initial push created **two** successful CI runs for the initial commit (46370164841 and 46370166457). The likely cause is that the branch and the `baseline` tag were pushed separately, each as a `push` event. This is harmless, and it is mentioned so that the run list is not confusing.
2. The git history contains the TEMP fault commit `a982cf9` and its revert. This is intentional, because the brief requires the fault to be pushed. The final application code does not contain the fault.
3. Run 46370962950 (Phase A commit) is red **by design**: the expanded tests were pushed before the defects were fixed. It can be shown as extra evidence of "failures recorded before fixing".
4. `tools/mutation/mutants.json` has an uncommitted one-character whitespace change (a leading space on line 1). The JSON is still valid and gives the same 27 mutants. It should be reverted or committed before the ZIP is built.
