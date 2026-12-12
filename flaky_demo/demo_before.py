"""FLAKY (order-dependent) version - for demonstration only.

Cause: all tests share ONE module-level Bookstore object. Each test assumes
it starts from the initial stock of 3, but an earlier test may already
have placed an order, so the outcome depends on test execution order.
"""
from bookstore.orders import Bookstore

SHARED_SHOP = Bookstore({'A': 3})        # shared mutable state (the defect)


def test_new_store_has_full_stock():
    assert SHARED_SHOP.stock['A'] == 3


def test_place_order_reduces_stock():
    SHARED_SHOP.place('O1', 'A', 2, 100)
    assert SHARED_SHOP.stock['A'] == 1


def test_cancel_restores_stock():
    SHARED_SHOP.place('O2', 'A', 1, 100)
    SHARED_SHOP.cancel('O2')
    assert SHARED_SHOP.stock['A'] == 3
