"""Systematic test suite for bookstore.orders.

All test cases are derived strictly from the Authoritative Functional
Requirements (REQ-O1 through REQ-O4) using Equivalence Partitioning (EP),
Boundary Value Analysis (BVA), and State-Transition Testing.
"""

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Fresh Bookstore instance with known initial inventory."""
    return Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})


# ---------------------------------------------------------------------------
# REQ-O1: Order Validation (EP & BVA) + State Invariance on Failure
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("quantity", [-1, 0], ids=["bva_qty_minus_1", "bva_qty_0"])
def test_place_invalid_quantity_raises_and_preserves_state(shop, quantity):
    """REQ-O1 | EP, BVA: Non-positive quantity raises ValueError without modifying state."""
    with pytest.raises(ValueError):
        shop.place("O-INV-QTY", "BOOK-A", quantity, 1000)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


@pytest.mark.parametrize("unit_price", [-1, 0], ids=["bva_price_minus_1", "bva_price_0"])
def test_place_invalid_unit_price_raises_and_preserves_state(shop, unit_price):
    """REQ-O1 | EP, BVA: Non-positive unit_price raises ValueError without modifying state."""
    with pytest.raises(ValueError):
        shop.place("O-INV-PRICE", "BOOK-A", 1, unit_price)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_unknown_sku_raises_and_preserves_state(shop):
    """REQ-O1 | EP: Unknown SKU raises ValueError without modifying state."""
    with pytest.raises(ValueError):
        shop.place("O-UNK-SKU", "NO-SUCH-SKU", 1, 1000)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_zero_stock_sku_raises_and_preserves_state(shop):
    """REQ-O1 | BVA: Ordering from a SKU with stock=0 raises ValueError."""
    with pytest.raises(ValueError):
        shop.place("O-ZERO-STK", "BOOK-ZERO", 1, 1000)

    assert shop.stock["BOOK-ZERO"] == 0
    assert shop.orders == {}


def test_place_quantity_exceeds_stock_raises_and_preserves_state(shop):
    """REQ-O1 | BVA: Ordering qty = stock + 1 raises ValueError without modifying state."""
    with pytest.raises(ValueError):
        shop.place("O-OVER-STK", "BOOK-A", 6, 1000)

    assert shop.stock["BOOK-A"] == 5
    assert shop.orders == {}


def test_place_duplicate_order_id_in_placed_state_raises_and_preserves_state(shop):
    """REQ-O1 | EP, State Transition: Duplicate order_id (PLACED) raises ValueError without side effects."""
    shop.place("O1", "BOOK-A", 2, 1000)
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    with pytest.raises(ValueError):
        shop.place("O1", "BOOK-A", 1, 500)

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_in_shipped_state_raises_and_preserves_state(shop):
    """REQ-O1 | State Transition: Duplicate order_id (SHIPPED) raises ValueError without side effects."""
    shop.place("O1", "BOOK-A", 2, 1000)
    shop.ship("O1")
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    with pytest.raises(ValueError):
        shop.place("O1", "BOOK-A", 1, 500)

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_in_cancelled_state_raises_and_preserves_state(shop):
    """REQ-O1 | State Transition: Duplicate order_id (CANCELLED) raises ValueError without side effects."""
    shop.place("O1", "BOOK-A", 2, 1000)
    shop.cancel("O1")
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    with pytest.raises(ValueError):
        shop.place("O1", "BOOK-A", 1, 500)

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


# ---------------------------------------------------------------------------
# REQ-O1 & REQ-O2: Valid Order Placement Boundaries & Total Calculation
# ---------------------------------------------------------------------------

def test_place_minimum_valid_quantity_and_unit_price(shop):
    """REQ-O1, REQ-O2 | BVA: qty=1 and unit_price=1 succeed and compute correct total."""
    total = shop.place("O-MIN", "BOOK-A", 1, 1)

    assert total == 1001  # subtotal=1, discount=0, standard shipping=1000
    assert shop.stock["BOOK-A"] == 4
    assert shop.orders["O-MIN"] == {
        "sku": "BOOK-A",
        "quantity": 1,
        "total": 1001,
        "status": "PLACED",
    }


def test_place_quantity_equal_to_stock_minus_one(shop):
    """REQ-O1, REQ-O2 | BVA: Ordering qty = stock - 1 leaves 1 unit in stock."""
    total = shop.place("O-STK-MINUS-1", "BOOK-A", 4, 2500, premium=True)

    # subtotal = 10000 -> 15% discount = 1500, premium shipping = 500 -> total = 9000
    assert total == 9000
    assert shop.stock["BOOK-A"] == 1
    assert shop.orders["O-STK-MINUS-1"]["status"] == "PLACED"
    assert shop.orders["O-STK-MINUS-1"]["total"] == 9000


def test_place_quantity_exactly_equal_to_stock_permitted(shop):
    """REQ-O1, REQ-O2 | BVA: Ordering qty == stock is permitted and depletes stock to 0."""
    total = shop.place("O-EXACT-STK", "BOOK-A", 5, 3000, coupon=True, express=True)

    # subtotal = 15000 -> 5% discount = 750, free shipping (orig subtotal >= 15000) -> 14250
    assert total == 14250
    assert shop.stock["BOOK-A"] == 0
    assert shop.orders["O-EXACT-STK"]["status"] == "PLACED"
    assert shop.orders["O-EXACT-STK"]["total"] == 14250


def test_place_single_unit_stock_exact_match(shop):
    """REQ-O1, REQ-O2 | BVA: Ordering qty=1 when stock=1 succeeds and leaves stock=0."""
    total = shop.place("O-ONE", "BOOK-ONE", 1, 2000, express=True)

    # subtotal = 2000 -> 0% discount, express shipping = 1500 -> total = 3500
    assert total == 3500
    assert shop.stock["BOOK-ONE"] == 0
    assert shop.orders["O-ONE"]["status"] == "PLACED"


# ---------------------------------------------------------------------------
# REQ-O3: Valid State Transitions (PLACED -> SHIPPED, PLACED -> CANCELLED)
# ---------------------------------------------------------------------------

def test_ship_placed_order_transitions_to_shipped_without_stock_change(shop):
    """REQ-O3 | State Transition: PLACED -> SHIPPED keeps stock reduced."""
    shop.place("O-SHIP", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.ship("O-SHIP")

    assert shop.orders["O-SHIP"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 2


def test_cancel_placed_order_transitions_to_cancelled_and_restores_stock(shop):
    """REQ-O3 | State Transition: PLACED -> CANCELLED restores reserved stock exactly once."""
    shop.place("O-CAN", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.cancel("O-CAN")

    assert shop.orders["O-CAN"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


# ---------------------------------------------------------------------------
# REQ-O4: Terminal States, Invalid Transitions, and Unknown Order IDs
# ---------------------------------------------------------------------------

def test_ship_unknown_order_raises_key_error(shop):
    """REQ-O4 | State Transition: Shipping a non-existent order_id raises KeyError."""
    with pytest.raises(KeyError):
        shop.ship("UNKNOWN-ID")

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_cancel_unknown_order_raises_key_error(shop):
    """REQ-O4 | State Transition: Cancelling a non-existent order_id raises KeyError."""
    with pytest.raises(KeyError):
        shop.cancel("UNKNOWN-ID")

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_ship_already_shipped_order_raises_value_error(shop):
    """REQ-O4 | State Transition: SHIPPED -> ship raises ValueError without modifying state."""
    shop.place("O-S2", "BOOK-A", 2, 2000)
    shop.ship("O-S2")

    with pytest.raises(ValueError):
        shop.ship("O-S2")

    assert shop.orders["O-S2"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_cancel_shipped_order_raises_value_error_and_preserves_stock(shop):
    """REQ-O4 | State Transition: SHIPPED -> cancel raises ValueError and does not restore stock."""
    shop.place("O-SC", "BOOK-A", 2, 2000)
    shop.ship("O-SC")

    with pytest.raises(ValueError):
        shop.cancel("O-SC")

    assert shop.orders["O-SC"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_ship_cancelled_order_raises_value_error(shop):
    """REQ-O4 | State Transition: CANCELLED -> ship raises ValueError without modifying state."""
    shop.place("O-CS", "BOOK-A", 2, 2000)
    shop.cancel("O-CS")

    with pytest.raises(ValueError):
        shop.ship("O-CS")

    assert shop.orders["O-CS"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


def test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock(shop):
    """REQ-O3, REQ-O4 | State Transition: CANCELLED -> cancel raises ValueError and must not restock twice."""
    shop.place("O-CC", "BOOK-A", 2, 2000)
    shop.cancel("O-CC")
    assert shop.stock["BOOK-A"] == 5

    with pytest.raises(ValueError):
        shop.cancel("O-CC")

    assert shop.orders["O-CC"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


def test_bookstore_defensively_copies_initial_stock_dict():
    """REQ-O1, REQ-O2 | Mutation-driven Isolation Test: Bookstore must isolate internal stock from caller dict."""
    caller_stock = {"BOOK-A": 5}
    store = Bookstore(caller_stock)

    store.place("O-ISO", "BOOK-A", 2, 1000)
    assert store.stock["BOOK-A"] == 3
    assert caller_stock["BOOK-A"] == 5

    caller_stock["BOOK-A"] = 999
    assert store.stock["BOOK-A"] == 3
