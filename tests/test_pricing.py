"""Pricing tests derived from docs/test_design.md.

Requirement IDs (P*, S*, T*) and design elements (EP/BVA, decision-table
rules R*/D*/H*) are encoded in test names and parametrize ids.
Expected values come from the brief's requirements, not from the code.
"""
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# ---------------------------------------------------------------------------
# P1: negative subtotal is invalid, zero is valid (EP-S1 / BVA at 0)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("premium", [False, True])
@pytest.mark.parametrize("flag", [False, True])
@pytest.mark.parametrize("subtotal", [-1, -10000])
def test_P1_discount_rate_negative_subtotal_raises(subtotal, premium, flag):
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, flag)


@pytest.mark.parametrize("premium", [False, True])
@pytest.mark.parametrize("express", [False, True])
@pytest.mark.parametrize("subtotal", [-1, -20000])
def test_P1_shipping_fee_negative_subtotal_raises(subtotal, premium, express):
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


@pytest.mark.parametrize("premium,coupon,express", [
    (False, False, False), (True, True, True),
])
def test_P1_order_total_negative_subtotal_raises(premium, coupon, express):
    with pytest.raises(ValueError):
        order_total(-1, premium, coupon, express)


@pytest.mark.parametrize("premium,coupon,expected", [
    pytest.param(True, False, 10, id="BVA0-premium"),
    pytest.param(False, True, 5, id="BVA0-coupon"),
    pytest.param(False, False, 0, id="BVA0-none"),
])
def test_P1_zero_subtotal_is_valid_for_discount(premium, coupon, expected):
    assert discount_rate(0, premium, coupon) == expected


def test_P1_zero_subtotal_is_valid_for_shipping():
    assert shipping_fee(0, False, False) == 1000


# ---------------------------------------------------------------------------
# Discount: complete decision table (R1-R8), P2, P3, P4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    pytest.param(12000, True, True, 15, id="R1-P2-P4"),
    pytest.param(12000, True, False, 15, id="R2-P2"),
    pytest.param(12000, False, True, 5, id="R3-P3"),
    pytest.param(12000, False, False, 0, id="R4-P3"),
    pytest.param(5000, True, True, 10, id="R5-P2-P4"),
    pytest.param(5000, True, False, 10, id="R6-P2"),
    pytest.param(5000, False, True, 5, id="R7-P3"),
    pytest.param(5000, False, False, 0, id="R8-P3"),
])
def test_discount_rate_decision_table(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# BVA around the 10,000 discount threshold (EP-S2 / EP-S3)
@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    pytest.param(9999, True, False, 10, id="BVA-9999-premium-P2"),
    pytest.param(10000, True, False, 15, id="BVA-10000-premium-P2"),
    pytest.param(10001, True, False, 15, id="BVA-10001-premium-P2"),
    pytest.param(10000, True, True, 15, id="BVA-10000-premium-coupon-P4"),
    pytest.param(9999, False, True, 5, id="BVA-9999-coupon-P3"),
    pytest.param(10000, False, True, 5, id="BVA-10000-coupon-P3"),
    pytest.param(10000, False, False, 0, id="BVA-10000-none-P3"),
])
def test_discount_rate_threshold_boundaries(subtotal, premium, coupon, expected):
    assert discount_rate(subtotal, premium, coupon) == expected


# ---------------------------------------------------------------------------
# Shipping: complete decision table (R1-R8), S1-S4
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal,premium,express,expected", [
    pytest.param(20000, True, True, 0, id="R1-S1"),
    pytest.param(20000, True, False, 0, id="R2-S1"),
    pytest.param(20000, False, True, 0, id="R3-S1"),
    pytest.param(20000, False, False, 0, id="R4-S1"),
    pytest.param(5000, True, True, 500, id="R5-S2"),
    pytest.param(5000, True, False, 500, id="R6-S2"),
    pytest.param(5000, False, True, 1500, id="R7-S3"),
    pytest.param(5000, False, False, 1000, id="R8-S4"),
])
def test_shipping_fee_decision_table(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# BVA around the 15,000 shipping threshold (EP-S3 / EP-S4)
@pytest.mark.parametrize("subtotal,premium,express,expected", [
    pytest.param(14999, False, False, 1000, id="BVA-14999-S4"),
    pytest.param(14999, True, False, 500, id="BVA-14999-premium-S2"),
    pytest.param(14999, False, True, 1500, id="BVA-14999-express-S3"),
    pytest.param(15000, False, False, 0, id="BVA-15000-S1"),
    pytest.param(15000, False, True, 0, id="BVA-15000-express-S1"),
    pytest.param(15001, True, True, 0, id="BVA-15001-S1"),
])
def test_shipping_fee_threshold_boundaries(subtotal, premium, express, expected):
    assert shipping_fee(subtotal, premium, express) == expected


# ---------------------------------------------------------------------------
# Order total: T1 (formula), T2 (round down), T3 (original subtotal)
# Expected = subtotal - floor(subtotal * rate / 100) + shipping
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("subtotal,premium,coupon,express,expected", [
    pytest.param(0, False, False, False, 1000, id="T1-zero"),
    pytest.param(5000, False, False, False, 6000, id="T1-D4-H4"),
    pytest.param(5000, False, True, False, 5750, id="T1-D3-H4"),
    pytest.param(5000, True, False, False, 5000, id="T1-D2-H2"),
    pytest.param(12000, False, False, True, 13500, id="T1-D4-H3"),
    pytest.param(10000, True, False, False, 9000, id="T1-D1-H2-BVA10000"),
    pytest.param(10001, True, False, False, 9001, id="T1-T2-D1-BVA10001"),
    pytest.param(12000, True, True, False, 10700, id="T1-P4-no-stacking"),
    pytest.param(20000, True, True, True, 17000, id="T1-D1-H1"),
])
def test_order_total_formula(subtotal, premium, coupon, express, expected):
    assert order_total(subtotal, premium, coupon, express) == expected


@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    # 9999 * 10% = 999.9 -> 999 ; 9999 - 999 + 500
    pytest.param(9999, True, False, 9500, id="T2-premium-999.9"),
    # 1999 * 5% = 99.95 -> 99 ; 1999 - 99 + 1000
    pytest.param(1999, False, True, 2900, id="T2-coupon-99.95"),
    # 14999 * 15% = 2249.85 -> 2249 ; 14999 - 2249 + 500
    pytest.param(14999, True, False, 13250, id="T2-premium-2249.85"),
])
def test_T2_discount_rounded_down(subtotal, premium, coupon, expected):
    assert order_total(subtotal, premium, coupon, False) == expected


@pytest.mark.parametrize("subtotal,premium,coupon,expected", [
    # Discounted amount 14,250 is below 15,000, but shipping stays free.
    pytest.param(15000, False, True, 14250, id="T3-coupon-at-threshold"),
    # Discounted amount 13,600 is below 15,000, but shipping stays free.
    pytest.param(16000, True, False, 13600, id="T3-premium-above-threshold"),
])
def test_T3_shipping_uses_original_subtotal(subtotal, premium, coupon, expected):
    assert order_total(subtotal, premium, coupon, False) == expected
