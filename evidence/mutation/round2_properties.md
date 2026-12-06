# Mutation run: round2_properties

- Suite: `properties` (tests/test_properties.py)
- Code under test: corrected implementation, commit `1b68ab7`
- Date: 2026-11-30 10:29 +03, Python 3.12.6
- Counts: {'killed': 25, 'survived': 0, 'equivalent': 1, 'invalid': 1, 'timeout': 0}
- Mutation score = killed / (killed + non-equivalent survived) = 25 / (25 + 0) = **100.0%**

| ID | File:line | Op | Original | Mutant | Outcome | Killing tests |
|---|---|---|---|---|---|---|
| M01 | pricing.py:2 | ROR | `subtotal < 0` | `subtotal <= 0` | killed | test_PB_P2_rate_is_monotonic_in_subtotal<br>test_PB_P3_non_premium_rate_independent_of_subtotal<br>test_PB_P4_premium_discount_ignores_coupon<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_T2_discount_is_rounded_down_and_bounded<br>test_PB_discount_matches_specification |
| M02 | pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal > 10000` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_discount_matches_specification |
| M03 | pricing.py:4 | LCR | `premium and subtotal` | `premium or subtotal` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_P3_non_premium_rate_independent_of_subtotal<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_discount_matches_specification |
| M04 | pricing.py:5 | CRP | `return 15` | `return 10` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_discount_matches_specification |
| M05 | pricing.py:8 | LCR | `if coupon:` | `if not coupon:` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_discount_matches_specification |
| M06 | pricing.py:14 | ROR | `subtotal < 0` | `subtotal <= 0` | killed | test_PB_S2_premium_shipping_ignores_express<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_T2_discount_is_rounded_down_and_bounded<br>test_PB_shipping_matches_specification |
| M07 | pricing.py:16 | ROR | `subtotal >= 15000` | `subtotal > 15000` | killed | test_PB_S1_free_shipping_at_or_above_threshold<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_shipping_matches_specification |
| M08 | pricing.py:19 | CRP | `return 500` | `return 1000` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_S2_premium_shipping_ignores_express<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_shipping_matches_specification |
| M09 | pricing.py:21 | CRP | `return 1500` | `return 1000` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_shipping_matches_specification |
| M10 | pricing.py:26 | AOR | `// 100` | `/ 100` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_T2_discount_is_rounded_down_and_bounded |
| M11 | pricing.py:27 | AOR | `subtotal - discount` | `subtotal + discount` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_T2_discount_is_rounded_down_and_bounded |
| M12 | orders.py:12 | ROR | `quantity <= 0` | `quantity < 0` | killed | test_PB_O6_invalid_order_never_changes_state<br>test_PB_stateful_order_lifecycle::runTest |
| M13 | orders.py:12 | ROR | `unit_price <= 0` | `unit_price < 0` | killed | test_PB_O6_invalid_order_never_changes_state<br>test_PB_stateful_order_lifecycle::runTest |
| M14 | orders.py:12 | ROR+CRP | `quantity <= 0` | `quantity < 1` | equivalent | – |
| M15 | orders.py:14 | ROR | `quantity > self.stock[sku]` | `quantity >= self.stock[sku]` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_O6_invalid_order_never_changes_state<br>test_PB_stateful_order_lifecycle::runTest |
| M16 | orders.py:17 | AOR | `-= quantity` | `+= quantity` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_O6_invalid_order_never_changes_state<br>test_PB_stateful_order_lifecycle::runTest |
| M17 | orders.py:24 | ROR | `!= 'PLACED'` | `== 'PLACED'` | killed | test_PB_stateful_order_lifecycle::runTest |
| M18 | orders.py:30 | ROR | `!= 'PLACED'` | `== 'PLACED'` | killed | test_PB_stateful_order_lifecycle::runTest |
| M19 | orders.py:32 | AOR | `+= order['quantity']` | `-= order['quantity']` | killed | test_PB_stateful_order_lifecycle::runTest |
| M20 | orders.py:10 | LCR | `order_id in self.orders` | `order_id not in self.orders` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_O6_invalid_order_never_changes_state<br>test_PB_stateful_order_lifecycle::runTest |
| M21 | pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal => 10000` | invalid | build/collection error: tests/test_properties.py |
| M22 | pricing.py:4 | CRP | `10000` | `9999` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_discount_matches_specification |
| M23 | pricing.py:16 | CRP | `15000` | `14999` | killed | test_PB_S2_premium_shipping_ignores_express<br>test_PB_T1_T2_T3_total_matches_specification<br>test_PB_shipping_matches_specification |
| M24 | pricing.py:2 | CRP | `subtotal < 0` | `subtotal < -1` | killed | test_PB_P1_negative_subtotal_always_raises |
| M25 | orders.py:18 | CRP | `'quantity': quantity` | `'quantity': 1` | killed | test_PB_stateful_order_lifecycle::runTest |
| M26 | orders.py:33 | CRP | `'CANCELLED'` | `'SHIPPED'` | killed | test_PB_stateful_order_lifecycle::runTest |
| M27 | orders.py:16 | AOR | `quantity * unit_price` | `quantity + unit_price` | killed | test_PB_O5_O7_any_quantity_up_to_stock_is_accepted |
