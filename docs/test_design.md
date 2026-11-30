# Phase A: Systematic Test Design

The test oracle is Section 4 ("Authoritative functional requirements") of the project brief, not the supplied implementation. Monetary values are integer cents. Inputs are assumed to be booleans for flags, integers for quantities and prices, and strings for order IDs and SKUs. Other input types are out of scope.

## 1. Requirement identifiers

| ID | Requirement (paraphrased from the brief) |
|---|---|
| **P1** | A negative subtotal raises `ValueError`. Zero is a valid subtotal. |
| **P2** | Premium customers get 15% discount when subtotal ≥ 10,000, otherwise 10%. |
| **P3** | Non-premium customers get 5% with a coupon, otherwise 0%. |
| **P4** | Premium and coupon discounts do not stack. |
| **S1** | Shipping is free when subtotal ≥ 15,000. |
| **S2** | Below 15,000, premium shipping costs 500. |
| **S3** | Below 15,000, non-premium express shipping costs 1,500. |
| **S4** | Below 15,000, all other shipping costs 1,000. |
| **T1** | Order total = subtotal − discount + shipping. |
| **T2** | The discount amount is rounded down to whole cents. |
| **T3** | Shipping eligibility is based on the original (pre-discount) subtotal. |
| **O1** | A new order needs a unique order ID. |
| **O2** | A new order needs an existing SKU. |
| **O3** | A new order needs a positive quantity. |
| **O4** | A new order needs a positive unit price. |
| **O5** | A new order needs sufficient stock. Ordering exactly the available stock is allowed. |
| **O6** | An invalid order raises `ValueError` and changes neither inventory nor orders. |
| **O7** | A successful order decreases stock by its quantity, stores its calculated total and gets status PLACED. |
| **L1** | Only PLACED orders can be shipped or cancelled. |
| **L2** | Shipping sets status to SHIPPED and leaves stock unchanged. |
| **L3** | Cancelling sets status to CANCELLED and restores the reserved stock exactly once. |
| **L4** | SHIPPED and CANCELLED are terminal. An invalid transition raises `ValueError` and changes neither state nor inventory. |
| **L5** | Shipping or cancelling an unknown order ID raises `KeyError`. |

## 2. Equivalence partitions and boundary values

### 2.1 Subtotal (discount and shipping)

| Partition | Range (cents) | Validity | Relevant to |
|---|---|---|---|
| EP-S1 | subtotal < 0 | invalid → `ValueError` | P1 |
| EP-S2 | 0 ≤ subtotal ≤ 9,999 | valid: below the discount threshold | P2, S2–S4 |
| EP-S3 | 10,000 ≤ subtotal ≤ 14,999 | valid: at or above the discount threshold, below the shipping threshold | P2, S2–S4 |
| EP-S4 | subtotal ≥ 15,000 | valid: free shipping | P2, S1 |

Boundary values come from two thresholds and the zero boundary:

| Boundary | Values tested | Reason |
|---|---|---|
| Zero | −1, 0, 1 | lowest valid value, and the first invalid value just below it |
| Discount threshold (10,000) | 9,999, 10,000, 10,001 | premium discount changes from 10% to 15% |
| Shipping threshold (15,000) | 14,999, 15,000, 15,001 | shipping becomes free |

### 2.2 Quantity (with stock = N, N > 0)

| Partition | Range | Validity | Boundary values |
|---|---|---|---|
| EP-Q1 | quantity ≤ 0 | invalid (O3) | −1, 0 |
| EP-Q2 | 1 ≤ quantity ≤ N | valid | 1, N − 1, N |
| EP-Q3 | quantity > N | invalid (O5) | N + 1 |

### 2.3 Unit price

| Partition | Range | Validity | Boundary values |
|---|---|---|---|
| EP-U1 | unit_price ≤ 0 | invalid (O4) | −1, 0 |
| EP-U2 | unit_price ≥ 1 | valid | 1 |

### 2.4 Stock (initial stock is a non-negative integer)

| Partition | Value | Expected |
|---|---|---|
| EP-K1 | stock = 0 | every order for that SKU is rejected (O5) |
| EP-K2 | stock > 0 | orders up to and including the stock level are accepted (O5) |

### 2.5 SKU and order ID

| Partition | Validity |
|---|---|
| SKU present in inventory | valid |
| SKU absent from inventory | invalid (O2) |
| Order ID not yet used | valid |
| Order ID already used, whatever its status | invalid (O1) |

## 3. Decision tables

Conditions use the threshold condition and two Boolean flags. A negative subtotal is handled separately (P1): it raises `ValueError` before any rule applies, so it is not a column.

### 3.1 Discount rate: complete table (2³ = 8 rules)

| Condition / Action | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| C1: subtotal ≥ 10,000 | T | T | T | T | F | F | F | F |
| C2: premium | T | T | F | F | T | T | F | F |
| C3: coupon | T | F | T | F | T | F | T | F |
| **Rate (%)** | 15 | 15 | 5 | 0 | 10 | 10 | 5 | 0 |

### 3.2 Discount rate: reduced table

| Condition / Action | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| C1: subtotal ≥ 10,000 | T | F | – | – |
| C2: premium | T | T | F | F |
| C3: coupon | – | – | T | F |
| **Rate (%)** | 15 | 10 | 5 | 0 |
| Merged from | R1, R2 | R5, R6 | R3, R7 | R4, R8 |

How the rules were reduced:
- **D1 and D2:** Coupon is a don't-care for premium customers because discounts do not stack (P4). R1 and R2 differ only in C3 and have the same action, as do R5 and R6.
- **D3 and D4:** The threshold is a don't-care for non-premium customers, because P3 does not mention the subtotal. R3 and R7 differ only in C1, as do R4 and R8.
- The reduced table still has a rule for all 8 combinations, and the rules do not overlap.

### 3.3 Shipping fee: complete table (2³ = 8 rules)

| Condition / Action | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 |
|---|---|---|---|---|---|---|---|---|
| C1: subtotal ≥ 15,000 | T | T | T | T | F | F | F | F |
| C2: premium | T | T | F | F | T | T | F | F |
| C3: express | T | F | T | F | T | F | T | F |
| **Fee (cents)** | 0 | 0 | 0 | 0 | 500 | 500 | 1,500 | 1,000 |

### 3.4 Shipping fee: reduced table

| Condition / Action | H1 | H2 | H3 | H4 |
|---|---|---|---|---|
| C1: subtotal ≥ 15,000 | T | F | F | F |
| C2: premium | – | T | F | F |
| C3: express | – | – | T | F |
| **Fee (cents)** | 0 | 500 | 1,500 | 1,000 |
| Merged from | R1–R4 | R5, R6 | R7 | R8 |

How the rules were reduced:
- **H1:** Above the threshold shipping is always free (S1), so both flags are don't-cares and R1–R4 merge.
- **H2:** Below the threshold, premium shipping is 500 whether or not express is chosen (S2), so express is a don't-care.
- **H3 and H4:** These cannot be reduced, because express changes the fee for non-premium customers (S3, S4).

## 4. State-transition design (order lifecycle)

States: `∅` (the order ID does not exist), `PLACED`, `SHIPPED`, `CANCELLED`. Events: `place`, `ship`, `cancel`.

### 4.1 State-transition table

| Current state | Event | Guard | Next state | Side effect / expected result | Req. |
|---|---|---|---|---|---|
| ∅ | place | valid order | PLACED | stock −= qty, total stored | O7 |
| ∅ | place | invalid order | ∅ | `ValueError`, nothing changed | O6 |
| ∅ | ship | – | ∅ | `KeyError` | L5 |
| ∅ | cancel | – | ∅ | `KeyError` | L5 |
| PLACED | place (same ID) | – | PLACED | `ValueError`, nothing changed | O1, O6 |
| PLACED | ship | – | SHIPPED | stock unchanged | L2 |
| PLACED | cancel | – | CANCELLED | stock += qty, exactly once | L3 |
| SHIPPED | place (same ID) | – | SHIPPED | `ValueError`, nothing changed | O1, O6 |
| SHIPPED | ship | – | SHIPPED | `ValueError`, nothing changed | L1, L4 |
| SHIPPED | cancel | – | SHIPPED | `ValueError`, nothing changed | L1, L4 |
| CANCELLED | place (same ID) | – | CANCELLED | `ValueError`, nothing changed | O1, O6 |
| CANCELLED | ship | – | CANCELLED | `ValueError`, nothing changed | L1, L4 |
| CANCELLED | cancel | – | CANCELLED | `ValueError`, stock not restored again | L3, L4 |

### 4.2 State diagram

```
            place (valid)
    ∅ ───────────────────▶ PLACED ──ship──▶ SHIPPED   (terminal)
                              │
                              └──cancel──▶ CANCELLED (terminal)
```

Every other event in SHIPPED or CANCELLED is an invalid transition, shown in the table above.

## 5. Traceability

Test files and their requirement IDs:

- `tests/test_pricing.py`: P*, S*, T*
- `tests/test_orders.py`: O*, L*

Each test case is tagged in its name, its parametrize `id` or its docstring with the requirement IDs and design element it covers. Examples:
- `D1` is a reduced discount rule.
- `H3` is a reduced shipping rule.
- `BVA` is a boundary value.
- `ST` is a row of the state table.

See `docs/traceability.md` for the full matrix.
