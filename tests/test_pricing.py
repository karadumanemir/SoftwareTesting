"""Systematic test suite for bookstore.pricing.

All test cases are derived strictly from the Authoritative Functional
Requirements (REQ-P1 through REQ-P4) using Equivalence Partitioning (EP),
Boundary Value Analysis (BVA), and Complete/Reduced Decision Tables.
"""

import pytest

from bookstore.pricing import discount_rate, order_total, shipping_fee


# ---------------------------------------------------------------------------
# REQ-P1: Negative subtotals raise ValueError; zero is valid (EP & BVA)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "subtotal",
    [-1, -100, -10000],
    ids=["bva_minus_1", "ep_negative_100", "ep_negative_10000"],
)
def test_discount_rate_negative_subtotal_raises(subtotal):
    """REQ-P1 | EP, BVA: Negative subtotals must raise ValueError in discount_rate."""
    with pytest.raises(ValueError):
        discount_rate(subtotal, False, False)


@pytest.mark.parametrize(
    "subtotal",
    [-1, -100, -15000],
    ids=["bva_minus_1", "ep_negative_100", "ep_negative_15000"],
)
def test_shipping_fee_negative_subtotal_raises(subtotal):
    """REQ-P1 | EP, BVA: Negative subtotals must raise ValueError in shipping_fee."""
    with pytest.raises(ValueError):
        shipping_fee(subtotal, False, False)


@pytest.mark.parametrize(
    "subtotal",
    [-1, -500],
    ids=["bva_minus_1", "ep_negative_500"],
)
def test_order_total_negative_subtotal_raises(subtotal):
    """REQ-P1 | EP, BVA: Negative subtotals must raise ValueError in order_total."""
    with pytest.raises(ValueError):
        order_total(subtotal, False, False, False)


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

@pytest.mark.parametrize(
    "subtotal,premium,coupon,expected_rate",
    [
        # Complete Discount Decision Table (Rules R1 - R8)
        (12000, True, True, 15),    # R1: >=10000, premium, coupon (no stacking)
        (12000, True, False, 15),   # R2: >=10000, premium, no coupon
        (5000, True, True, 10),     # R3: <10000, premium, coupon (no stacking)
        (5000, True, False, 10),    # R4: <10000, premium, no coupon
        (12000, False, True, 5),    # R5: >=10000, non-premium, coupon
        (12000, False, False, 0),   # R6: >=10000, non-premium, no coupon
        (5000, False, True, 5),     # R7: <10000, non-premium, coupon
        (5000, False, False, 0),    # R8: <10000, non-premium, no coupon
    ],
    ids=[
        "DT-D-R1_ge10k_prem_coup",
        "DT-D-R2_ge10k_prem_nocoup",
        "DT-D-R3_lt10k_prem_coup",
        "DT-D-R4_lt10k_prem_nocoup",
        "DT-D-R5_ge10k_nonprem_coup",
        "DT-D-R6_ge10k_nonprem_nocoup",
        "DT-D-R7_lt10k_nonprem_coup",
        "DT-D-R8_lt10k_nonprem_nocoup",
    ],
)
def test_discount_rate_decision_table(subtotal, premium, coupon, expected_rate):
    """REQ-P2 | Decision Table: All 8 rules of the complete discount decision table."""
    assert discount_rate(subtotal, premium, coupon) == expected_rate


@pytest.mark.parametrize(
    "subtotal,expected_rate",
    [
        (0, 10),
        (1, 10),
        (9999, 10),
        (10000, 15),
        (10001, 15),
    ],
    ids=["bva_0", "bva_1", "bva_9999", "bva_10000", "bva_10001"],
)
def test_discount_rate_premium_threshold_boundaries(subtotal, expected_rate):
    """REQ-P2 | BVA: Premium discount threshold exact boundaries (0, 1, 9999, 10000, 10001)."""
    assert discount_rate(subtotal, True, False) == expected_rate
    assert discount_rate(subtotal, True, True) == expected_rate


# ---------------------------------------------------------------------------
# REQ-P3: Shipping Decision Table (all 8 rules) & BVA around 15,000 cents
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "subtotal,premium,express,expected_fee",
    [
        # Complete Shipping Decision Table (Rules R1 - R8)
        (20000, True, True, 0),      # R1: >=15000, premium, express -> free
        (20000, True, False, 0),     # R2: >=15000, premium, standard -> free
        (20000, False, True, 0),     # R3: >=15000, non-premium, express -> free
        (20000, False, False, 0),    # R4: >=15000, non-premium, standard -> free
        (8000, True, True, 500),     # R5: <15000, premium, express -> 500
        (8000, True, False, 500),    # R6: <15000, premium, standard -> 500
        (8000, False, True, 1500),   # R7: <15000, non-premium, express -> 1500
        (8000, False, False, 1000),  # R8: <15000, non-premium, standard -> 1000
    ],
    ids=[
        "DT-S-R1_ge15k_prem_exp",
        "DT-S-R2_ge15k_prem_std",
        "DT-S-R3_ge15k_nonprem_exp",
        "DT-S-R4_ge15k_nonprem_std",
        "DT-S-R5_lt15k_prem_exp",
        "DT-S-R6_lt15k_prem_std",
        "DT-S-R7_lt15k_nonprem_exp",
        "DT-S-R8_lt15k_nonprem_std",
    ],
)
def test_shipping_fee_decision_table(subtotal, premium, express, expected_fee):
    """REQ-P3 | Decision Table: All 8 rules of the complete shipping decision table."""
    assert shipping_fee(subtotal, premium, express) == expected_fee


@pytest.mark.parametrize(
    "subtotal,premium,express,expected_fee",
    [
        (0, False, False, 1000),
        (1, False, True, 1500),
        (14999, False, False, 1000),
        (14999, False, True, 1500),
        (14999, True, False, 500),
        (14999, True, True, 500),
        (15000, False, False, 0),
        (15000, False, True, 0),
        (15000, True, False, 0),
        (15000, True, True, 0),
        (15001, False, True, 0),
    ],
    ids=[
        "bva_0_std",
        "bva_1_exp",
        "bva_14999_std",
        "bva_14999_exp",
        "bva_14999_prem_std",
        "bva_14999_prem_exp",
        "bva_15000_std",
        "bva_15000_exp",
        "bva_15000_prem_std",
        "bva_15000_prem_exp",
        "bva_15001_exp",
    ],
)
def test_shipping_fee_threshold_boundaries(subtotal, premium, express, expected_fee):
    """REQ-P3 | BVA: Free shipping threshold exact boundaries (0, 1, 14999, 15000, 15001)."""
    assert shipping_fee(subtotal, premium, express) == expected_fee


# ---------------------------------------------------------------------------
# REQ-P4: Order Total formula, floor rounding, and pre-discount shipping check
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "subtotal,premium,coupon,express,expected_total",
    [
        # Floor rounding: 9999 * 10% = 999.9 -> floor 999; shipping = 500
        (9999, True, False, False, 9999 - 999 + 500),
        # Floor rounding: 10005 * 15% = 1500.75 -> floor 1500; shipping = 500
        (10005, True, False, False, 10005 - 1500 + 500),
        # Floor rounding: 199 * 5% = 9.95 -> floor 9; shipping = 1000
        (199, False, True, False, 199 - 9 + 1000),
        # Floor rounding: 1 * 10% = 0.1 -> floor 0; shipping = 500
        (1, True, False, False, 1 - 0 + 500),
        # Floor rounding: 14999 * 15% = 2249.85 -> floor 2249; shipping = 500
        (14999, True, True, True, 14999 - 2249 + 500),
    ],
    ids=[
        "floor_9999_10pct",
        "floor_10005_15pct",
        "floor_199_5pct",
        "floor_1_10pct",
        "floor_14999_15pct",
    ],
)
def test_order_total_floor_rounding(subtotal, premium, coupon, express, expected_total):
    """REQ-P4 | EP, BVA: Discount amount must be floored to whole cents."""
    assert order_total(subtotal, premium, coupon, express) == expected_total


@pytest.mark.parametrize(
    "subtotal,premium,coupon,express,expected_total",
    [
        # Original subtotal is 15000 (>=15000 -> free shipping),
        # even though discounted subtotal is 15000 - 2250 = 12750 (<15000).
        (15000, True, False, False, 15000 - 2250 + 0),
        # Original subtotal 15000 with non-premium coupon + express:
        # discounted subtotal is 14250 (<15000), but shipping must still be 0.
        (15000, False, True, True, 15000 - 750 + 0),
        # Original subtotal 16000 with premium 15% -> discounted 13600 (<15000),
        # shipping must still be 0.
        (16000, True, True, True, 16000 - 2400 + 0),
        # Boundary 10000 with premium -> 15% discount = 1500, shipping = 500
        (10000, True, False, False, 10000 - 1500 + 500),
        # Boundary 10001 with premium -> 15% floor = 1500, shipping = 500
        (10001, True, False, False, 10001 - 1500 + 500),
        # Boundary 15001 non-premium no coupon express -> 0% discount, free shipping
        (15001, False, False, True, 15001),
    ],
    ids=[
        "pre_discount_ship_15000_prem",
        "pre_discount_ship_15000_nonprem_coup_exp",
        "pre_discount_ship_16000_prem",
        "bva_10000_prem_total",
        "bva_10001_prem_total",
        "bva_15001_nonprem_exp_total",
    ],
)
def test_order_total_shipping_uses_original_subtotal(
    subtotal, premium, coupon, express, expected_total
):
    """REQ-P4 | BVA, Decision Table: Shipping eligibility must use original subtotal before discount."""
    assert order_total(subtotal, premium, coupon, express) == expected_total
