"""Property-based tests (Hypothesis).

Each property is a rule from the brief's requirements that must hold for
*every* input in the stated domain (integer cents, boolean flags, integer
quantities and prices). Hypothesis generates the inputs.

The oracle functions `spec_rate` / `spec_shipping` below are written from the
requirement text (docs/test_design.md section 1), independently of the
implementation.

Determinism: `derandomize=True` makes Hypothesis use a fixed seed derived from
the test, so every run (local and CI) explores the same inputs. This avoids
introducing a flaky test. `database=None` avoids hidden state between runs.
"""
import copy

import pytest
from hypothesis import given, settings, strategies as st
from hypothesis.stateful import (RuleBasedStateMachine, initialize, invariant,
                                 rule)

from bookstore.orders import Bookstore
from bookstore.pricing import discount_rate, order_total, shipping_fee

SETTINGS = settings(max_examples=300, derandomize=True, database=None,
                    deadline=None)

# Input domain from the brief
subtotals = st.integers(min_value=0, max_value=1_000_000)
# Values near the thresholds are generated much more often.
boundary_subtotals = st.one_of(
    subtotals,
    st.integers(min_value=9_990, max_value=10_010),
    st.integers(min_value=14_990, max_value=15_010),
    st.integers(min_value=0, max_value=10),
)
negatives = st.integers(max_value=-1)
flags = st.booleans()


# ---------------------------------------------------------------------------
# Oracle: written from the requirement text, not copied from the code
# ---------------------------------------------------------------------------

def spec_rate(subtotal, premium, coupon):           # P2, P3, P4
    if premium:
        return 15 if subtotal >= 10_000 else 10
    return 5 if coupon else 0


def spec_shipping(subtotal, premium, express):      # S1-S4
    if subtotal >= 15_000:
        return 0
    if premium:
        return 500
    return 1_500 if express else 1_000


def spec_total(subtotal, premium, coupon, express):  # T1, T2, T3
    discount = (subtotal * spec_rate(subtotal, premium, coupon)) // 100
    return subtotal - discount + spec_shipping(subtotal, premium, express)


# ---------------------------------------------------------------------------
# PB-P1: every negative subtotal is rejected (P1)
# ---------------------------------------------------------------------------

@SETTINGS
@given(s=negatives, a=flags, b=flags, c=flags)
def test_PB_P1_negative_subtotal_always_raises(s, a, b, c):
    with pytest.raises(ValueError):
        discount_rate(s, a, b)
    with pytest.raises(ValueError):
        shipping_fee(s, a, b)
    with pytest.raises(ValueError):
        order_total(s, a, b, c)


# ---------------------------------------------------------------------------
# Discount properties (P2, P3, P4)
# ---------------------------------------------------------------------------

@SETTINGS
@given(s=boundary_subtotals, premium=flags, coupon=flags)
def test_PB_discount_matches_specification(s, premium, coupon):
    """Oracle property: P2/P3/P4 for every non-negative subtotal."""
    assert discount_rate(s, premium, coupon) == spec_rate(s, premium, coupon)


@SETTINGS
@given(s=boundary_subtotals)
def test_PB_P4_premium_discount_ignores_coupon(s):
    """Metamorphic: adding a coupon never changes a premium rate."""
    assert discount_rate(s, True, True) == discount_rate(s, True, False)


@SETTINGS
@given(s1=boundary_subtotals, s2=boundary_subtotals, coupon=flags)
def test_PB_P3_non_premium_rate_independent_of_subtotal(s1, s2, coupon):
    assert discount_rate(s1, False, coupon) == discount_rate(s2, False, coupon)


@SETTINGS
@given(s1=boundary_subtotals, s2=boundary_subtotals, premium=flags,
       coupon=flags)
def test_PB_P2_rate_is_monotonic_in_subtotal(s1, s2, premium, coupon):
    lo, hi = sorted((s1, s2))
    assert discount_rate(lo, premium, coupon) <= discount_rate(hi, premium,
                                                               coupon)


# ---------------------------------------------------------------------------
# Shipping properties (S1-S4)
# ---------------------------------------------------------------------------

@SETTINGS
@given(s=boundary_subtotals, premium=flags, express=flags)
def test_PB_shipping_matches_specification(s, premium, express):
    assert shipping_fee(s, premium, express) == spec_shipping(s, premium,
                                                              express)


@SETTINGS
@given(s=st.integers(min_value=15_000, max_value=10**9), premium=flags,
       express=flags)
def test_PB_S1_free_shipping_at_or_above_threshold(s, premium, express):
    assert shipping_fee(s, premium, express) == 0


@SETTINGS
@given(s=st.integers(min_value=0, max_value=14_999))
def test_PB_S2_premium_shipping_ignores_express(s):
    assert shipping_fee(s, True, True) == shipping_fee(s, True, False) == 500


# ---------------------------------------------------------------------------
# Order total properties (T1, T2, T3)
# ---------------------------------------------------------------------------

@SETTINGS
@given(s=boundary_subtotals, premium=flags, coupon=flags, express=flags)
def test_PB_T1_T2_T3_total_matches_specification(s, premium, coupon, express):
    total = order_total(s, premium, coupon, express)
    assert isinstance(total, int)                       # integer cents
    assert total == spec_total(s, premium, coupon, express)


@SETTINGS
@given(s=boundary_subtotals, premium=flags, coupon=flags, express=flags)
def test_PB_T2_discount_is_rounded_down_and_bounded(s, premium, coupon,
                                                    express):
    shipping = shipping_fee(s, premium, express)
    discount = s + shipping - order_total(s, premium, coupon, express)
    rate = discount_rate(s, premium, coupon)
    # floor(s*rate/100) is the unique integer d with d*100 <= s*rate < (d+1)*100
    assert discount * 100 <= s * rate < (discount + 1) * 100
    assert 0 <= discount <= s


# ---------------------------------------------------------------------------
# Order placement properties (O3-O7)
# ---------------------------------------------------------------------------

@SETTINGS
@given(stock=st.integers(min_value=1, max_value=50), data=st.data(),
       price=st.integers(min_value=1, max_value=20_000), premium=flags,
       coupon=flags, express=flags)
def test_PB_O5_O7_any_quantity_up_to_stock_is_accepted(stock, data, price,
                                                       premium, coupon,
                                                       express):
    qty = data.draw(st.integers(min_value=1, max_value=stock), label='qty')
    shop = Bookstore({'A': stock})
    shop.place('O1', 'A', qty, price, premium, coupon, express)
    assert shop.stock['A'] == stock - qty
    assert shop.orders['O1']['status'] == 'PLACED'
    assert shop.orders['O1']['total'] == spec_total(qty * price, premium,
                                                    coupon, express)


@SETTINGS
@given(stock=st.integers(min_value=0, max_value=50),
       qty=st.integers(min_value=-50, max_value=100),
       price=st.integers(min_value=-100, max_value=20_000),
       sku=st.sampled_from(['A', 'Z']))
def test_PB_O6_invalid_order_never_changes_state(stock, qty, price, sku):
    valid = sku == 'A' and 1 <= qty <= stock and price >= 1
    shop = Bookstore({'A': stock})
    before = (copy.deepcopy(shop.stock), copy.deepcopy(shop.orders))
    if valid:
        shop.place('O1', sku, qty, price)
        assert shop.stock['A'] == stock - qty
    else:
        with pytest.raises(ValueError):
            shop.place('O1', sku, qty, price)
        assert (shop.stock, shop.orders) == before


# ---------------------------------------------------------------------------
# Stateful property: random sequences of place/ship/cancel (O1, O6, L1-L5)
# ---------------------------------------------------------------------------

class BookstoreMachine(RuleBasedStateMachine):
    """Compares the Bookstore with a simple model after every operation.

    Invariant (stock conservation): for every SKU,
        current stock + quantity held by PLACED or SHIPPED orders
        == initial stock
    i.e. stock is reserved on place, kept on ship, and returned exactly once
    on cancel.
    """

    @initialize(a=st.integers(0, 10), b=st.integers(0, 10))
    def setup(self, a, b):
        self.initial = {'A': a, 'B': b}
        self.shop = Bookstore(self.initial)
        self.model = {}          # order_id -> (sku, qty, status)

    @rule(oid=st.sampled_from(['O1', 'O2', 'O3', 'O4']),
          sku=st.sampled_from(['A', 'B', 'Z']),
          qty=st.integers(-1, 12), price=st.integers(-1, 3000))
    def place(self, oid, sku, qty, price):
        free = self.initial.get(sku, 0) - self._held(sku)
        ok = (oid not in self.model and sku in self.initial and qty > 0
              and price > 0 and qty <= free)
        if ok:
            self.shop.place(oid, sku, qty, price)
            self.model[oid] = (sku, qty, 'PLACED')
        else:
            with pytest.raises(ValueError):
                self.shop.place(oid, sku, qty, price)

    @rule(oid=st.sampled_from(['O1', 'O2', 'O3', 'O4', 'UNKNOWN']),
          action=st.sampled_from(['ship', 'cancel']))
    def transition(self, oid, action):
        method = getattr(self.shop, action)
        if oid not in self.model:
            with pytest.raises(KeyError):                     # L5
                method(oid)
            return
        sku, qty, status = self.model[oid]
        if status == 'PLACED':                                # L2, L3
            method(oid)
            new = 'SHIPPED' if action == 'ship' else 'CANCELLED'
            self.model[oid] = (sku, qty, new)
        else:                                                 # L1, L4
            with pytest.raises(ValueError):
                method(oid)

    def _held(self, sku):
        return sum(q for s, q, st_ in self.model.values()
                   if s == sku and st_ in ('PLACED', 'SHIPPED'))

    @invariant()
    def statuses_match_model(self):
        assert {k: v['status'] for k, v in self.shop.orders.items()} == \
            {k: v[2] for k, v in self.model.items()}

    @invariant()
    def stock_is_conserved(self):
        for sku, initial in self.initial.items():
            assert self.shop.stock[sku] >= 0
            assert self.shop.stock[sku] + self._held(sku) == initial


BookstoreMachine.TestCase.settings = settings(
    max_examples=200, stateful_step_count=30, derandomize=True,
    database=None, deadline=None)
test_PB_stateful_order_lifecycle = BookstoreMachine.TestCase
