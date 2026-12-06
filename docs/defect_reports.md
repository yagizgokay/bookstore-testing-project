# Phase B: Defect Reports

All defects were found by running the expanded suite against the unmodified implementation (tag `baseline`, commit `4ea39af`). The result was 5 failed and 90 passed. Evidence: `evidence/phase_b/expanded_suite_on_original.txt`.

Each defect was then corrected in its own commit. The full suite was re-run after each fix; outputs are in `evidence/phase_b/after_fix_D-0*.txt`.

---

## D-01: Premium 15% discount not applied at exactly 10,000 cents

| Field | Value |
|---|---|
| Requirement | **P2**: "Premium customers receive 15% discount for subtotals *of at least* 10,000 cents, otherwise 10%." |
| Location | `bookstore/pricing.py`, line 4, function `discount_rate` |
| Reproducing tests | `tests/test_pricing.py::test_discount_rate_threshold_boundaries[BVA-10000-premium-P2]`<br>`tests/test_pricing.py::test_discount_rate_threshold_boundaries[BVA-10000-premium-coupon-P4]`<br>`tests/test_pricing.py::test_order_total_formula[T1-D1-H2-BVA10000]` |
| Steps | `discount_rate(10000, True, False)` |
| Expected | `15`; `order_total(10000, True, False, False)` = 10,000 − 1,500 + 500 = **9,000** |
| Actual | `10`; `order_total(...)` = 10,000 − 1,000 + 500 = **9,500** (overcharges by 500 cents) |
| Root cause | Off-by-one relational operator. The condition is `subtotal > 10000`, but the requirement says "at least". |
| Proposed correction | `if premium and subtotal >= 10000:` |
| Detected by design technique | BVA on the discount threshold (on-point value 10,000). The 9,999 and 10,001 tests pass, so only the exact boundary exposes the defect. |
| Fix commit | see `git log --grep "D-01"` |

---

## D-02: Ordering exactly the available stock is rejected

| Field | Value |
|---|---|
| Requirement | **O5**: "A new order requires … sufficient stock. *Ordering exactly the available stock is permitted.*"<br>Also **O7**: a successful order decreases stock. |
| Location | `bookstore/orders.py`, line 14, method `Bookstore.place` |
| Reproducing test | `tests/test_orders.py::test_O5_O7_valid_quantity_boundaries[BVA-qty-N-exact-stock-O5]` |
| Steps | `Bookstore({'A': 5}).place('O1', 'A', 5, 100)` |
| Expected | Order accepted, status PLACED, `stock['A'] == 0` |
| Actual | `ValueError('insufficient stock')` |
| Root cause | Off-by-one relational operator. The condition is `quantity >= self.stock[sku]` instead of `quantity > self.stock[sku]`. |
| Proposed correction | `if quantity > self.stock[sku]:` |
| Detected by design technique | BVA on quantity at the upper valid boundary (quantity = N). N − 1 passes and N + 1 is correctly rejected. |
| Fix commit | see `git log --grep "D-02"` |

---

## D-03: A SHIPPED order can be cancelled, and its stock is restored

| Field | Value |
|---|---|
| Requirement | **L1**: "Only PLACED orders can be shipped or cancelled."<br>**L4**: "SHIPPED and CANCELLED are terminal states. Invalid transitions raise ValueError and must not change state or inventory." |
| Location | `bookstore/orders.py`, line 30, method `Bookstore.cancel` |
| Reproducing test | `tests/test_orders.py::test_L1_L4_terminal_state_rejects_transition[ST-SHIPPED-cancel]` |
| Steps | `s = Bookstore({'A': 5}); s.place('O1', 'A', 2, 100); s.ship('O1'); s.cancel('O1')` |
| Expected | `ValueError`; status stays `SHIPPED`; `stock['A']` stays 3 |
| Actual | No exception; status becomes `CANCELLED`; `stock['A']` becomes 5 (shipped goods are added back to inventory) |
| Root cause | Wrong guard. `cancel` rejects only `CANCELLED` (`status == 'CANCELLED'`) instead of every state other than `PLACED`. `ship` uses the correct guard. |
| Proposed correction | `if order['status'] != 'PLACED':` |
| Detected by design technique | State-transition table, invalid-transition row SHIPPED × cancel. |
| Fix commit | see `git log --grep "D-03"` |

---

## Non-defects checked

These behaviours were tested and conform to the requirements:

- Negative subtotal raises `ValueError` and zero is valid (P1).
- Discounts do not stack (P4).
- All shipping rules and the 15,000 boundary (S1–S4).
- Rounding down (T2).
- Shipping is based on the original subtotal (T3).
- Every invalid-order partition, with no side effects (O1–O4, O6).
- Unknown IDs raise `KeyError` (L5).
- Cancel restores stock only once (L3).
