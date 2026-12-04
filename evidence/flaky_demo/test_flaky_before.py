"""Flaky & order-dependent test demonstration (BEFORE repair).

Located outside tests/ (under evidence/flaky_demo/) so it is never collected by
the production test suite. Demonstrates two common flakiness root causes:
1. Unseeded randomness (non-deterministic pass/fail across identical runs).
2. Shared module-level mutable state (order-dependent failure when run together
   with another test that mutates the shared Bookstore instance).
"""

import random

from bookstore.orders import Bookstore


# Anti-pattern 1: Unseeded randomness in test input generation
def test_random_quantity_order_flaky():
    """Flaky: succeeds when random qty is in 1..5, fails with ValueError when 6..8."""
    shop = Bookstore({"BOOK-A": 5})
    qty = random.randint(1, 8)
    total = shop.place("O-RAND", "BOOK-A", qty, 1000)
    assert total > 0
    assert shop.stock["BOOK-A"] == 5 - qty


# Anti-pattern 2: Shared mutable global state across tests (order-dependent)
SHARED_SHOP = Bookstore({"BOOK-B": 5})


def test_order_dependent_step1_consumes_shared_stock():
    """Mutates SHARED_SHOP stock from 5 down to 3."""
    SHARED_SHOP.place("O-SHARED-1", "BOOK-B", 2, 1000)
    assert SHARED_SHOP.stock["BOOK-B"] == 3


def test_order_dependent_step2_assumes_fresh_stock():
    """Passes if run alone (5 >= 4), fails when run after step1 (3 < 4)."""
    SHARED_SHOP.place("O-SHARED-2", "BOOK-B", 4, 1000)
    assert SHARED_SHOP.stock["BOOK-B"] == 1
