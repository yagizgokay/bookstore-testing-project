"""REPAIRED version - same three tests, isolated.

Fix: a function-scoped fixture builds a fresh Bookstore for every test,
so no test can observe another test's orders. Outcome no longer depends on
execution order.
"""
import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    return Bookstore({'A': 3})           # fresh object per test


def test_new_store_has_full_stock(shop):
    assert shop.stock['A'] == 3


def test_place_order_reduces_stock(shop):
    shop.place('O1', 'A', 2, 100)
    assert shop.stock['A'] == 1


def test_cancel_restores_stock(shop):
    shop.place('O2', 'A', 1, 100)
    shop.cancel('O2')
    assert shop.stock['A'] == 3
