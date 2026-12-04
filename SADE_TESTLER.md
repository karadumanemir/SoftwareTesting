# Sadeleştirilmiş Test Paketi (`SADE_TESTLER.md`)

Bu dosya, `tests/test_pricing.py` (52 senaryo) ve `tests/test_orders.py` (23 senaryo) dosyalarındaki **75 test senaryosunun tamamını** `@pytest.mark.parametrize`, `ids` ve `@pytest.fixture` kullanmadan, her biri kendi başına çalışan sade `def test_...():` fonksiyonları ve `pytest.raises(...)` doğrulamalarıyla tek tek içerir.

---

## 1. Fiyatlandırma Testleri (`tests/test_pricing.py` — 52 Test)

```python
import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# ---------------------------------------------------------------------------
# REQ-P1: Negative subtotals raise ValueError; zero is valid (EP & BVA)
# ---------------------------------------------------------------------------

def test_discount_rate_negative_subtotal_bva_minus_1():
    """REQ-P1 | EP, BVA: Negative subtotal (-1) must raise ValueError in discount_rate."""
    with pytest.raises(ValueError):
        discount_rate(-1, False, False)


def test_discount_rate_negative_subtotal_ep_minus_100():
    """REQ-P1 | EP, BVA: Negative subtotal (-100) must raise ValueError in discount_rate."""
    with pytest.raises(ValueError):
        discount_rate(-100, False, False)


def test_discount_rate_negative_subtotal_ep_minus_10000():
    """REQ-P1 | EP, BVA: Negative subtotal (-10000) must raise ValueError in discount_rate."""
    with pytest.raises(ValueError):
        discount_rate(-10000, False, False)


def test_shipping_fee_negative_subtotal_bva_minus_1():
    """REQ-P1 | EP, BVA: Negative subtotal (-1) must raise ValueError in shipping_fee."""
    with pytest.raises(ValueError):
        shipping_fee(-1, False, False)


def test_shipping_fee_negative_subtotal_ep_minus_100():
    """REQ-P1 | EP, BVA: Negative subtotal (-100) must raise ValueError in shipping_fee."""
    with pytest.raises(ValueError):
        shipping_fee(-100, False, False)


def test_shipping_fee_negative_subtotal_ep_minus_15000():
    """REQ-P1 | EP, BVA: Negative subtotal (-15000) must raise ValueError in shipping_fee."""
    with pytest.raises(ValueError):
        shipping_fee(-15000, False, False)


def test_order_total_negative_subtotal_bva_minus_1():
    """REQ-P1 | EP, BVA: Negative subtotal (-1) must raise ValueError in order_total."""
    with pytest.raises(ValueError):
        order_total(-1, False, False, False)


def test_order_total_negative_subtotal_ep_minus_500():
    """REQ-P1 | EP, BVA: Negative subtotal (-500) must raise ValueError in order_total."""
    with pytest.raises(ValueError):
        order_total(-500, False, False, False)


def test_zero_subtotal_is_valid_across_pricing_functions():
    """REQ-P1, REQ-P2, REQ-P3, REQ-P4 | BVA: Zero subtotal is valid and computes expected outputs."""
    assert discount_rate(0, False, False) == 0
    assert discount_rate(0, True, False) == 10
    assert shipping_fee(0, False, False) == 1000
    assert shipping_fee(0, True, False) == 500
    assert order_total(0, False, False, False) == 1000
    assert order_total(0, True, True, True) == 500


# ---------------------------------------------------------------------------
# REQ-P2: Discount Decision Table (all 8 rules) & BVA around 10,000 cents
# ---------------------------------------------------------------------------

def test_discount_rate_dt_r1_ge10k_prem_coup():
    """REQ-P2 | Decision Table (DT-D-R1): >=10000, premium, coupon -> 15% (no stacking)."""
    assert discount_rate(12000, True, True) == 15


def test_discount_rate_dt_r2_ge10k_prem_nocoup():
    """REQ-P2 | Decision Table (DT-D-R2): >=10000, premium, no coupon -> 15%."""
    assert discount_rate(12000, True, False) == 15


def test_discount_rate_dt_r3_lt10k_prem_coup():
    """REQ-P2 | Decision Table (DT-D-R3): <10000, premium, coupon -> 10% (no stacking)."""
    assert discount_rate(5000, True, True) == 10


def test_discount_rate_dt_r4_lt10k_prem_nocoup():
    """REQ-P2 | Decision Table (DT-D-R4): <10000, premium, no coupon -> 10%."""
    assert discount_rate(5000, True, False) == 10


def test_discount_rate_dt_r5_ge10k_nonprem_coup():
    """REQ-P2 | Decision Table (DT-D-R5): >=10000, non-premium, coupon -> 5%."""
    assert discount_rate(12000, False, True) == 5


def test_discount_rate_dt_r6_ge10k_nonprem_nocoup():
    """REQ-P2 | Decision Table (DT-D-R6): >=10000, non-premium, no coupon -> 0%."""
    assert discount_rate(12000, False, False) == 0


def test_discount_rate_dt_r7_lt10k_nonprem_coup():
    """REQ-P2 | Decision Table (DT-D-R7): <10000, non-premium, coupon -> 5%."""
    assert discount_rate(5000, False, True) == 5


def test_discount_rate_dt_r8_lt10k_nonprem_nocoup():
    """REQ-P2 | Decision Table (DT-D-R8): <10000, non-premium, no coupon -> 0%."""
    assert discount_rate(5000, False, False) == 0


def test_discount_rate_premium_threshold_bva_0():
    """REQ-P2 | BVA: Premium discount threshold exact boundary subtotal=0 -> 10%."""
    assert discount_rate(0, True, False) == 10
    assert discount_rate(0, True, True) == 10


def test_discount_rate_premium_threshold_bva_1():
    """REQ-P2 | BVA: Premium discount threshold exact boundary subtotal=1 -> 10%."""
    assert discount_rate(1, True, False) == 10
    assert discount_rate(1, True, True) == 10


def test_discount_rate_premium_threshold_bva_9999():
    """REQ-P2 | BVA: Premium discount threshold exact boundary subtotal=9999 -> 10%."""
    assert discount_rate(9999, True, False) == 10
    assert discount_rate(9999, True, True) == 10


def test_discount_rate_premium_threshold_bva_10000():
    """REQ-P2 | BVA: Premium discount threshold exact boundary subtotal=10000 -> 15%."""
    assert discount_rate(10000, True, False) == 15
    assert discount_rate(10000, True, True) == 15


def test_discount_rate_premium_threshold_bva_10001():
    """REQ-P2 | BVA: Premium discount threshold exact boundary subtotal=10001 -> 15%."""
    assert discount_rate(10001, True, False) == 15
    assert discount_rate(10001, True, True) == 15


# ---------------------------------------------------------------------------
# REQ-P3: Shipping Decision Table (all 8 rules) & BVA around 15,000 cents
# ---------------------------------------------------------------------------

def test_shipping_fee_dt_r1_ge15k_prem_exp():
    """REQ-P3 | Decision Table (DT-S-R1): >=15000, premium, express -> 0."""
    assert shipping_fee(20000, True, True) == 0


def test_shipping_fee_dt_r2_ge15k_prem_std():
    """REQ-P3 | Decision Table (DT-S-R2): >=15000, premium, standard -> 0."""
    assert shipping_fee(20000, True, False) == 0


def test_shipping_fee_dt_r3_ge15k_nonprem_exp():
    """REQ-P3 | Decision Table (DT-S-R3): >=15000, non-premium, express -> 0."""
    assert shipping_fee(20000, False, True) == 0


def test_shipping_fee_dt_r4_ge15k_nonprem_std():
    """REQ-P3 | Decision Table (DT-S-R4): >=15000, non-premium, standard -> 0."""
    assert shipping_fee(20000, False, False) == 0


def test_shipping_fee_dt_r5_lt15k_prem_exp():
    """REQ-P3 | Decision Table (DT-S-R5): <15000, premium, express -> 500."""
    assert shipping_fee(8000, True, True) == 500


def test_shipping_fee_dt_r6_lt15k_prem_std():
    """REQ-P3 | Decision Table (DT-S-R6): <15000, premium, standard -> 500."""
    assert shipping_fee(8000, True, False) == 500


def test_shipping_fee_dt_r7_lt15k_nonprem_exp():
    """REQ-P3 | Decision Table (DT-S-R7): <15000, non-premium, express -> 1500."""
    assert shipping_fee(8000, False, True) == 1500


def test_shipping_fee_dt_r8_lt15k_nonprem_std():
    """REQ-P3 | Decision Table (DT-S-R8): <15000, non-premium, standard -> 1000."""
    assert shipping_fee(8000, False, False) == 1000


def test_shipping_fee_threshold_bva_0_std():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=0 (standard) -> 1000."""
    assert shipping_fee(0, False, False) == 1000


def test_shipping_fee_threshold_bva_1_exp():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=1 (express) -> 1500."""
    assert shipping_fee(1, False, True) == 1500


def test_shipping_fee_threshold_bva_14999_std():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=14999 (standard) -> 1000."""
    assert shipping_fee(14999, False, False) == 1000


def test_shipping_fee_threshold_bva_14999_exp():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=14999 (express) -> 1500."""
    assert shipping_fee(14999, False, True) == 1500


def test_shipping_fee_threshold_bva_14999_prem_std():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=14999 (premium, standard) -> 500."""
    assert shipping_fee(14999, True, False) == 500


def test_shipping_fee_threshold_bva_14999_prem_exp():
    """REQ-P3 | BVA: Shipping threshold boundary subtotal=14999 (premium, express) -> 500."""
    assert shipping_fee(14999, True, True) == 500


def test_shipping_fee_threshold_bva_15000_std():
    """REQ-P3 | BVA: Free shipping threshold boundary subtotal=15000 (standard) -> 0."""
    assert shipping_fee(15000, False, False) == 0


def test_shipping_fee_threshold_bva_15000_exp():
    """REQ-P3 | BVA: Free shipping threshold boundary subtotal=15000 (express) -> 0."""
    assert shipping_fee(15000, False, True) == 0


def test_shipping_fee_threshold_bva_15000_prem_std():
    """REQ-P3 | BVA: Free shipping threshold boundary subtotal=15000 (premium, standard) -> 0."""
    assert shipping_fee(15000, True, False) == 0


def test_shipping_fee_threshold_bva_15000_prem_exp():
    """REQ-P3 | BVA: Free shipping threshold boundary subtotal=15000 (premium, express) -> 0."""
    assert shipping_fee(15000, True, True) == 0


def test_shipping_fee_threshold_bva_15001_exp():
    """REQ-P3 | BVA: Free shipping threshold boundary subtotal=15001 (express) -> 0."""
    assert shipping_fee(15001, False, True) == 0


# ---------------------------------------------------------------------------
# REQ-P4: Order Total formula, floor rounding, and pre-discount shipping check
# ---------------------------------------------------------------------------

def test_order_total_floor_9999_10pct():
    """REQ-P4 | EP, BVA: Floor rounding 9999 * 10% = 999.9 -> 999; shipping = 500."""
    assert order_total(9999, True, False, False) == 9999 - 999 + 500


def test_order_total_floor_10005_15pct():
    """REQ-P4 | EP, BVA: Floor rounding 10005 * 15% = 1500.75 -> 1500; shipping = 500."""
    assert order_total(10005, True, False, False) == 10005 - 1500 + 500


def test_order_total_floor_199_5pct():
    """REQ-P4 | EP, BVA: Floor rounding 199 * 5% = 9.95 -> 9; shipping = 1000."""
    assert order_total(199, False, True, False) == 199 - 9 + 1000


def test_order_total_floor_1_10pct():
    """REQ-P4 | EP, BVA: Floor rounding 1 * 10% = 0.1 -> 0; shipping = 500."""
    assert order_total(1, True, False, False) == 1 - 0 + 500


def test_order_total_floor_14999_15pct():
    """REQ-P4 | EP, BVA: Floor rounding 14999 * 15% = 2249.85 -> 2249; shipping = 500."""
    assert order_total(14999, True, True, True) == 14999 - 2249 + 500


def test_order_total_pre_discount_ship_15000_prem():
    """REQ-P4 | BVA, Decision Table: Shipping uses original subtotal 15000 (>=15000 -> free) even though discounted is 12750."""
    assert order_total(15000, True, False, False) == 15000 - 2250 + 0


def test_order_total_pre_discount_ship_15000_nonprem_coup_exp():
    """REQ-P4 | BVA, Decision Table: Shipping uses original subtotal 15000 (>=15000 -> free) even though discounted is 14250."""
    assert order_total(15000, False, True, True) == 15000 - 750 + 0


def test_order_total_pre_discount_ship_16000_prem():
    """REQ-P4 | BVA, Decision Table: Shipping uses original subtotal 16000 (>=15000 -> free) even though discounted is 13600."""
    assert order_total(16000, True, True, True) == 16000 - 2400 + 0


def test_order_total_bva_10000_prem():
    """REQ-P4 | BVA, Decision Table: Boundary 10000 with premium -> 15% discount=1500, shipping=500."""
    assert order_total(10000, True, False, False) == 10000 - 1500 + 500


def test_order_total_bva_10001_prem():
    """REQ-P4 | BVA, Decision Table: Boundary 10001 with premium -> 15% floor=1500, shipping=500."""
    assert order_total(10001, True, False, False) == 10001 - 1500 + 500


def test_order_total_bva_15001_nonprem_exp():
    """REQ-P4 | BVA, Decision Table: Boundary 15001 non-premium no coupon express -> 0% discount, free shipping."""
    assert order_total(15001, False, False, True) == 15001
```

---

## 2. Stok ve Sipariş Yaşam Döngüsü Testleri (`tests/test_orders.py` — 23 Test)

```python
import pytest

from bookstore.orders import Bookstore


# ---------------------------------------------------------------------------
# REQ-O1: Order Validation (EP & BVA) + State Invariance on Failure
# ---------------------------------------------------------------------------

def test_place_invalid_quantity_bva_minus_1():
    """REQ-O1 | EP, BVA: Negative quantity (-1) raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-INV-QTY", "BOOK-A", -1, 1000)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_quantity_bva_0():
    """REQ-O1 | EP, BVA: Zero quantity (0) raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-INV-QTY", "BOOK-A", 0, 1000)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_unit_price_bva_minus_1():
    """REQ-O1 | EP, BVA: Negative unit_price (-1) raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-INV-PRICE", "BOOK-A", 1, -1)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_invalid_unit_price_bva_0():
    """REQ-O1 | EP, BVA: Zero unit_price (0) raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-INV-PRICE", "BOOK-A", 1, 0)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_unknown_sku_raises_and_preserves_state():
    """REQ-O1 | EP: Unknown SKU raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-UNK-SKU", "NO-SUCH-SKU", 1, 1000)

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_place_zero_stock_sku_raises_and_preserves_state():
    """REQ-O1 | BVA: Ordering from a SKU with stock=0 raises ValueError."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-ZERO-STK", "BOOK-ZERO", 1, 1000)

    assert shop.stock["BOOK-ZERO"] == 0
    assert shop.orders == {}


def test_place_quantity_exceeds_stock_raises_and_preserves_state():
    """REQ-O1 | BVA: Ordering qty = stock + 1 raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(ValueError):
        shop.place("O-OVER-STK", "BOOK-A", 6, 1000)

    assert shop.stock["BOOK-A"] == 5
    assert shop.orders == {}


def test_place_duplicate_order_id_in_placed_state_raises_and_preserves_state():
    """REQ-O1 | EP, State Transition: Duplicate order_id (PLACED) raises ValueError without side effects."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O1", "BOOK-A", 2, 1000)
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    with pytest.raises(ValueError):
        shop.place("O1", "BOOK-A", 1, 500)

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_in_shipped_state_raises_and_preserves_state():
    """REQ-O1 | State Transition: Duplicate order_id (SHIPPED) raises ValueError without side effects."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O1", "BOOK-A", 2, 1000)
    shop.ship("O1")
    stock_before = dict(shop.stock)
    order_before = dict(shop.orders["O1"])

    with pytest.raises(ValueError):
        shop.place("O1", "BOOK-A", 1, 500)

    assert shop.stock == stock_before
    assert shop.orders["O1"] == order_before


def test_place_duplicate_order_id_in_cancelled_state_raises_and_preserves_state():
    """REQ-O1 | State Transition: Duplicate order_id (CANCELLED) raises ValueError without side effects."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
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

def test_place_minimum_valid_quantity_and_unit_price():
    """REQ-O1, REQ-O2 | BVA: qty=1 and unit_price=1 succeed and compute correct total."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-MIN", "BOOK-A", 1, 1)

    assert total == 1001  # subtotal=1, discount=0, standard shipping=1000
    assert shop.stock["BOOK-A"] == 4
    assert shop.orders["O-MIN"] == {
        "sku": "BOOK-A",
        "quantity": 1,
        "total": 1001,
        "status": "PLACED",
    }


def test_place_quantity_equal_to_stock_minus_one():
    """REQ-O1, REQ-O2 | BVA: Ordering qty = stock - 1 leaves 1 unit in stock."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-STK-MINUS-1", "BOOK-A", 4, 2500, premium=True)

    # subtotal = 10000 -> 15% discount = 1500, premium shipping = 500 -> total = 9000
    assert total == 9000
    assert shop.stock["BOOK-A"] == 1
    assert shop.orders["O-STK-MINUS-1"]["status"] == "PLACED"
    assert shop.orders["O-STK-MINUS-1"]["total"] == 9000


def test_place_quantity_exactly_equal_to_stock_permitted():
    """REQ-O1, REQ-O2 | BVA: Ordering qty == stock is permitted and depletes stock to 0."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-EXACT-STK", "BOOK-A", 5, 3000, coupon=True, express=True)

    # subtotal = 15000 -> 5% discount = 750, free shipping (orig subtotal >= 15000) -> 14250
    assert total == 14250
    assert shop.stock["BOOK-A"] == 0
    assert shop.orders["O-EXACT-STK"]["status"] == "PLACED"
    assert shop.orders["O-EXACT-STK"]["total"] == 14250


def test_place_single_unit_stock_exact_match():
    """REQ-O1, REQ-O2 | BVA: Ordering qty=1 when stock=1 succeeds and leaves stock=0."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    total = shop.place("O-ONE", "BOOK-ONE", 1, 2000, express=True)

    # subtotal = 2000 -> 0% discount, express shipping = 1500 -> total = 3500
    assert total == 3500
    assert shop.stock["BOOK-ONE"] == 0
    assert shop.orders["O-ONE"]["status"] == "PLACED"


# ---------------------------------------------------------------------------
# REQ-O3: Valid State Transitions (PLACED -> SHIPPED, PLACED -> CANCELLED)
# ---------------------------------------------------------------------------

def test_ship_placed_order_transitions_to_shipped_without_stock_change():
    """REQ-O3 | State Transition: PLACED -> SHIPPED keeps stock reduced."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-SHIP", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.ship("O-SHIP")

    assert shop.orders["O-SHIP"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 2


def test_cancel_placed_order_transitions_to_cancelled_and_restores_stock():
    """REQ-O3 | State Transition: PLACED -> CANCELLED restores reserved stock exactly once."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CAN", "BOOK-A", 3, 2000)
    assert shop.stock["BOOK-A"] == 2

    shop.cancel("O-CAN")

    assert shop.orders["O-CAN"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


# ---------------------------------------------------------------------------
# REQ-O4: Terminal States, Invalid Transitions, and Unknown Order IDs
# ---------------------------------------------------------------------------

def test_ship_unknown_order_raises_key_error():
    """REQ-O4 | State Transition: Shipping a non-existent order_id raises KeyError."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(KeyError):
        shop.ship("UNKNOWN-ID")

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_cancel_unknown_order_raises_key_error():
    """REQ-O4 | State Transition: Cancelling a non-existent order_id raises KeyError."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})

    with pytest.raises(KeyError):
        shop.cancel("UNKNOWN-ID")

    assert shop.stock == {"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1}
    assert shop.orders == {}


def test_ship_already_shipped_order_raises_value_error():
    """REQ-O4 | State Transition: SHIPPED -> ship raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-S2", "BOOK-A", 2, 2000)
    shop.ship("O-S2")

    with pytest.raises(ValueError):
        shop.ship("O-S2")

    assert shop.orders["O-S2"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_cancel_shipped_order_raises_value_error_and_preserves_stock():
    """REQ-O4 | State Transition: SHIPPED -> cancel raises ValueError and does not restore stock."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-SC", "BOOK-A", 2, 2000)
    shop.ship("O-SC")

    with pytest.raises(ValueError):
        shop.cancel("O-SC")

    assert shop.orders["O-SC"]["status"] == "SHIPPED"
    assert shop.stock["BOOK-A"] == 3


def test_ship_cancelled_order_raises_value_error():
    """REQ-O4 | State Transition: CANCELLED -> ship raises ValueError without modifying state."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CS", "BOOK-A", 2, 2000)
    shop.cancel("O-CS")

    with pytest.raises(ValueError):
        shop.ship("O-CS")

    assert shop.orders["O-CS"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


def test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock():
    """REQ-O3, REQ-O4 | State Transition: CANCELLED -> cancel raises ValueError and must not restock twice."""
    shop = Bookstore({"BOOK-A": 5, "BOOK-ZERO": 0, "BOOK-ONE": 1})
    shop.place("O-CC", "BOOK-A", 2, 2000)
    shop.cancel("O-CC")
    assert shop.stock["BOOK-A"] == 5

    with pytest.raises(ValueError):
        shop.cancel("O-CC")

    assert shop.orders["O-CC"]["status"] == "CANCELLED"
    assert shop.stock["BOOK-A"] == 5


# ---------------------------------------------------------------------------
# Mutation-Driven Isolation Test (kills M13)
# ---------------------------------------------------------------------------

def test_bookstore_defensively_copies_initial_stock_dict():
    """REQ-O1, REQ-O2 | Mutation-driven Isolation Test: Bookstore must isolate internal stock from caller dict."""
    caller_stock = {"BOOK-A": 5}
    store = Bookstore(caller_stock)

    store.place("O-ISO", "BOOK-A", 2, 1000)
    assert store.stock["BOOK-A"] == 3
    assert caller_stock["BOOK-A"] == 5

    caller_stock["BOOK-A"] = 999
    assert store.stock["BOOK-A"] == 3
```
