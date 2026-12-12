# Phase C: Continuous Integration and Flaky-Test Investigation

Repository: https://github.com/yagizgokay/bookstore-testing-project (private)

## 1. Inspection of `.github/workflows/tests.yml`

The supplied workflow was not modified.

| Aspect | Setting | Observation |
|---|---|---|
| **Trigger** | `on: [push, pull_request]` | Runs on every push to any branch and on every pull request, so each commit is regression-tested. |
| **Runner** | `runs-on: ubuntu-latest` | Resolved to image `ubuntu-26.04`, version 20261122.9.1, in our runs (from the run log). `latest` can move to a newer OS without notice, so for strict reproducibility a fixed label would be safer. |
| **Checkout** | `actions/checkout@v4` | Checks out the pushed commit. |
| **Python version** | `actions/setup-python@v5` with `python-version: '3.12'` | Resolved to CPython **3.12.16** in CI. Locally we used 3.12.6. The minor version is pinned, the patch version is not. |
| **Installation** | `python -m pip install -r requirements.txt` | Installs pytest, pytest-cov and hypothesis from version *ranges* (`>=8,<9` etc.). The versions installed in CI matched the local ones: pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0, hypothesis 6.170.24. A lock file would make this fully deterministic. |
| **Tests** | `python -m pytest -v ...` | Collects `tests/`, as set by `testpaths` in `pytest.ini` (108 tests). A non-zero pytest exit code fails the step and the job. |
| **Coverage** | `--cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Measures statement and branch coverage of the `bookstore` package, prints missed lines in the log and writes `coverage.xml`. There is no `--cov-fail-under` threshold, so a coverage drop alone would not fail CI. |
| **Artifact upload** | `actions/upload-artifact@v4`, `if: always()`, name `coverage`, path `coverage.xml` | Because of `if: always()`, the coverage report is uploaded **even when the tests fail**. This was confirmed in the failing run (§2). |
| **Not present** | – | No dependency caching, no OS or Python version matrix, no separate lint step and no branch protection rule that blocks merging a red build. These are possible improvements, not requirements. |

`pytest.ini` (`testpaths = tests`) was added so that the deliberate flaky demonstration in `flaky_demo/` is **never** collected by CI or by a plain `pytest` run (§3).

## 2. CI evidence: three runs

| # | Purpose | Commit | Run | Result | Test outcome |
|---|---|---|---|---|---|
| 1 | Successful run of the corrected application and tests | `cc6ae05` | [46374351863](https://github.com/yagizgokay/bookstore-testing-project/actions/runs/46374351863) | **success** | 108 passed |
| 2 | Temporary injected fault | `d570e2f` | [46374913789](https://github.com/yagizgokay/bookstore-testing-project/actions/runs/46374913789) | **failure** | 6 failed, 102 passed |
| 3 | Fault reverted (correct code restored) | `952855e` | [46375009133](https://github.com/yagizgokay/bookstore-testing-project/actions/runs/46375009133) | **success** | 108 passed |

Full logs and step results: `evidence/ci/run{1,2,3}_*.log` and `evidence/ci/runs_summary.json`.

### Injected fault (run 2)

- **Change:** `bookstore/pricing.py:4`, `premium and subtotal >= 10000` was changed to `premium and subtotal > 10000`. This reintroduces defect D-01, a realistic regression.
- **Commit:** marked `TEMP (Phase C CI demo)`.
- **Detection:** the "Run python -m pytest" step failed. In the log, 6 tests failed:

  ```
  FAILED tests/test_pricing.py::test_discount_rate_threshold_boundaries[BVA-10000-premium-P2] - assert 10 == 15
  FAILED tests/test_pricing.py::test_discount_rate_threshold_boundaries[BVA-10000-premium-coupon-P4] - assert 10 == 15
  FAILED tests/test_pricing.py::test_order_total_formula[T1-D1-H2-BVA10000] - assert 9500 == 9000
  FAILED tests/test_properties.py::test_PB_discount_matches_specification - assert 10 == 15
  FAILED tests/test_properties.py::test_PB_T1_T2_T3_total_matches_specification - assert 9500 == 9000
  FAILED tests/test_properties.py::test_PB_O5_O7_any_quantity_up_to_stock_is_accepted - assert 9500 == 9000
  ```

  The fault was caught by both kinds of tests:
  - the example-based BVA tests (3)
  - the property-based tests (3); Hypothesis shrank each failure to `subtotal = 10000`
- **Artifact:** the upload step still ran and succeeded, because of `if: always()`.
- **Restoration (run 3):** `git revert` of the TEMP commit. `git diff 598a4b4 99e3ded -- bookstore` is empty, so the code is byte-identical to the code before the fault. CI returned to green.

The CI screenshots for the report should be taken from the three run pages linked above.

## 3. Flaky / order-dependent test investigation

Everything lives in `flaky_demo/`, which is *outside* the real suite (see `pytest.ini`):

- `demo_before.py`: the flaky version
- `demo_after.py`: the repaired version
- `conftest.py`: shuffles the demo tests with a seed
- `run_demo.sh`: 10 runs per version

### The flaky test and its cause

`demo_before.py` has three tests that all use **one module-level `Bookstore` object** (`SHARED_SHOP`, initial stock 3):

| Test | Assumes |
|---|---|
| `test_new_store_has_full_stock` | stock is still 3 |
| `test_place_order_reduces_stock` | starts from 3; after placing 2, stock is 1 |
| `test_cancel_restores_stock` | starts from 3; after placing and cancelling 1, stock is 3 |

Each test is correct on its own, but they share mutable state. Once one test has placed an order, the others see the reduced stock. The outcome therefore depends on **test execution order**, which a developer can change without noticing, for example by:

- renaming tests
- running a subset (`-k`)
- running in parallel (`pytest-xdist`)
- using a random-order plugin

To make the order dependence visible and reproducible, `conftest.py` shuffles the demo tests using `random.Random(FLAKY_SEED)`. The ordering is controlled by the seed, and the seed is printed in the pytest header.

### Before repair: 10 runs (`evidence/flaky/runs_before.txt`)

| Run (seed) | Execution order | Result |
|---|---|---|
| 1 | place ✓ → cancel ✗ → new ✗ | 2 failed, 1 passed |
| 2 | place ✓ → cancel ✗ → new ✗ | 2 failed, 1 passed |
| 3 | place ✓ → cancel ✗ → new ✗ | 2 failed, 1 passed |
| 4 | cancel ✓ → place ✓ → new ✗ | 1 failed, 2 passed |
| 5 | new ✓ → place ✓ → cancel ✗ | 1 failed, 2 passed |
| 6 | place ✓ → new ✗ → cancel ✗ | 2 failed, 1 passed |
| 7 | cancel ✓ → new ✓ → place ✓ | **3 passed** |
| 8 | cancel ✓ → place ✓ → new ✗ | 1 failed, 2 passed |
| 9 | new ✓ → cancel ✓ → place ✓ | **3 passed** |
| 10 | place ✓ → new ✗ → cancel ✗ | 2 failed, 1 passed |

**The suite passed in 2 of 10 runs.** The same code, with only the order changed, gives different results, which is the definition of a flaky test.

The pattern is fully explained by shared state:
- Every order in which `place` runs before another test fails that other test, because stock is 1.
- The suite passes only when `place` runs **last** (seeds 7 and 9).
- `cancel` leaves the stock unchanged overall, so it is harmless when it runs first.

### Repair

**Isolation.** `demo_after.py` replaces the module-level object with a **function-scoped pytest fixture** that returns a fresh `Bookstore({'A': 3})` for every test. The test bodies and assertions are unchanged; no assertion was weakened. This is the same pattern the real suite uses: the `shop` fixture in `tests/test_orders.py`, and fresh objects in every property test and stateful run.

### After repair: 10 runs (`evidence/flaky/runs_after.txt`)

The seeds 1–10 are the same, so the execution orders are the same as before the repair.

| Runs | Result |
|---|---|
| 1–10 | **3 passed** in every run, for every order |

**The suite passed in 10 of 10 runs**, including the orders that failed before.

### Keeping the final suite stable

- The intentionally flaky file is excluded from collection by `testpaths = tests`. It runs only when it is named explicitly.
- The property-based tests could have been a source of flakiness because they use random generation. They are made deterministic with `derandomize=True`, `database=None` and `deadline=None`, and were repeated 10 times with 13 passed each time (`evidence/property/properties_repeat_10x.txt`).

### Reproduce

```bash
sh flaky_demo/run_demo.sh            # 10 runs before + 10 runs after
FLAKY_SEED=1 python -m pytest flaky_demo/demo_before.py -v   # one specific order
```

## 4. How CI supported regression testing

- **Automatic detection.** Every push ran the full 108-test suite on a clean machine. The re-introduced D-01 fault was detected within the same push (run 2) without anyone running tests by hand.
- **Precise diagnosis.** The log names the failing tests and shows the expected and actual values (`assert 10 == 15`). Because each test name carries its requirement and design IDs (`BVA-10000-premium-P2`), the log points directly at requirement P2 and the 10,000 boundary.
- **Confirmed restoration.** Run 3 shows that the revert restored a green state, so the fix did not depend on anything local.
- **Clean-environment check.** CI ran on a fresh machine with a different patch version of Python (3.12.16 vs 3.12.6 locally) and got the same results. This shows the suite does not depend on local state, which also helps rule out flakiness.
