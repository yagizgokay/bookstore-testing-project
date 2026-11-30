"""Inventory and order-lifecycle tests derived from docs/test_design.md.

Requirement IDs (O*, L*) and design elements (EP-Q*, EP-U*, EP-K*, BVA,
ST = state-transition table row) are encoded in names, ids and docstrings.
Every test builds a fresh Bookstore via a function-scoped fixture.
"""
import copy

import pytest

from bookstore.orders import Bookstore

STOCK_A = 5  # N for quantity BVA


@pytest.fixture
def shop():
    """Fresh store per test: A has N=5, B is out of stock, C has 10."""
    return Bookstore({'A': STOCK_A, 'B': 0, 'C': 10})


def snapshot(store):
    return copy.deepcopy(store.stock), copy.deepcopy(store.orders)


# ---------------------------------------------------------------------------
# O7: successful order (EP-Q2, EP-U2)
# ---------------------------------------------------------------------------

def test_O7_successful_order_decreases_stock_and_stores_placed_order(shop):
    shop.place('O1', 'A', 2, 2000)
    assert shop.stock['A'] == 3
    assert shop.stock['C'] == 10  # other SKUs untouched
    order = shop.orders['O1']
    assert order['status'] == 'PLACED'
    assert order['sku'] == 'A'
    assert order['quantity'] == 2
    # subtotal 4,000, no discount, standard shipping 1,000 -> 5,000
    assert order['total'] == 5000


def test_O7_stored_total_applies_pricing_flags(shop):
    # subtotal 3,000, coupon 5% = 150, non-premium express 1,500 -> 4,350
    shop.place('O1', 'C', 3, 1000, coupon=True, express=True)
    assert shop.orders['O1']['total'] == 4350


@pytest.mark.parametrize("quantity,remaining", [
    pytest.param(1, STOCK_A - 1, id="BVA-qty-1"),
    pytest.param(STOCK_A - 1, 1, id="BVA-qty-N-1"),
    pytest.param(STOCK_A, 0, id="BVA-qty-N-exact-stock-O5"),
])
def test_O5_O7_valid_quantity_boundaries(shop, quantity, remaining):
    shop.place('O1', 'A', quantity, 100)
    assert shop.stock['A'] == remaining
    assert shop.orders['O1']['status'] == 'PLACED'


def test_O4_minimum_positive_unit_price_is_accepted(shop):
    """BVA unit_price = 1 (EP-U2): subtotal 1 + shipping 1,000."""
    shop.place('O1', 'A', 1, 1)
    assert shop.orders['O1']['total'] == 1001
    assert shop.stock['A'] == STOCK_A - 1


# ---------------------------------------------------------------------------
# O1-O6: invalid orders raise ValueError and change nothing
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("sku,quantity,unit_price", [
    pytest.param('Z', 1, 100, id="O2-unknown-sku"),
    pytest.param('A', 0, 100, id="O3-BVA-qty-0"),
    pytest.param('A', -1, 100, id="O3-BVA-qty-minus-1"),
    pytest.param('A', 1, 0, id="O4-BVA-price-0"),
    pytest.param('A', 1, -1, id="O4-BVA-price-minus-1"),
    pytest.param('A', STOCK_A + 1, 100, id="O5-BVA-qty-N+1"),
    pytest.param('B', 1, 100, id="O5-EP-K1-zero-stock"),
])
def test_O6_invalid_order_raises_and_changes_nothing(shop, sku, quantity,
                                                    unit_price):
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', sku, quantity, unit_price)
    assert snapshot(shop) == before
    assert 'O1' not in shop.orders


def test_O6_invalid_order_after_valid_one_changes_nothing(shop):
    shop.place('O1', 'A', 2, 100)
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O2', 'A', 4, 100)  # only 3 left
    assert snapshot(shop) == before


@pytest.mark.parametrize("transition", [
    pytest.param(None, id="ST-PLACED-place-dup"),
    pytest.param('ship', id="ST-SHIPPED-place-dup"),
    pytest.param('cancel', id="ST-CANCELLED-place-dup"),
])
def test_O1_duplicate_order_id_rejected_in_every_state(shop, transition):
    shop.place('O1', 'A', 2, 100)
    if transition:
        getattr(shop, transition)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        shop.place('O1', 'C', 1, 100)
    assert snapshot(shop) == before


# ---------------------------------------------------------------------------
# L2, L3: valid transitions from PLACED
# ---------------------------------------------------------------------------

def test_L2_ship_placed_order_sets_shipped_and_keeps_stock(shop):
    """ST: PLACED --ship--> SHIPPED."""
    shop.place('O1', 'A', 2, 100)
    shop.ship('O1')
    assert shop.orders['O1']['status'] == 'SHIPPED'
    assert shop.stock['A'] == 3


def test_L3_cancel_placed_order_sets_cancelled_and_restores_stock(shop):
    """ST: PLACED --cancel--> CANCELLED."""
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    assert shop.orders['O1']['status'] == 'CANCELLED'
    assert shop.stock['A'] == STOCK_A


def test_L3_cancel_restores_only_that_orders_quantity(shop):
    shop.place('O1', 'A', 2, 100)
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O1')
    assert shop.stock['A'] == STOCK_A - 1
    assert shop.orders['O2']['status'] == 'PLACED'


def test_L3_stock_restored_by_cancel_can_be_ordered_again(shop):
    shop.place('O1', 'A', STOCK_A - 1, 100)
    shop.cancel('O1')
    shop.place('O2', 'A', STOCK_A - 1, 100)
    assert shop.stock['A'] == 1


# ---------------------------------------------------------------------------
# L1, L4: invalid transitions from terminal states
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("first,second,status", [
    pytest.param('ship', 'ship', 'SHIPPED', id="ST-SHIPPED-ship"),
    pytest.param('ship', 'cancel', 'SHIPPED', id="ST-SHIPPED-cancel"),
    pytest.param('cancel', 'ship', 'CANCELLED', id="ST-CANCELLED-ship"),
    pytest.param('cancel', 'cancel', 'CANCELLED', id="ST-CANCELLED-cancel"),
])
def test_L1_L4_terminal_state_rejects_transition(shop, first, second, status):
    shop.place('O1', 'A', 2, 100)
    getattr(shop, first)('O1')
    before = snapshot(shop)
    with pytest.raises(ValueError):
        getattr(shop, second)('O1')
    assert shop.orders['O1']['status'] == status
    assert snapshot(shop) == before


def test_L3_double_cancel_restores_stock_exactly_once(shop):
    shop.place('O1', 'A', 2, 100)
    shop.cancel('O1')
    with pytest.raises(ValueError):
        shop.cancel('O1')
    assert shop.stock['A'] == STOCK_A


# ---------------------------------------------------------------------------
# L5: unknown order IDs
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("action", [
    pytest.param('ship', id="ST-none-ship"),
    pytest.param('cancel', id="ST-none-cancel"),
])
def test_L5_unknown_order_id_raises_key_error(shop, action):
    shop.place('O1', 'A', 2, 100)
    before = snapshot(shop)
    with pytest.raises(KeyError):
        getattr(shop, action)('NOPE')
    assert snapshot(shop) == before
