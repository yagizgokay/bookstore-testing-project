# Property-Based Testing (Hypothesis)

The example-based tests in Phase A check chosen inputs. Property-based tests state a rule that must hold for **every** input in the brief's domain, and let [Hypothesis](https://hypothesis.readthedocs.io/) generate inputs and search for a counterexample. When a property fails, Hypothesis *shrinks* the counterexample to a minimal failing input.

- File: `tests/test_properties.py` (13 tests)
- Dependency: `hypothesis>=6,<7` in `requirements.txt` (6.170.24 used)

## 1. Properties and the requirements they encode

| Test | Kind | Property (for all generated inputs) | Req. |
|---|---|---|---|
| `test_PB_P1_negative_subtotal_always_raises` | invalid domain | every subtotal < 0 → `ValueError` from all three pricing functions | P1 |
| `test_PB_discount_matches_specification` | oracle | `discount_rate` = `spec_rate`, an independent model written from the requirement text | P2, P3, P4 |
| `test_PB_P4_premium_discount_ignores_coupon` | metamorphic | `rate(s, premium, coupon=True) == rate(s, premium, coupon=False)` | P4 |
| `test_PB_P3_non_premium_rate_independent_of_subtotal` | metamorphic | for non-premium customers, changing the subtotal never changes the rate | P3 |
| `test_PB_P2_rate_is_monotonic_in_subtotal` | metamorphic | a larger subtotal never gives a smaller rate | P2 |
| `test_PB_shipping_matches_specification` | oracle | `shipping_fee` = `spec_shipping` | S1–S4 |
| `test_PB_S1_free_shipping_at_or_above_threshold` | invariant | subtotal ≥ 15,000 → fee 0 for all flags | S1 |
| `test_PB_S2_premium_shipping_ignores_express` | metamorphic | below 15,000, premium fee is 500 with or without express | S2 |
| `test_PB_T1_T2_T3_total_matches_specification` | oracle | `order_total` = subtotal − ⌊subtotal·rate/100⌋ + shipping(original subtotal), and the result is an `int` | T1–T3 |
| `test_PB_T2_discount_is_rounded_down_and_bounded` | invariant | the implied discount d satisfies 100·d ≤ s·rate < 100·(d+1) (the definition of floor), and 0 ≤ d ≤ s | T2 |
| `test_PB_O5_O7_any_quantity_up_to_stock_is_accepted` | invariant | for every stock N ≥ 1 and every 1 ≤ q ≤ N: the order is accepted, stock becomes N − q, status is PLACED, and the stored total matches the oracle | O5, O7 |
| `test_PB_O6_invalid_order_never_changes_state` | invariant | every order outside the valid partition raises `ValueError` and leaves stock and orders unchanged | O2–O6 |
| `test_PB_stateful_order_lifecycle` | stateful (model-based) | random sequences of up to 30 `place` / `ship` / `cancel` calls, including duplicate and unknown IDs, behave like a simple model (see below) | O1, O6, L1–L5 |

### Stateful test

`BookstoreMachine` is a Hypothesis `RuleBasedStateMachine`. It starts each run from a random initial stock for SKUs `A` and `B`, both in 0..10. It then applies random operations and checks the expected outcome of each one:

- a valid operation succeeds
- an invalid operation raises `ValueError`
- an unknown ID raises `KeyError`

After **every** step it checks two invariants:

- the order statuses equal the model's statuses
- **stock conservation:** for each SKU, `stock + quantity held by PLACED or SHIPPED orders == initial stock`, and stock is never negative

Stock conservation is a single property that covers "reserve on place" (O7), "unchanged on ship" (L2), "restored exactly once on cancel" (L3), and "no change on invalid transitions" (L4).

### Oracle independence

`spec_rate`, `spec_shipping` and `spec_total` are written directly from the requirement text, the same wording used in `docs/test_design.md` §1. They use a different structure from the implementation. For example, `spec_rate` branches on `premium` first. Even so, a shared misreading of the requirements would not be caught by the oracle properties. The metamorphic and invariant properties reduce this risk because they do not depend on the oracle.

### Input generation

- **Subtotals** are drawn from 0..1,000,000. Values near the boundaries are drawn more often: 0..10, 9,990..10,010 and 14,990..15,010. Uniform sampling would almost never hit an exact threshold value.
- **Quantities and prices** cover negative, zero and positive values.
- **SKUs** include an unknown SKU (`Z`).
- **Order IDs** include an `UNKNOWN` ID that is never placed.

### Determinism (no flaky tests)

Every property runs with these settings:

- `derandomize=True`: Hypothesis uses a fixed seed derived from the test, so local runs and CI explore exactly the same inputs.
- `database=None`: no hidden example database carries state between runs.
- `deadline=None`: no failures caused by timing.

The property tests were repeated 10 times on the corrected code, and all 10 runs gave 13 passed. Evidence: `evidence/property/properties_repeat_10x.txt`.

## 2. Results

### Corrected implementation

13 passed. Evidence: `evidence/property/properties_on_corrected.txt`, which also includes `--hypothesis-show-statistics`.

### Original implementation (tag `baseline`)

Run against a temporary copy of the original code: 5 failed and 8 passed. Evidence: `evidence/property/properties_on_original.txt`.

All three known defects were found independently, with shrunk minimal counterexamples:

| Defect | Failing properties | Minimal counterexample found by Hypothesis |
|---|---|---|
| D-01 | `discount_matches_specification`, `T1_T2_T3_total_matches_specification` | `s=10000, premium=True` → rate 10 instead of 15; total 9500 instead of 9000 |
| D-02 | `O5_O7_any_quantity_up_to_stock_is_accepted`, `O6_invalid_order_never_changes_state`, stateful | `stock=1, qty=1` → `ValueError: insufficient stock` |
| D-03 | stateful | `setup(a=0, b=2)` → `place('O2', 'B', qty=1)` → `ship('O2')` → `cancel('O2')` → *did not raise* `ValueError` |

The shrunk examples fall on the same boundary cases (subtotal = 10,000; quantity = stock) and the same state-table row (SHIPPED × cancel) that were chosen by hand in Phase A. This is independent confirmation of the BVA and state-table design. The concrete inputs can differ: for D-02 Hypothesis found stock = 1, while the hand-written test uses stock = 5.

### Mutation experiment (round 2)

The 27 mutants and the corrected baseline are the same as in round 1. Evidence: `evidence/mutation/round2_*.{json,md}`.

| Suite | Killed | Survived | Equivalent | Invalid | Score |
|---|---|---|---|---|---|
| Starter (round 1) | 2 | 23 | 1 | 1 | 8.0% |
| Example-based only (`examples`) | 25 | 0 | 1 | 1 | 100.0% |
| Property-based only (`properties`) | 25 | 0 | 1 | 1 | 100.0% |
| All tests (`expanded`) | 25 | 0 | 1 | 1 | 100.0% |

The property tests alone kill every non-equivalent mutant. Many of them run thousands of generated examples, against 93 hand-picked example tests.

The equivalent mutant M14 (`quantity <= 0` → `quantity < 1`) also survives the property tests, even though they generate many integer quantities including 0 and negative values. This supports the claim that it is equivalent within the integer domain.

## 3. Limitations

- **Generated inputs are limited to the brief's domain.** Non-integer prices, `None` and other types are out of scope and are not generated.
- **Bounded search.** 300 examples per property and 200 × 30 steps for the stateful test are a bounded search, not a proof.
- **Fixed exploration.** `derandomize=True` trades extra exploration across runs for reproducibility. A one-off run with `derandomize=False` and a higher `max_examples` could be used for deeper exploration, but should not be the default in CI.
- **Shared oracle assumptions.** The oracle properties share any misunderstanding of the requirements that went into the oracle. See "Oracle independence" above.
