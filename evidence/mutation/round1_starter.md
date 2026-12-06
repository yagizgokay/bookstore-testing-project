# Mutation run: round1_starter

- Suite: `starter` (tests/test_starter.py)
- Code under test: corrected implementation, commit `2b730e2`
- Date: 2026-11-30 10:08 +03, Python 3.12.6
- Counts: {'killed': 2, 'survived': 23, 'equivalent': 1, 'invalid': 1, 'timeout': 0}
- Mutation score = killed / (killed + non-equivalent survived) = 2 / (2 + 23) = **8.0%**

| ID | File:line | Op | Original | Mutant | Outcome | Killing tests |
|---|---|---|---|---|---|---|
| M01 | pricing.py:2 | ROR | `subtotal < 0` | `subtotal <= 0` | survived | – |
| M02 | pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal > 10000` | survived | – |
| M03 | pricing.py:4 | LCR | `premium and subtotal` | `premium or subtotal` | survived | – |
| M04 | pricing.py:5 | CRP | `return 15` | `return 10` | survived | – |
| M05 | pricing.py:8 | LCR | `if coupon:` | `if not coupon:` | survived | – |
| M06 | pricing.py:14 | ROR | `subtotal < 0` | `subtotal <= 0` | survived | – |
| M07 | pricing.py:16 | ROR | `subtotal >= 15000` | `subtotal > 15000` | survived | – |
| M08 | pricing.py:19 | CRP | `return 500` | `return 1000` | survived | – |
| M09 | pricing.py:21 | CRP | `return 1500` | `return 1000` | survived | – |
| M10 | pricing.py:26 | AOR | `// 100` | `/ 100` | survived | – |
| M11 | pricing.py:27 | AOR | `subtotal - discount` | `subtotal + discount` | survived | – |
| M12 | orders.py:12 | ROR | `quantity <= 0` | `quantity < 0` | survived | – |
| M13 | orders.py:12 | ROR | `unit_price <= 0` | `unit_price < 0` | survived | – |
| M14 | orders.py:12 | ROR+CRP | `quantity <= 0` | `quantity < 1` | equivalent | – |
| M15 | orders.py:14 | ROR | `quantity > self.stock[sku]` | `quantity >= self.stock[sku]` | survived | – |
| M16 | orders.py:17 | AOR | `-= quantity` | `+= quantity` | killed | test_order_reduces_stock |
| M17 | orders.py:24 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | – |
| M18 | orders.py:30 | ROR | `!= 'PLACED'` | `== 'PLACED'` | survived | – |
| M19 | orders.py:32 | AOR | `+= order['quantity']` | `-= order['quantity']` | survived | – |
| M20 | orders.py:10 | LCR | `order_id in self.orders` | `order_id not in self.orders` | killed | test_order_reduces_stock |
| M21 | pricing.py:4 | ROR | `subtotal >= 10000` | `subtotal => 10000` | invalid | build/collection error: tests/test_starter.py |
| M22 | pricing.py:4 | CRP | `10000` | `9999` | survived | – |
| M23 | pricing.py:16 | CRP | `15000` | `14999` | survived | – |
| M24 | pricing.py:2 | CRP | `subtotal < 0` | `subtotal < -1` | survived | – |
| M25 | orders.py:18 | CRP | `'quantity': quantity` | `'quantity': 1` | survived | – |
| M26 | orders.py:33 | CRP | `'CANCELLED'` | `'SHIPPED'` | survived | – |
| M27 | orders.py:16 | AOR | `quantity * unit_price` | `quantity + unit_price` | survived | – |
