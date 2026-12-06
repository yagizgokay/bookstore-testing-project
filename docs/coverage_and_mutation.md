# Phase B: Coverage and Mutation Analysis

All numbers below come from runs recorded under `evidence/`. Environment: macOS, Python 3.12.6, pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0.

## 1. Coverage

The statement and branch counts come from `coverage.xml`: `lines-covered/lines-valid` and `branches-covered/branches-valid`.

| Suite | Code | Statements | Statement cov. | Branches | Branch cov. | Combined "Cover" column | Evidence |
|---|---|---|---|---|---|---|---|
| Starter (2 tests) | original | 30/50 | **60.0%** | 11/26 | **42.3%** | 54% | `evidence/baseline/` |
| Starter (2 tests) | corrected | 30/50 | **60.0%** | 11/26 | **42.3%** | 54% | `evidence/phase_b/coverage_starter_on_corrected.*` |
| Expanded (95 tests) | original | 50/50 | **100%** | 26/26 | **100%** | 100% | `evidence/phase_b/coverage_expanded_on_original.*` |
| Expanded (95 tests) | corrected | 50/50 | **100%** | 26/26 | **100%** | 100% | `evidence/phase_b/coverage_expanded_on_corrected.*` |

The "Cover" column that coverage.py prints is (covered statements + covered branches) / (statements + branches). For the starter suite this is (30 + 11) / (50 + 26) = 41/76 = 54%. That is neither the statement figure (60.0%) nor the branch figure (42.3%), which is why they are reported separately.

### Missed by the starter suite and targeted by new tests

| Missed (starter) | Meaning | Targeted by |
|---|---|---|
| pricing.py 3, 15 | negative-subtotal raises | `test_P1_*_negative_subtotal_raises` |
| pricing.py 5, 7, 9 | 15% / 10% / 5% discount returns | `test_discount_rate_decision_table` R1–R8 |
| pricing.py 17, 19, 21 | free / premium / express shipping | `test_shipping_fee_decision_table` R1–R7 |
| orders.py 11, 13, 15 | duplicate / invalid / insufficient-stock rejections | `test_O1_*`, `test_O6_*` |
| orders.py 23–26 | `ship` | `test_L2_*`, `test_L1_L4_*` |
| orders.py 29–33 | `cancel` | `test_L3_*`, `test_L1_L4_*` |
| 15 of 26 branch outcomes | the False/True side of each `if` above | the same tests (each decision table and state table row forces one outcome) |

No statements or branch outcomes remain uncovered, so there are no remaining coverage gaps to explain.

### Coverage did not imply fault detection

- The starter suite **executed** `pricing.py:4` (D-01) and `orders.py:14` (D-02) and still passed on the defective code.
- The expanded suite already had 100% statement and 100% branch coverage on the **defective** original. Only the specific boundary inputs (10,000; quantity = N) and the state-table row (SHIPPED × cancel) revealed the defects.
- Coverage measures whether code was *executed*. It does not measure whether the assertions *check the right values*.

## 2. Controlled mutation experiment

### Method

- **Code under test:** the corrected implementation, commit `2b730e2`. With it, all 95 tests pass. The runner checks that this baseline passes before testing any mutant.
- **Mutant definitions:** `tools/mutation/mutants.json`, 27 mutants. Each changes one expression.
- **Operators:**
  - ROR: relational operator replacement
  - AOR: arithmetic operator replacement
  - LCR: Boolean/logical connector replacement or negation
  - CRP: constant replacement
- **Runner:** `tools/mutation/run_mutation.py`. It copies `bookstore/` and `tests/` to a fresh temporary directory, applies one mutation, runs pytest there and then discards the copy. The working tree is never modified, so no mutant can be committed, and the baseline is restored after every run by construction.
- **Classification:**
  - *killed*: at least one test fails
  - *survived*: all tests pass
  - *equivalent*: survived, and justified as semantically identical within the input domain (decided manually, recorded in mutants.json)
  - *invalid*: the mutant cannot be built or collected
  - *timeout*: more than 60 s
- **Both suites, same mutants and same corrected baseline:**
  - starter = `tests/test_starter.py`
  - expanded = `tests/`
- **Reproduce:**

  ```bash
  python tools/mutation/run_mutation.py --suite starter  --label round1_starter
  python tools/mutation/run_mutation.py --suite expanded --label round1_expanded
  ```

  Results go to `evidence/mutation/round1_*.{json,md}`. The JSON lists every killing test.

### Results

| ID | File:line | Op | Original → Mutant | Starter | Expanded (number of killing tests, examples) |
|---|---|---|---|---|---|
| M01 | pricing:2 | ROR | `subtotal < 0` → `subtotal <= 0` | survived | killed (4): `BVA0-premium`, `BVA0-coupon`, `BVA0-none`, `T1-zero` |
| M02 | pricing:4 | ROR | `subtotal >= 10000` → `> 10000` | survived | killed (3): `BVA-10000-premium-P2`, `BVA-10000-premium-coupon-P4`, `T1-D1-H2-BVA10000` |
| M03 | pricing:4 | LCR | `premium and subtotal` → `premium or subtotal` | survived | killed (12): `BVA0-premium`, `T2-premium-999.9`, … |
| M04 | pricing:5 | CRP | `return 15` → `return 10` | survived | killed (11): `R1-P2-P4`, `T2-premium-2249.85`, … |
| M05 | pricing:8 | LCR | `if coupon:` → `if not coupon:` | survived | killed (16): `R3-P3`, `O7_stored_total_applies_pricing_flags`, … |
| M06 | pricing:14 | ROR | `subtotal < 0` → `subtotal <= 0` | survived | killed (2): `P1_zero_subtotal_is_valid_for_shipping`, `T1-zero` |
| M07 | pricing:16 | ROR | `subtotal >= 15000` → `> 15000` | survived | killed (3): `BVA-15000-S1`, `BVA-15000-express-S1`, `T3-coupon-at-threshold` |
| M08 | pricing:19 | CRP | `return 500` → `return 1000` | survived | killed (9): `R5-S2`, `R6-S2`, … |
| M09 | pricing:21 | CRP | `return 1500` → `return 1000` | survived | killed (4): `R7-S3`, `BVA-14999-express-S3`, … |
| M10 | pricing:26 | AOR | `// 100` → `/ 100` | survived | killed (4): `T2-*` (fractional cents), `T1-T2-D1-BVA10001` |
| M11 | pricing:27 | AOR | `subtotal - discount` → `+ discount` | survived | killed (12) |
| M12 | orders:12 | ROR | `quantity <= 0` → `quantity < 0` | survived | killed (1): `O3-BVA-qty-0` |
| M13 | orders:12 | ROR | `unit_price <= 0` → `unit_price < 0` | survived | killed (1): `O4-BVA-price-0` |
| M14 | orders:12 | ROR+CRP | `quantity <= 0` → `quantity < 1` | equivalent | equivalent |
| M15 | orders:14 | ROR | `quantity > stock` → `quantity >= stock` | survived | killed (1): `BVA-qty-N-exact-stock-O5` |
| M16 | orders:17 | AOR | `-= quantity` → `+= quantity` | **killed**: `test_order_reduces_stock` | killed (12) |
| M17 | orders:24 | ROR | ship `!= 'PLACED'` → `== 'PLACED'` | survived | killed (5): `ST-SHIPPED-ship`, `ST-CANCELLED-ship`, … |
| M18 | orders:30 | ROR | cancel `!= 'PLACED'` → `== 'PLACED'` | survived | killed (8): `ST-SHIPPED-cancel`, `ST-CANCELLED-cancel`, … |
| M19 | orders:32 | AOR | `+= order['quantity']` → `-=` | survived | killed (4): `L3_*` |
| M20 | orders:10 | LCR | `order_id in` → `order_id not in` | **killed**: `test_order_reduces_stock` | killed (22) |
| M21 | pricing:4 | ROR | `>= 10000` → `=> 10000` | invalid (SyntaxError) | invalid (SyntaxError) |
| M22 | pricing:4 | CRP | `10000` → `9999` | survived | killed (2): `BVA-9999-premium-P2`, `T2-premium-999.9` |
| M23 | pricing:16 | CRP | `15000` → `14999` | survived | killed (4): `BVA-14999-*` |
| M24 | pricing:2 | CRP | `subtotal < 0` → `subtotal < -1` | survived | killed (4): `P1_discount_rate_negative_subtotal_raises[-1-*]` |
| M25 | orders:18 | CRP | `'quantity': quantity` → `'quantity': 1` | survived | killed (5): `L3_*` |
| M26 | orders:33 | CRP | `'CANCELLED'` → `'SHIPPED'` | survived | killed (3): `L3_cancel_placed_*`, `ST-CANCELLED-*` |
| M27 | orders:16 | AOR | `quantity * unit_price` → `quantity + unit_price` | survived | killed (3): `O7_*`, `O4_minimum_positive_unit_price_is_accepted` |

### Scores

Mutation score = killed / (killed + non-equivalent survived) × 100.

| Suite | Killed | Survived (non-equiv.) | Equivalent | Invalid | Timeout | Mutation score |
|---|---|---|---|---|---|---|
| Starter | 2 | 23 | 1 | 1 | 0 | 2 / 25 = **8.0%** |
| Expanded | 25 | 0 | 1 | 1 | 0 | 25 / 25 = **100.0%** |

### Excluded cases

- **M14 (equivalent).** The brief restricts quantities to integers. For every integer q, `q <= 0` and `q < 1` have the same truth value, so no in-scope input can tell the original and the mutant apart. It survived both suites, as expected.

  It is the only mutant classified as equivalent. Every other survivor was treated as non-equivalent, and each one was later killed, which confirms that none of them was equivalent.
- **M21 (invalid).** `=>` is not a Python operator. Test collection fails with a SyntaxError in every test module, so the mutant cannot be executed. It was included on purpose to exercise the "invalid" classification and is excluded from the score.

### Surviving mutants and additional tests

- **Starter suite.** 23 non-equivalent mutants survived. Each one is killed by at least one test in the expanded suite (table above).

  The expanded tests were designed in Phase A from EP/BVA, the decision tables and the state table, *before* the mutation experiment. They were not written in response to these mutants.

  The expanded run is the repeat of the experiment with those additional tests. Its killing-test column shows which design element killed each survivor:
  - BVA killed M01, M02, M06, M07, M12, M13, M15, M22, M23 and M24.
  - Decision-table rules killed M03, M04, M05, M08 and M09.
  - The T2 rounding tests killed M10.
  - State-table rows killed M17, M18 and M26.
- **Expanded suite.** No non-equivalent mutant survived, so this mutant set produced no further survivors that needed new tests.

  Three mutants (M12, M13, M15) are killed by **exactly one** test each, namely the boundary value at 0 or at N. Those boundary tests are the only protection against these off-by-one faults. Removing any of them would let a fault survive, which is a reason to keep them even though they add no coverage.

### Coverage vs. mutation score

- **Coverage alone did not detect the faults.** On the corrected code the starter suite reaches 60.0% statement and 42.3% branch coverage, but only 8.0% mutation score. Several mutants survived on lines it executes:
  - M02 and M22 on `pricing.py:4`.
  - M15 on `orders.py:14`.
  - M10 and M11 on `pricing.py:26–27`. The starter suite runs `order_total` through `place`, but never asserts the total.
- **Equal coverage, different strength.** The expanded suite's 100%/100% coverage was already reached on the *defective* code, so coverage could not tell the faulty and the correct implementation apart. The mutation score can: it measures whether the assertions are strong enough to notice a changed value.
- **Round 2 with property-based tests.** The experiment was repeated after `tests/test_properties.py` was added, using the same 27 mutants and the same corrected baseline:
  - Example-based only: 100%.
  - Property-based only: 100%.
  - All tests: 100%.

  Details are in `docs/property_based_testing.md` §2 and `evidence/mutation/round2_*`. The round 1 results above (`round1_expanded`) were measured before the property tests existed.
- **Limitations:**
  - The 100% score is relative to these 27 hand-written first-order mutants.
  - It does not cover higher-order faults, faults outside the four operator classes, or behaviour outside the stated input domain (non-integer prices, for example).
