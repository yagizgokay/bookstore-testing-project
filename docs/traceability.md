# Requirement → Test Traceability Matrix

The example-based suite has 95 collected test cases: 2 starter tests, 65 in `test_pricing.py` and 28 in `test_orders.py`. In addition, `test_properties.py` has 13 property-based tests (Hypothesis), so the full suite has 108 tests. The property-to-requirement mapping is in `docs/property_based_testing.md` §1. Every requirement P1–L5 is covered by at least one example-based test and at least one property. Requirement IDs are defined in `docs/test_design.md` §1.

"Result on original" is the outcome of the expanded suite against the unmodified implementation (tag `baseline`). Evidence: `evidence/phase_b/expanded_suite_on_original.txt`.

| Req. | Design source | Test function(s) (parametrize ids) | Result on original |
|---|---|---|---|
| P1 | EP-S1, BVA 0/−1 | `test_P1_discount_rate_negative_subtotal_raises`, `test_P1_shipping_fee_negative_subtotal_raises`, `test_P1_order_total_negative_subtotal_raises`, `test_P1_zero_subtotal_is_valid_for_discount`, `test_P1_zero_subtotal_is_valid_for_shipping` | pass |
| P2 | Discount DT R1, R2, R5, R6 / D1, D2; BVA 9,999 / 10,000 / 10,001 | `test_discount_rate_decision_table` (R1, R2, R5, R6), `test_discount_rate_threshold_boundaries` (BVA-*-premium), `test_order_total_formula` (T1-D1-H2-BVA10000) | **FAIL**: BVA-10000-premium-P2, T1-D1-H2-BVA10000 |
| P3 | Discount DT R3, R4, R7, R8 / D3, D4 | `test_discount_rate_decision_table` (R3, R4, R7, R8), `test_discount_rate_threshold_boundaries` (BVA-*-coupon, BVA-10000-none) | pass |
| P4 | Discount DT R1, R5 (coupon is don't-care) | `test_discount_rate_decision_table` (R1, R5), `test_discount_rate_threshold_boundaries` (BVA-10000-premium-coupon-P4), `test_order_total_formula` (T1-P4-no-stacking) | **FAIL**: BVA-10000-premium-coupon-P4 |
| S1 | Shipping DT R1–R4 / H1; BVA 15,000 / 15,001 | `test_shipping_fee_decision_table` (R1–R4), `test_shipping_fee_threshold_boundaries` (BVA-15000-*, BVA-15001) | pass |
| S2 | Shipping DT R5, R6 / H2; BVA 14,999 | `test_shipping_fee_decision_table` (R5, R6), `test_shipping_fee_threshold_boundaries` (BVA-14999-premium) | pass |
| S3 | Shipping DT R7 / H3; BVA 14,999 | `test_shipping_fee_decision_table` (R7), `test_shipping_fee_threshold_boundaries` (BVA-14999-express) | pass |
| S4 | Shipping DT R8 / H4; BVA 14,999 | `test_shipping_fee_decision_table` (R8), `test_shipping_fee_threshold_boundaries` (BVA-14999-S4), `test_standard_shipping` (starter) | pass |
| T1 | Formula, combined DT rules | `test_order_total_formula` | **FAIL**: T1-D1-H2-BVA10000 (caused by the P2 defect) |
| T2 | Fractional-cent discounts | `test_T2_discount_rounded_down`, `test_order_total_formula` (T1-T2-D1-BVA10001) | pass |
| T3 | Discounted amount below 15,000 | `test_T3_shipping_uses_original_subtotal` | pass |
| O1 | ST place on an existing ID | `test_O1_duplicate_order_id_rejected_in_every_state` | pass |
| O2 | SKU partitions | `test_O6_invalid_order_raises_and_changes_nothing` (O2-unknown-sku) | pass |
| O3 | EP-Q1, BVA 0 / −1 | `test_O6_invalid_order_raises_and_changes_nothing` (O3-*) | pass |
| O4 | EP-U1 / EP-U2, BVA −1 / 0 / 1 | `test_O6_invalid_order_raises_and_changes_nothing` (O4-*), `test_O4_minimum_positive_unit_price_is_accepted` | pass |
| O5 | EP-Q2 / EP-Q3, EP-K1, BVA N / N+1 | `test_O5_O7_valid_quantity_boundaries`, `test_O6_invalid_order_raises_and_changes_nothing` (O5-*), `test_O6_invalid_order_after_valid_one_changes_nothing` | **FAIL**: BVA-qty-N-exact-stock-O5 |
| O6 | Invalid orders leave no side effects | `test_O6_*`, `test_O1_duplicate_order_id_rejected_in_every_state` | pass |
| O7 | Successful order | `test_O7_*`, `test_O5_O7_valid_quantity_boundaries`, `test_order_reduces_stock` (starter) | pass (except the exact-stock case under O5) |
| L1 | ST rows for SHIPPED and CANCELLED | `test_L1_L4_terminal_state_rejects_transition` | **FAIL**: ST-SHIPPED-cancel |
| L2 | ST PLACED → SHIPPED | `test_L2_ship_placed_order_sets_shipped_and_keeps_stock` | pass |
| L3 | ST PLACED → CANCELLED | `test_L3_*` | pass |
| L4 | ST terminal states | `test_L1_L4_terminal_state_rejects_transition` | **FAIL**: ST-SHIPPED-cancel |
| L5 | ST unknown ID | `test_L5_unknown_order_id_raises_key_error` | pass |

## Failures on the original implementation (input to the Phase B defect reports)

There are 5 failing test cases, caused by 3 suspected defects:

| Suspected defect | Location | Failing tests | Req. |
|---|---|---|---|
| D-01: premium threshold uses `>` instead of `>=` | `bookstore/pricing.py:4` | BVA-10000-premium-P2, BVA-10000-premium-coupon-P4, T1-D1-H2-BVA10000 | P2, P4, T1 |
| D-02: stock check uses `>=` instead of `>` | `bookstore/orders.py:14` | BVA-qty-N-exact-stock-O5 | O5, O7 |
| D-03: cancel accepts SHIPPED orders | `bookstore/orders.py:30` | ST-SHIPPED-cancel | L1, L4, L3 |

## Coverage note

The expanded suite reaches 100% statement coverage (50/50) and 100% branch coverage (26/26) on the original, defective code. Evidence: `evidence/phase_b/coverage_expanded_on_original.txt`.

The starter suite already executed `pricing.py:4` and `orders.py:14`, the lines containing D-01 and D-02, but did not detect either defect. Full coverage did not guarantee fault detection. The defects were found only by test inputs chosen at the boundaries.
