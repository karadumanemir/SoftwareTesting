"""Repaired deterministic and isolated test demonstration (AFTER repair).

Fixes both root causes shown in test_flaky_before.py:
1. Replaces unseeded random.randint(1, 8) with explicit deterministic boundary
   inputs (valid partition 1..5 and invalid boundary 6 expecting ValueError).
2. Replaces shared module-level Bookstore state with a fresh @pytest.fixture
   per test function so test execution order cannot affect outcomes.
"""

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def isolated_shop():
    """Provides a fresh, isolated Bookstore instance for every test."""
    return Bookstore({"BOOK-A": 5, "BOOK-B": 5})


@pytest.mark.parametrize("qty", [1, 3, 5], ids=["qty_1", "qty_3", "qty_5_exact"])
def test_deterministic_valid_quantities(isolated_shop, qty):
    """Deterministic: tests explicit valid quantities within available stock."""
    total = isolated_shop.place(f"O-DET-{qty}", "BOOK-A", qty, 1000)
    assert total > 0
    assert isolated_shop.stock["BOOK-A"] == 5 - qty


def test_deterministic_excess_quantity_raises(isolated_shop):
    """Deterministic: explicitly verifies qty > stock raises ValueError."""
    with pytest.raises(ValueError):
        isolated_shop.place("O-DET-OVER", "BOOK-A", 6, 1000)
    assert isolated_shop.stock["BOOK-A"] == 5


def test_isolated_step1_consumes_own_stock(isolated_shop):
    """Uses its own fresh fixture instance."""
    isolated_shop.place("O-ISO-1", "BOOK-B", 2, 1000)
    assert isolated_shop.stock["BOOK-B"] == 3


def test_isolated_step2_has_fresh_stock_regardless_of_order(isolated_shop):
    """Uses its own fresh fixture instance; passes in any execution order."""
    isolated_shop.place("O-ISO-2", "BOOK-B", 4, 1000)
    assert isolated_shop.stock["BOOK-B"] == 1
