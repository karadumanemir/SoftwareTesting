# Controlled Mutation Experiment Log (Phase B3)

- **Baseline Commit:** `49d3694` (corrected implementation, all 76 expanded tests passing, 100.00% statement coverage and 100.00% branch coverage)
- **Round 2 Commit:** `4486e88` (after adding `test_bookstore_defensively_copies_initial_stock_dict`, 77 expanded tests passing)
- **Commands executed per mutant:**
  - Starter suite: `python -m pytest tests/test_starter.py`
  - Expanded suite: `python -m pytest`
  - Immediate restore after each mutant: `git checkout -- bookstore/`
- **Environment:** Windows (`win32`), Python 3.14.0, pytest 8.4.2

---

## Round 1 — Before Mutation-Driven Additional Test (76 Expanded Tests)

| Mutant ID | File & Line | Operator Category | Original Expression | Modified Expression | Starter Outcome | Expanded Outcome (Round 1) | Exact Killing Test(s) (Expanded Suite) | Classification |
|---|---|---|---|---|---|---|---|---|
| **M1** | `bookstore/pricing.py:2` | Relational (`<` → `<=`) | `if subtotal < 0:` | `if subtotal <= 0:` | Survived (`2 passed`) | **Killed** (`2 failed, 74 passed`) | `test_zero_subtotal_is_valid_across_pricing_functions`, `test_discount_rate_premium_threshold_boundaries[bva_0]` | `killed` |
| **M2** | `bookstore/pricing.py:4` | Relational (`>=` → `>`) | `if premium and subtotal >= 10000:` | `if premium and subtotal > 10000:` | Survived (`2 passed`) | **Killed** (`3 failed, 73 passed`) | `test_place_quantity_equal_to_stock_minus_one`, `test_discount_rate_premium_threshold_boundaries[bva_10000]`, `test_order_total_shipping_uses_original_subtotal[bva_10000_prem_total]` | `killed` |
| **M3** | `bookstore/pricing.py:4` | Boolean (`and` → `or`) | `if premium and subtotal >= 10000:` | `if premium or subtotal >= 10000:` | Survived (`2 passed`) | **Killed** (`12 failed, 64 passed`) | `test_place_quantity_exactly_equal_to_stock_permitted`, `test_zero_subtotal_is_valid_across_pricing_functions`, `test_discount_rate_decision_table[DT-D-R3..R6]`, `test_discount_rate_premium_threshold_boundaries[bva_0,bva_1,bva_9999]`, `test_order_total_floor_rounding[floor_9999_10pct]`, `test_order_total_shipping_uses_original_subtotal[pre_discount_ship_15000_nonprem_coup_exp,bva_15001_nonprem_exp_total]` | `killed` |
| **M4** | `bookstore/pricing.py:16` | Relational (`>=` → `>`) | `if subtotal >= 15000:` | `if subtotal > 15000:` | Survived (`2 passed`) | **Killed** (`7 failed, 69 passed`) | `test_place_quantity_exactly_equal_to_stock_permitted`, `test_shipping_fee_threshold_boundaries[bva_15000_std,bva_15000_exp,bva_15000_prem_std,bva_15000_prem_exp]`, `test_order_total_shipping_uses_original_subtotal[pre_discount_ship_15000_prem,pre_discount_ship_15000_nonprem_coup_exp]` | `killed` |
| **M5** | `bookstore/pricing.py:21` | Constant (`1500` → `1000`) | `return 1500` | `return 1000` | Survived (`2 passed`) | **Killed** (`4 failed, 72 passed`) | `test_place_single_unit_stock_exact_match`, `test_shipping_fee_decision_table[DT-S-R7_lt15k_nonprem_exp]`, `test_shipping_fee_threshold_boundaries[bva_1_exp,bva_14999_exp]` | `killed` |
| **M6** | `bookstore/pricing.py:26` | Arithmetic (`//` → `/`) | `discount = subtotal * discount_rate(subtotal, premium, coupon) // 100` | `discount = subtotal * discount_rate(subtotal, premium, coupon) / 100` | Survived (`2 passed`) | **Killed** (`6 failed, 70 passed`) | `test_order_total_floor_rounding[floor_9999_10pct,floor_10005_15pct,floor_199_5pct,floor_1_10pct,floor_14999_15pct]`, `test_order_total_shipping_uses_original_subtotal[bva_10001_prem_total]` | `killed` |
| **M7** | `bookstore/pricing.py:27` | Arithmetic (`-` → `+`) | `return subtotal - discount + shipping_fee(subtotal, premium, express)` | `return subtotal + discount + shipping_fee(subtotal, premium, express)` | Survived (`2 passed`) | **Killed** (`11 failed, 65 passed`) | `test_place_quantity_equal_to_stock_minus_one`, `test_place_quantity_exactly_equal_to_stock_permitted`, `test_order_total_floor_rounding[floor_9999_10pct,floor_10005_15pct,floor_199_5pct,floor_14999_15pct]`, `test_order_total_shipping_uses_original_subtotal[pre_discount_ship_15000_prem,pre_discount_ship_15000_nonprem_coup_exp,pre_discount_ship_16000_prem,bva_10000_prem_total,bva_10001_prem_total]` | `killed` |
| **M8** | `bookstore/orders.py:12` | Relational (`<=` → `<`) | `if sku not in self.stock or quantity <= 0 or unit_price <= 0:` | `if sku not in self.stock or quantity < 0 or unit_price <= 0:` | Survived (`2 passed`) | **Killed** (`1 failed, 75 passed`) | `test_place_invalid_quantity_raises_and_preserves_state[bva_qty_0]` | `killed` |
| **M9** | `bookstore/orders.py:14` | Relational (`>` → `>=`) | `if quantity > self.stock[sku]:` | `if quantity >= self.stock[sku]:` | Survived (`2 passed`) | **Killed** (`2 failed, 74 passed`) | `test_place_quantity_exactly_equal_to_stock_permitted`, `test_place_single_unit_stock_exact_match` | `killed` |
| **M10** | `bookstore/orders.py:17` | Arithmetic (`-=` → `+=`) | `self.stock[sku] -= quantity` | `self.stock[sku] += quantity` | **Killed** (`1 failed, 1 passed`: `test_starter.py::test_order_reduces_stock`) | **Killed** (`11 failed, 65 passed`) | `test_starter.py::test_order_reduces_stock` plus 10 tests in `tests/test_orders.py` (`test_place_minimum_valid_quantity_and_unit_price`, `test_place_quantity_equal_to_stock_minus_one`, `test_place_quantity_exactly_equal_to_stock_permitted`, `test_place_single_unit_stock_exact_match`, `test_ship_placed_order_transitions_to_shipped_without_stock_change`, `test_cancel_placed_order_transitions_to_cancelled_and_restores_stock`, `test_ship_already_shipped_order_raises_value_error`, `test_cancel_shipped_order_raises_value_error_and_preserves_stock`, `test_ship_cancelled_order_raises_value_error`, `test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock`) | `killed` |
| **M11** | `bookstore/orders.py:30` | Constant (`'PLACED'` → `'SHIPPED'`) | `if order['status'] != 'PLACED':` | `if order['status'] != 'SHIPPED':` | Survived (`2 passed`) | **Killed** (`5 failed, 71 passed`) | `test_place_duplicate_order_id_in_cancelled_state_raises_and_preserves_state`, `test_cancel_placed_order_transitions_to_cancelled_and_restores_stock`, `test_cancel_shipped_order_raises_value_error_and_preserves_stock`, `test_ship_cancelled_order_raises_value_error`, `test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock` | `killed` |
| **M12** | `bookstore/orders.py:32` | Arithmetic (`+=` → `-=`) | `self.stock[order['sku']] += order['quantity']` | `self.stock[order['sku']] -= order['quantity']` | Survived (`2 passed`) | **Killed** (`3 failed, 73 passed`) | `test_cancel_placed_order_transitions_to_cancelled_and_restores_stock`, `test_ship_cancelled_order_raises_value_error`, `test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock` | `killed` |
| **M13** | `bookstore/orders.py:5` | Defensive Copy Elision | `self.stock = dict(stock)` | `self.stock = stock` | Survived (`2 passed`) | **Survived** (`76 passed`) | None in Round 1 | `survived` (non-equivalent) |
| **M14** | `bookstore/pricing.py:6` | Boolean (Redundant Conjunct) | `if premium:` | `if premium and subtotal < 10000:` | Survived (`2 passed`) | Survived (`76 passed`) | None (provably equivalent) | `equivalent` |

### Proof of Equivalence for M14
In `bookstore/pricing.py`:
```python
4: if premium and subtotal >= 10000:
5:     return 15
6: if premium:
7:     return 10
```
Line 6 is reached if and only if line 4's condition is `False`, i.e., `not (premium and subtotal >= 10000) ≡ (not premium) or (subtotal < 10000)`. Therefore, on every path where `premium` is `True` at line 6, `subtotal < 10000` is strictly guaranteed to be `True`. Because `subtotal` and `premium` are not modified between line 4 and line 6, `premium` and `premium and subtotal < 10000` produce identical Boolean outcomes and return values for all possible inputs. Hence **M14 is provably equivalent** and excluded from the mutation score denominator.

### Round 1 Mutation Score Summary
- **Total mutants evaluated:** 14 (`M1`–`M14`)
- **Excluded counts:** `equivalent = 1` (`M14`), `invalid = 0`, `timeout = 0`
- **Valid non-equivalent mutants:** 13 (`M1`–`M13`)
- **Starter Suite (`tests/test_starter.py`):**
  - Killed = 1 (`M10`), Non-equivalent Survived = 12
  - `Mutation Score = 1 / (1 + 12) * 100 = 7.69%`
- **Expanded Suite (Round 1, 76 tests):**
  - Killed = 12 (`M1`–`M12`), Non-equivalent Survived = 1 (`M13`)
  - `Mutation Score = 12 / (12 + 1) * 100 = 92.31%`

---

## Round 2 — After Adding Mutation-Driven Test for M13 (77 Expanded Tests)

To kill the surviving non-equivalent mutant **M13** (`self.stock = dict(stock)` → `self.stock = stock`), we added `tests/test_orders.py::test_bookstore_defensively_copies_initial_stock_dict` (commit `4486e88`), which verifies that placing orders does not mutate the caller's original stock dictionary and external edits to the caller's dictionary do not corrupt `store.stock`.

Repeating the exact same 14-mutant experiment:

| Mutant ID | Starter Outcome | Expanded Outcome (Round 2) | Exact Killing Test(s) (Change from Round 1) | Classification |
|---|---|---|---|---|
| **M1**–**M12** | `M10` killed; others survived | **All 12 Killed** | Same killing tests as Round 1 | `killed` |
| **M13** | Survived (`2 passed`) | **Killed** (`1 failed, 76 passed`) | `tests/test_orders.py::test_bookstore_defensively_copies_initial_stock_dict` | `killed` |
| **M14** | Survived (`2 passed`) | Survived (`77 passed`) | None (provably equivalent) | `equivalent` |

### Round 2 Mutation Score Summary
- **Total mutants evaluated:** 14 (`M1`–`M14`)
- **Excluded counts:** `equivalent = 1` (`M14`), `invalid = 0`, `timeout = 0`
- **Valid non-equivalent mutants:** 13 (`M1`–`M13`)
- **Starter Suite (`tests/test_starter.py`):**
  - Killed = 1 (`M10`), Non-equivalent Survived = 12
  - `Mutation Score = 1 / (1 + 12) * 100 = 7.69%`
- **Expanded Suite (Round 2, 77 tests):**
  - Killed = 13 (`M1`–`M13`), Non-equivalent Survived = 0
  - `Mutation Score = 13 / (13 + 0) * 100 = 100.00%`
