# Online Bookstore: Test Engineering Project

This project tests and corrects a small Python bookstore application: pricing, inventory and the order lifecycle. The authoritative requirements are in the project brief; the implementation is **not** the specification.

- Repository: https://github.com/yagizgokay/bookstore-testing-project
- Original starter code: tag `baseline` (commit `71abd17`)
- Corrected code: defects D-01..D-03 fixed in commits `8b214a4`, `38a0079`, `d2498db`

## Requirements

- Python **3.12**
- Dependencies (`requirements.txt`): pytest, pytest-cov, hypothesis

Run every command below from this directory, the one that contains `requirements.txt`.

## 1. Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## 2. Run the final test suite

```bash
python -m pytest -v
```

Expected result: **108 passed**. The suite has four files:

| File | Tests | Content |
|---|---|---|
| `tests/test_starter.py` | 2 | supplied starter tests (unchanged) |
| `tests/test_pricing.py` | 65 | EP/BVA and decision-table tests for discount, shipping and total |
| `tests/test_orders.py` | 28 | inventory and state-transition tests |
| `tests/test_properties.py` | 13 | property-based tests (Hypothesis), deterministic |

`pytest.ini` restricts collection to `tests/`, so the deliberately flaky demo in `flaky_demo/` is never part of the normal run or of CI.

## 3. Coverage (statement and branch)

The command from the brief, on one line:

```bash
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

Expected: 50/50 statements and 26/26 branches. Take the separate counts from `coverage.xml` (`lines-covered/lines-valid`, `branches-covered/branches-valid`).

## 4. Property-based tests only

```bash
python -m pytest tests/test_properties.py -v --hypothesis-show-statistics
```

## 5. Mutation experiment

There are 27 single-change mutants, defined in `tools/mutation/mutants.json`. The runner applies each one to a temporary copy of the project, so the working tree is never modified.

```bash
python tools/mutation/run_mutation.py --suite starter    --label my_starter
python tools/mutation/run_mutation.py --suite examples   --label my_examples
python tools/mutation/run_mutation.py --suite properties --label my_properties
python tools/mutation/run_mutation.py --suite expanded   --label my_expanded
```

Results are written to `evidence/mutation/<label>.{md,json}`. The JSON lists the killing tests for every mutant.

Recorded scores:

| Suite | Score |
|---|---|
| starter | 8.0% |
| examples | 100% |
| properties | 100% |
| expanded | 100% |

## 6. Flaky-test demonstration

```bash
sh flaky_demo/run_demo.sh .venv/bin/python
```

This runs the order-dependent version (`demo_before.py`) and the repaired version (`demo_after.py`) 10 times each, with seeds 1–10. Results are written to `evidence/flaky/runs_{before,after}.txt`; the recorded result is 2/10 before and 10/10 after.

To run a single shuffled order:

```bash
FLAKY_SEED=1 python -m pytest flaky_demo/demo_before.py -v
```

## 7. Reproduce everything (original code, each fix, coverage, mutation, flaky)

Run these steps in a **fresh clone**:

```bash
git clone https://github.com/yagizgokay/bookstore-testing-project.git verify && cd verify
python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt
sh tools/verify_all.sh "$PWD"
```

The script re-runs the baseline, the expanded tests on the original code, the tests after each fix commit, coverage, all mutation runs (and compares them with the recorded evidence), the property-test repeats and the flaky demo. The recorded output is in `evidence/verification/full_rerun_fresh_clone.txt`.

## 8. Continuous integration

`.github/workflows/tests.yml` (supplied, unchanged) runs on every push and pull request. It uses `ubuntu-latest` and Python 3.12, installs `requirements.txt`, runs pytest with branch coverage, and uploads `coverage.xml` as an artifact even when tests fail.

The three evidence runs are documented in `docs/ci_and_flaky.md` §2:

| Run | Purpose | Result |
|---|---|---|
| 46374351863 | success | 108 passed |
| 46374913789 | injected fault | 6 failed |
| 46375009133 | restored | 108 passed |

## Project structure

```
bookstore/                 application (corrected)
tests/                     final test suite (108 tests)
flaky_demo/                separate flaky-test demonstration (not collected by default)
tools/mutation/            mutant definitions and runner
tools/verify_all.sh        end-to-end re-verification
tools/show_phase_b.sh      prints the recorded Phase B outputs
docs/                      test design, traceability, defect reports, coverage & mutation,
                           property-based testing, CI & flaky study, brief checklist
evidence/                  recorded terminal outputs, coverage reports, CI logs, mutation logs
.github/workflows/         CI workflow
```

## Documents

| Topic | File |
|---|---|
| EP/BVA, decision tables, state-transition table | `docs/test_design.md` |
| Requirement → test traceability | `docs/traceability.md` |
| Defect reports D-01..D-03 | `docs/defect_reports.md` |
| Coverage and mutation analysis | `docs/coverage_and_mutation.md` |
| Property-based testing | `docs/property_based_testing.md` |
| CI inspection, CI evidence, flaky-test study | `docs/ci_and_flaky.md` |
| Checklist against the brief | `docs/requirements_checklist.md` |
