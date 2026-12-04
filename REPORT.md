# Online Bookstore — Software Testing Project Report

---

**Student Name(s):** `[INSERT STUDENT NAME(S)]`  
**Student ID(s):** `[INSERT STUDENT ID(S)]`  
**GitHub Repository Link:** `[INSERT GITHUB REPOSITORY URL]`  
**Individual Contribution Statement:** `[INSERT INDIVIDUAL CONTRIBUTION STATEMENT — e.g., Single-author project: designed all test suites, executed baseline/coverage/mutation/flaky experiments, fixed defects in separate commits, verified CI workflow, and authored this report.]`

---

## 1. Executive Summary & Baseline Setup (Step 0)

This report documents a complete, three-phase software testing engagement conducted on the Online Bookstore Python application (`bookstore/pricing.py` and `bookstore/orders.py`). Following the **Test Oracle Rule**, all test cases were derived strictly from the **Authoritative Functional Requirements (`REQ-P1`–`REQ-P4`, `REQ-O1`–`REQ-O4`)** without treating the starter implementation as the specification.

### 1.1 Environment & Git Baseline
- **Local Execution Environment:** Windows (`win32`), Python `3.14.0`, `pytest 8.4.2`, `pytest-cov 7.1.0`, `coverage 7.18.0`. *(Note: Local workstation runs Python 3.14.0 while `.github/workflows/tests.yml` pins `python-version: '3.12'` in CI.)*
- **Git Discipline:** A fresh Git repository was initialized in `bookstore_project/` and the completely untouched starter project (including `.github/workflows/tests.yml` and `tests/test_starter.py`) was preserved in initial commit `e40ad56` (`chore: initial starter baseline`). `tests/test_starter.py` remained unmodified throughout the entire project.

### 1.2 Baseline Test & Coverage Results (`tests/test_starter.py` only)
Executing the baseline commands before any modifications produced (`evidence/00_baseline.txt`, `evidence/coverage_baseline.xml`):

- **Tests Executed:** 2 passed (`test_standard_shipping`, `test_order_reduces_stock`), 0 failed.
- **Exact Statement Coverage:** `30 / 50 = 60.00%` (`line-rate="0.6"`)
- **Exact Branch Coverage:** `11 / 26 = 42.31%` (`branch-rate="0.4231"`)
- **Combined `pytest-cov` `Cover` Column:** `(30 + 11) / (50 + 26) = 41 / 76 = 53.95%` (displayed as `54%`).

| Module | Statements Covered / Total | Statement Coverage (%) | Branches Covered / Total | Branch Coverage (%) | Combined `Cover` |
|---|---|---|---|---|---|
| `bookstore/__init__.py` | 0 / 0 | 100.00% | 0 / 0 | 100.00% | 100% |
| `bookstore/orders.py` | 15 / 27 | 55.56% | 3 / 10 | 30.00% | 49% |
| `bookstore/pricing.py` | 15 / 23 | 65.22% | 8 / 16 | 50.00% | 59% |
| **TOTAL** | **30 / 50** | **60.00%** | **11 / 26** | **42.31%** | **54%** |

The starter suite passed with zero failures, giving a false impression of correctness while leaving 40.00% of statements and 57.69% of branches untested.

---

## 2. Phase A — Systematic Test Design (Week 1)

All tests in `tests/test_pricing.py` and `tests/test_orders.py` were designed strictly from the functional requirements and committed (`04b59db`) **before** inspecting or modifying application code.

### 2.1 Equivalence Partitioning (EP) & Boundary Value Analysis (BVA)

#### Pricing Subtotals (`REQ-P1`, `REQ-P2`, `REQ-P3`, `REQ-P4`)
| Partition ID | Input Domain (`subtotal` in cents) | Validity | Expected Behavior | Representative / Boundary Values |
|---|---|---|---|---|
| **EP-P1** | `subtotal < 0` | Invalid | Raises `ValueError` in `discount_rate`, `shipping_fee`, and `order_total` | `-1` (upper boundary), `-100`, `-500`, `-10000`, `-15000` |
| **EP-P2** | `0 <= subtotal <= 9999` | Valid | Premium discount = `10%`; Shipping paid (`500` / `1500` / `1000`) | `0` (lower boundary), `1`, `5000`, `9999` (upper boundary) |
| **EP-P3** | `10000 <= subtotal <= 14999` | Valid | Premium discount = `15%`; Shipping still paid (`500` / `1500` / `1000`) | `10000` (lower boundary), `10001`, `12000`, `14999` (upper boundary) |
| **EP-P4** | `subtotal >= 15000` | Valid | Premium discount = `15%`; Free shipping (`0` cents) based on original subtotal | `15000` (lower boundary), `15001`, `16000`, `20000` |

Exact pricing boundaries verified: **`-1`, `0`, `1`, `9999`, `10000`, `10001`, `14999`, `15000`, `15001`**.

#### Order Quantities, Unit Prices, and Stock Sufficiency (`REQ-O1`, `REQ-O2`)
| Parameter | Partition ID | Partition Definition | Validity | Boundary / Test Values | Expected Result |
|---|---|---|---|---|---|
| `quantity` | **EP-Q1** | `quantity <= 0` | Invalid | `-1`, `0` | Raises `ValueError`; stock and orders unchanged |
| `quantity` | **EP-Q2** | `1 <= quantity <= stock[sku]` | Valid | `1`, `stock - 1` (`4`), `stock` (`5` or `1`) | Order `PLACED`; stock reduced by `quantity` |
| `quantity` | **EP-Q3** | `quantity > stock[sku]` | Invalid | `stock + 1` (`6` when `stock=5`; `1` when `stock=0`) | Raises `ValueError`; stock and orders unchanged |
| `unit_price` | **EP-U1** | `unit_price <= 0` | Invalid | `-1`, `0` | Raises `ValueError`; stock and orders unchanged |
| `unit_price` | **EP-U2** | `unit_price >= 1` | Valid | `1`, `1000`, `2000`, `2500`, `3000` | Order `PLACED`; subtotal = `quantity * unit_price` |
| `stock[sku]` | **EP-S1** | `stock == 0` | Valid initial state | `BOOK-ZERO: 0` with `qty=1` | Raises `ValueError` (insufficient stock) |
| `stock[sku]` | **EP-S2** | `stock > 0` | Valid initial state | `BOOK-ONE: 1` (`qty=1`), `BOOK-A: 5` (`qty=4, 5, 6`) | Succeeds for `qty <= stock`, fails for `qty > stock` |
| `sku` | **EP-K1 / K2** | Unknown vs. existing SKU | Invalid / Valid | `"NO-SUCH-SKU"` vs. `"BOOK-A"` | Unknown SKU raises `ValueError` |
| `order_id` | **EP-ID1 / ID2** | Duplicate (in `PLACED`, `SHIPPED`, or `CANCELLED`) vs. unique | Invalid / Valid | Reused `"O1"` vs. unique ID | Duplicate raises `ValueError` without side effects |

---

### 2.2 Decision Tables (Complete & Reduced)

> **Handling of Negative Subtotals (`REQ-P1`):** Negative subtotals (`subtotal < 0`) are validated as a precondition **outside** both decision tables and unconditionally raise `ValueError` across `discount_rate`, `shipping_fee`, and `order_total`. Both tables below apply to valid nonnegative subtotals (`subtotal >= 0`).

#### A. Discount Decision Table (`REQ-P2`)
Conditions: `C1: subtotal >= 10000`, `C2: premium`, `C3: coupon`. Action: Returned discount percentage.

**Complete Discount Decision Table (8 Rules):**

| Rule | `subtotal >= 10000` | `premium` | `coupon` | Expected Discount Rate |
|---|---|---|---|---|
| **DT-D-R1** | T | T | T | `15%` |
| **DT-D-R2** | T | T | F | `15%` |
| **DT-D-R3** | F | T | T | `10%` |
| **DT-D-R4** | F | T | F | `10%` |
| **DT-D-R5** | T | F | T | `5%` |
| **DT-D-R6** | T | F | F | `0%` |
| **DT-D-R7** | F | F | T | `5%` |
| **DT-D-R8** | F | F | F | `0%` |

**Reduced Discount Decision Table (4 Rules):**

| Reduced Rule | Merged Complete Rules | `subtotal >= 10000` | `premium` | `coupon` | Expected Discount Rate |
|---|---|---|---|---|---|
| **DR-1** | R1 + R2 | T | T | `-` | `15%` |
| **DR-2** | R3 + R4 | F | T | `-` | `10%` |
| **DR-3** | R5 + R7 | `-` | F | T | `5%` |
| **DR-4** | R6 + R8 | `-` | F | F | `0%` |

**Reduction Justifications:**
1. **R1 + R2 → DR-1 (`T, T, -`):** Both rules yield `15%` and differ only in `coupon`. By `REQ-P2`, premium and coupon discounts do not stack, so `coupon` is a don't-care (`-`).
2. **R3 + R4 → DR-2 (`F, T, -`):** Both rules yield `10%` and differ only in `coupon`. Again, non-stacking (`REQ-P2`) makes `coupon` irrelevant when `premium=True`.
3. **R5 + R7 → DR-3 (`-, F, T`):** Both rules yield `5%` and differ only in `subtotal >= 10000`. Non-premium coupon holders receive `5%` regardless of the 10,000-cent threshold.
4. **R6 + R8 → DR-4 (`-, F, F`):** Both rules yield `0%` and differ only in `subtotal >= 10000`. Non-premium customers without a coupon receive `0%` at any nonnegative subtotal.

*(Note: `test_discount_rate_decision_table` executes all 8 complete rules explicitly to ensure non-stacking and threshold independence are directly verified.)*

#### B. Shipping Decision Table (`REQ-P3`)
Conditions: `C1: subtotal >= 15000`, `C2: premium`, `C3: express`. Action: Shipping fee in cents.

**Complete Shipping Decision Table (8 Rules):**

| Rule | `subtotal >= 15000` | `premium` | `express` | Expected Shipping Fee (cents) |
|---|---|---|---|---|
| **DT-S-R1** | T | T | T | `0` |
| **DT-S-R2** | T | T | F | `0` |
| **DT-S-R3** | T | F | T | `0` |
| **DT-S-R4** | T | F | F | `0` |
| **DT-S-R5** | F | T | T | `500` |
| **DT-S-R6** | F | T | F | `500` |
| **DT-S-R7** | F | F | T | `1500` |
| **DT-S-R8** | F | F | F | `1000` |

**Reduced Shipping Decision Table (4 Rules):**

| Reduced Rule | Merged Complete Rules | `subtotal >= 15000` | `premium` | `express` | Expected Shipping Fee (cents) |
|---|---|---|---|---|---|
| **SR-1** | R1 + R2 + R3 + R4 | T | `-` | `-` | `0` |
| **SR-2** | R5 + R6 | F | T | `-` | `500` |
| **SR-3** | R7 | F | F | T | `1500` |
| **SR-4** | R8 | F | F | F | `1000` |

**Reduction Justifications:**
1. **R1 + R2 + R3 + R4 → SR-1 (`T, -, -`):** All four combinations with `subtotal >= 15000` yield `0` cents (`REQ-P3`), making both `premium` and `express` don't-care (`-`).
2. **R5 + R6 → SR-2 (`F, T, -`):** Both combinations with `subtotal < 15000` and `premium=True` yield `500` cents (`REQ-P3`), making `express` a don't-care (`-`).
3. **R7 → SR-3 (`F, F, T`)** and **R8 → SR-4 (`F, F, F`):** Differ in output (`1500` vs. `1000`) and cannot be reduced further.

---

### 2.3 State-Transition Table (`REQ-O1`–`REQ-O4`)

| Current State (`order_id`) | Event | Guard / Condition | Next State | Stock / Side Effect | Exception |
|---|---|---|---|---|---|
| **Non-existent** | `place(...)` | Valid SKU, `qty > 0`, `unit_price > 0`, `qty <= stock[sku]` | `PLACED` | `stock[sku] -= qty`; stores order with `total` and `status='PLACED'` | None |
| **Non-existent** | `place(...)` | Unknown SKU, `qty <= 0`, `unit_price <= 0`, or `qty > stock[sku]` | **Non-existent** | No change to `stock` or `orders` | `ValueError` |
| **Non-existent** | `ship(id)` | `id not in orders` | **Non-existent** | No change | `KeyError` |
| **Non-existent** | `cancel(id)` | `id not in orders` | **Non-existent** | No change | `KeyError` |
| **PLACED** | `place(id, ...)` | Duplicate `order_id` | `PLACED` | No change to `stock` or existing order | `ValueError` |
| **PLACED** | `ship(id)` | `status == 'PLACED'` | `SHIPPED` | `stock` unchanged; `status` → `'SHIPPED'` | None |
| **PLACED** | `cancel(id)` | `status == 'PLACED'` | `CANCELLED` | `stock[sku] += qty` (exactly once); `status` → `'CANCELLED'` | None |
| **SHIPPED** *(terminal)* | `place(id, ...)` | Duplicate `order_id` | `SHIPPED` | No change | `ValueError` |
| **SHIPPED** *(terminal)* | `ship(id)` | Invalid transition from terminal state | `SHIPPED` | No change | `ValueError` |
| **SHIPPED** *(terminal)* | `cancel(id)` | Invalid transition from terminal state | `SHIPPED` | No change (stock must **not** be restored) | `ValueError` |
| **CANCELLED** *(terminal)* | `place(id, ...)` | Duplicate `order_id` | `CANCELLED` | No change | `ValueError` |
| **CANCELLED** *(terminal)* | `ship(id)` | Invalid transition from terminal state | `CANCELLED` | No change | `ValueError` |
| **CANCELLED** *(terminal)* | `cancel(id)` | Invalid transition from terminal state | `CANCELLED` | No change (stock must **not** be restored a second time) | `ValueError` |

---

### 2.4 Requirement Traceability Matrix (RTM)

| Test File | Test Function | Cases | Requirement ID(s) | Design Technique(s) |
|---|---|---:|---|---|
| `tests/test_pricing.py` | `test_discount_rate_negative_subtotal_raises` | 3 | `REQ-P1` | EP, BVA (`-1`) |
| `tests/test_pricing.py` | `test_shipping_fee_negative_subtotal_raises` | 3 | `REQ-P1` | EP, BVA (`-1`) |
| `tests/test_pricing.py` | `test_order_total_negative_subtotal_raises` | 2 | `REQ-P1` | EP, BVA (`-1`) |
| `tests/test_pricing.py` | `test_zero_subtotal_is_valid_across_pricing_functions` | 1 | `REQ-P1`, `REQ-P2`, `REQ-P3`, `REQ-P4` | BVA (`0`) |
| `tests/test_pricing.py` | `test_discount_rate_decision_table` | 8 | `REQ-P2` | Decision Table (Complete R1–R8) |
| `tests/test_pricing.py` | `test_discount_rate_premium_threshold_boundaries` | 5 | `REQ-P2` | BVA (`0, 1, 9999, 10000, 10001`) |
| `tests/test_pricing.py` | `test_shipping_fee_decision_table` | 8 | `REQ-P3` | Decision Table (Complete R1–R8) |
| `tests/test_pricing.py` | `test_shipping_fee_threshold_boundaries` | 11 | `REQ-P3` | BVA (`0, 1, 14999, 15000, 15001`) |
| `tests/test_pricing.py` | `test_order_total_floor_rounding` | 5 | `REQ-P4` | EP, BVA (floor rounding `.1`, `.75`, `.85`, `.9`, `.95`) |
| `tests/test_pricing.py` | `test_order_total_shipping_uses_original_subtotal` | 6 | `REQ-P4` | BVA, Decision Table (pre-discount shipping check) |
| `tests/test_orders.py` | `test_place_invalid_quantity_raises_and_preserves_state` | 2 | `REQ-O1` | EP, BVA (`-1, 0`) |
| `tests/test_orders.py` | `test_place_invalid_unit_price_raises_and_preserves_state` | 2 | `REQ-O1` | EP, BVA (`-1, 0`) |
| `tests/test_orders.py` | `test_place_unknown_sku_raises_and_preserves_state` | 1 | `REQ-O1` | EP |
| `tests/test_orders.py` | `test_place_zero_stock_sku_raises_and_preserves_state` | 1 | `REQ-O1` | BVA (`stock=0`) |
| `tests/test_orders.py` | `test_place_quantity_exceeds_stock_raises_and_preserves_state` | 1 | `REQ-O1` | BVA (`qty = stock + 1`) |
| `tests/test_orders.py` | `test_place_duplicate_order_id_in_placed_state_raises_and_preserves_state` | 1 | `REQ-O1` | EP, State Transition |
| `tests/test_orders.py` | `test_place_duplicate_order_id_in_shipped_state_raises_and_preserves_state` | 1 | `REQ-O1` | State Transition |
| `tests/test_orders.py` | `test_place_duplicate_order_id_in_cancelled_state_raises_and_preserves_state` | 1 | `REQ-O1` | State Transition |
| `tests/test_orders.py` | `test_place_minimum_valid_quantity_and_unit_price` | 1 | `REQ-O1`, `REQ-O2` | BVA (`qty=1, unit_price=1`) |
| `tests/test_orders.py` | `test_place_quantity_equal_to_stock_minus_one` | 1 | `REQ-O1`, `REQ-O2` | BVA (`qty = stock - 1`) |
| `tests/test_orders.py` | `test_place_quantity_exactly_equal_to_stock_permitted` | 1 | `REQ-O1`, `REQ-O2` | BVA (`qty = stock`) |
| `tests/test_orders.py` | `test_place_single_unit_stock_exact_match` | 1 | `REQ-O1`, `REQ-O2` | BVA (`stock=1, qty=1`) |
| `tests/test_orders.py` | `test_ship_placed_order_transitions_to_shipped_without_stock_change` | 1 | `REQ-O3` | State Transition (`PLACED → SHIPPED`) |
| `tests/test_orders.py` | `test_cancel_placed_order_transitions_to_cancelled_and_restores_stock` | 1 | `REQ-O3` | State Transition (`PLACED → CANCELLED`) |
| `tests/test_orders.py` | `test_ship_unknown_order_raises_key_error` | 1 | `REQ-O4` | State Transition (`Non-existent → ship`) |
| `tests/test_orders.py` | `test_cancel_unknown_order_raises_key_error` | 1 | `REQ-O4` | State Transition (`Non-existent → cancel`) |
| `tests/test_orders.py` | `test_ship_already_shipped_order_raises_value_error` | 1 | `REQ-O4` | State Transition (`SHIPPED → ship`) |
| `tests/test_orders.py` | `test_cancel_shipped_order_raises_value_error_and_preserves_stock` | 1 | `REQ-O4` | State Transition (`SHIPPED → cancel`) |
| `tests/test_orders.py` | `test_ship_cancelled_order_raises_value_error` | 1 | `REQ-O4` | State Transition (`CANCELLED → ship`) |
| `tests/test_orders.py` | `test_cancel_already_cancelled_order_raises_value_error_and_no_double_restock` | 1 | `REQ-O3`, `REQ-O4` | State Transition (`CANCELLED → cancel`) |
| `tests/test_orders.py` | `test_bookstore_defensively_copies_initial_stock_dict` *(added in B3)* | 1 | `REQ-O1`, `REQ-O2` | Mutation-Driven Isolation Test (kills `M13`) |
| `tests/test_starter.py` | `test_standard_shipping`, `test_order_reduces_stock` *(untouched)* | 2 | `REQ-P3`, `REQ-O2` | Starter Baseline |
| **TOTAL** | **33 test functions** | **77** | **All (`REQ-P1`–`REQ-O4`)** | **EP, BVA, DT, ST, Mutation** |

---

## 3. Phase B — Test Effectiveness (Week 2)

### 3.1 Defect Discovery & Separate Fixes (B1)

Running the Phase A suite (76 tests) against the untouched original implementation produced **6 failures, 70 passes** (`evidence/01_initial_failures.txt`), exposing **3 distinct defects**:

| Defect ID | File & Line | Violated Req. | Reproducing Test(s) | Expected vs. Actual Result | Correction & Separate Git Commit |
|---|---|---|---|---|---|
| **DEF-1** | `bookstore/pricing.py:4` | `REQ-P2` | `test_discount_rate_premium_threshold_boundaries[bva_10000]`, `test_order_total_shipping_uses_original_subtotal[bva_10000_prem_total]`, `test_place_quantity_equal_to_stock_minus_one` | At `subtotal=10000`, `premium=True`: expected `15%` discount (`order_total=9000`); actual `10%` (`order_total=9500`) because condition used `>` instead of `>=`. | Change `subtotal > 10000` to `subtotal >= 10000` — commit `b1b2858` (`fix(pricing): apply 15% premium discount for subtotals >= 10000 cents`) |
| **DEF-2** | `bookstore/orders.py:14` | `REQ-O1` | `test_place_quantity_exactly_equal_to_stock_permitted`, `test_place_single_unit_stock_exact_match` | Ordering `quantity == stock[sku]` (e.g., `5` of `5` or `1` of `1`) should succeed and deplete stock to `0`; actual raised `ValueError('insufficient stock')` because condition used `>=` instead of `>`. | Change `quantity >= self.stock[sku]` to `quantity > self.stock[sku]` — commit `4edefbb` (`fix(orders): allow ordering exact available stock quantity`) |
| **DEF-3** | `bookstore/orders.py:30` | `REQ-O3`, `REQ-O4` | `test_cancel_shipped_order_raises_value_error_and_preserves_stock` | Cancelling a `SHIPPED` order should raise `ValueError` and leave status `'SHIPPED'` and stock unchanged; actual only rejected `'CANCELLED'`, allowing `'SHIPPED'` orders to be cancelled and erroneously restoring stock. | Change `order['status'] == 'CANCELLED'` to `order['status'] != 'PLACED'` — commit `49d3694` (`fix(orders): reject cancellation of non-PLACED orders including SHIPPED`) |

After applying all three fixes in separate commits, all **76/76 tests passed** (`evidence/02_after_fixes.txt`).

---

### 3.2 Separate Statement & Branch Coverage Analysis (B2)

Coverage metrics were calculated strictly from `coverage.xml` (`lines-covered / lines-valid` for Statement Coverage; `branches-covered / branches-valid` for Branch Coverage) and never conflated with `pytest-cov`'s combined `Cover` column (`(lines_covered + branches_covered) / (lines_valid + branches_valid)`).

| Metric | Baseline (`coverage_baseline.xml`, 2 tests) | After Expansion (`coverage_after_expansion.xml`, 76 tests) | Final (`coverage_final.xml`, 77 tests) | Improvement |
|---|---|---|---|---|
| **`orders.py` Statement Coverage** | 15 / 27 (**55.56%**) | 27 / 27 (**100.00%**) | 27 / 27 (**100.00%**) | +44.44 pp |
| **`orders.py` Branch Coverage** | 3 / 10 (**30.00%**) | 10 / 10 (**100.00%**) | 10 / 10 (**100.00%**) | +70.00 pp |
| **`pricing.py` Statement Coverage** | 15 / 23 (**65.22%**) | 23 / 23 (**100.00%**) | 23 / 23 (**100.00%**) | +34.78 pp |
| **`pricing.py` Branch Coverage** | 8 / 16 (**50.00%**) | 16 / 16 (**100.00%**) | 16 / 16 (**100.00%**) | +50.00 pp |
| **Overall Statement Coverage** | **30 / 50 (60.00%)** | **50 / 50 (100.00%)** | **50 / 50 (100.00%)** | **+40.00 pp** |
| **Overall Branch Coverage** | **11 / 26 (42.31%)** | **26 / 26 (100.00%)** | **26 / 26 (100.00%)** | **+57.69 pp** |
| **Combined `Cover` (reference only)** | 41 / 76 (54%) | 76 / 76 (100%) | 76 / 76 (100%) | +46 pp |

Zero statements or branch outcomes remained uncovered after expanding the test suite (`evidence/03_coverage_after_expansion.txt`, `evidence/04_coverage_final.txt`).

---

### 3.3 Controlled Mutation Experiment (B3)

Using the corrected implementation as baseline, **14 distinct single-change mutants (`M1`–`M14`)** spanning relational, arithmetic, Boolean, constant replacement, and defensive-copy operators were injected one at a time across `bookstore/pricing.py` and `bookstore/orders.py`, tested against both `tests/test_starter.py` and the full suite, and immediately reverted via `git checkout -- bookstore/` (`evidence/05_mutation_log.md`).

| Mutant | Location | Operator | Original → Mutated | Starter Suite | Expanded (R1: 76 tests) | Expanded (R2: 77 tests) | Classification (R1 / R2) |
|---|---|---|---|---|---|---|---|
| **M1** | `pricing.py:2` | Relational | `subtotal < 0` → `subtotal <= 0` | Survived | **Killed** (2 tests) | **Killed** (2 tests) | `killed` / `killed` |
| **M2** | `pricing.py:4` | Relational | `subtotal >= 10000` → `subtotal > 10000` | Survived | **Killed** (3 tests) | **Killed** (3 tests) | `killed` / `killed` |
| **M3** | `pricing.py:4` | Boolean | `premium and subtotal >= 10000` → `premium or subtotal >= 10000` | Survived | **Killed** (12 tests) | **Killed** (12 tests) | `killed` / `killed` |
| **M4** | `pricing.py:16` | Relational | `subtotal >= 15000` → `subtotal > 15000` | Survived | **Killed** (7 tests) | **Killed** (7 tests) | `killed` / `killed` |
| **M5** | `pricing.py:21` | Constant | `return 1500` → `return 1000` | Survived | **Killed** (4 tests) | **Killed** (4 tests) | `killed` / `killed` |
| **M6** | `pricing.py:26` | Arithmetic | `// 100` → `/ 100` | Survived | **Killed** (6 tests) | **Killed** (6 tests) | `killed` / `killed` |
| **M7** | `pricing.py:27` | Arithmetic | `subtotal - discount` → `subtotal + discount` | Survived | **Killed** (11 tests) | **Killed** (11 tests) | `killed` / `killed` |
| **M8** | `orders.py:12` | Relational | `quantity <= 0` → `quantity < 0` | Survived | **Killed** (1 test) | **Killed** (1 test) | `killed` / `killed` |
| **M9** | `orders.py:14` | Relational | `quantity > self.stock[sku]` → `quantity >= self.stock[sku]` | Survived | **Killed** (2 tests) | **Killed** (2 tests) | `killed` / `killed` |
| **M10** | `orders.py:17` | Arithmetic | `self.stock[sku] -= quantity` → `self.stock[sku] += quantity` | **Killed** (`test_order_reduces_stock`) | **Killed** (11 tests) | **Killed** (11 tests) | `killed` / `killed` |
| **M11** | `orders.py:30` | Constant | `status != 'PLACED'` → `status != 'SHIPPED'` | Survived | **Killed** (5 tests) | **Killed** (5 tests) | `killed` / `killed` |
| **M12** | `orders.py:32` | Arithmetic | `+= order['quantity']` → `-= order['quantity']` | Survived | **Killed** (3 tests) | **Killed** (3 tests) | `killed` / `killed` |
| **M13** | `orders.py:5` | Copy Elision | `self.stock = dict(stock)` → `self.stock = stock` | Survived | **Survived** | **Killed** (`test_bookstore_defensively_copies_initial_stock_dict`) | `survived` / `killed` |
| **M14** | `pricing.py:6` | Boolean | `if premium:` → `if premium and subtotal < 10000:` | Survived | Survived | Survived | `equivalent` *(excluded)* |

#### Equivalent Mutant Proof (`M14`)
In `bookstore/pricing.py`, line 4 (`if premium and subtotal >= 10000: return 15`) immediately precedes line 6 (`if premium: return 10`) without mutating `premium` or `subtotal`. Line 6 is therefore reachable iff `not (premium and subtotal >= 10000)`, i.e., `(not premium) or (subtotal < 10000)`. Whenever `premium` is `True` at line 6, `subtotal < 10000` is mathematically guaranteed to hold. Thus `M14` is **provably equivalent** and excluded from the denominator.

#### Mutation Score Comparison
Formula: `Mutation Score = killed / (killed + non-equivalent survived) * 100` (with `equivalent = 1`, `invalid = 0`, `timeout = 0`; valid non-equivalent mutants = `13`).

| Test Suite | Killed | Non-Equivalent Survived | Excluded (Equiv. / Inv. / Timeout) | Mutation Score (%) |
|---|---:|---:|---|---:|
| **Starter Suite (`test_starter.py`, 2 tests)** | 1 | 12 | 1 / 0 / 0 | **7.69%** |
| **Expanded Suite — Round 1 (76 tests)** | 12 | 1 (`M13`) | 1 / 0 / 0 | **92.31%** |
| **Expanded Suite — Round 2 (77 tests, after adding M13 test in commit `4486e88`)** | 13 | 0 | 1 / 0 / 0 | **100.00%** |

#### Coverage vs. Mutation Score
Code coverage measures **whether code was executed**, whereas mutation score measures **whether assertions actually detect behavioral changes**. In Round 1, our 76-test suite already achieved **100.00% statement coverage and 100.00% branch coverage**, yet **M13** (`self.stock = dict(stock)` → `self.stock = stock`) still survived because line 5 was executed without asserting isolation from the caller's dictionary. Similarly, during CI Run 2 (below), injecting a boundary fault caused 7 test failures while coverage remained at 100%. Coverage identifies *untested code*; mutation testing evaluates *assertion strength*.

---

## 4. Phase C — CI & Reliability (Week 3)

### 4.1 GitHub Actions CI Workflow Analysis & Three-Run Verification (C1)

Inspecting `.github/workflows/tests.yml`:
- **Trigger:** `on: [push, pull_request]` — automatically executes on every commit push and PR.
- **Runner:** `ubuntu-latest` — clean Linux environment per job.
- **Python Version:** `actions/setup-python@v5` with `python-version: '3.12'`.
- **Dependency Installation:** `python -m pip install -r requirements.txt`.
- **Test & Coverage Execution:** `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` (scoped to `tests/` via `pytest.ini`).
- **Artifact Upload:** `actions/upload-artifact@v4` with `if: always()`, uploading `coverage.xml` as artifact `coverage` even on failing runs.

#### Three-Run CI Verification (`evidence/06_ci_evidence.md`)
All three CI scenarios were verified locally with the exact workflow command; remote GitHub Actions links/screenshots are templated for completion once the repository remote is pushed:

| CI Run | Scenario | Local Exact-Command Verification | GitHub Actions Run URL / Screenshot |
|---|---|---|---|
| **Run 1 (Pass)** | Corrected app + 77 tests | `exit code 0`, `77 passed in 0.22s`, 100% Stmt / 100% Branch, `coverage.xml` written | `[TODO: Run 1 URL & Screenshot]` |
| **Run 2 (Fail)** | Temporary fault (`pricing.py:16`: `>= 15000` → `> 15000`) | `exit code 1`, `7 failed, 70 passed in 0.40s`, `coverage.xml` still generated (`if: always()` uploads it) | `[TODO: Run 2 URL & Screenshot]` |
| **Run 3 (Pass)** | Fault reverted (`git checkout` / `git revert`) | `exit code 0`, `77 passed in 0.25s`, 100% Stmt / 100% Branch, `coverage.xml` written | `[TODO: Run 3 URL & Screenshot]` |

---

### 4.2 Flaky & Order-Dependent Test Investigation (C2)

To keep the final production suite (`tests/`) completely deterministic and clean, the flaky demonstration was placed under `evidence/flaky_demo/` and excluded from default pytest discovery via `pytest.ini`.

#### Root Causes Demonstrated (`evidence/flaky_demo/test_flaky_before.py`)
1. **Unseeded Randomness (`test_random_quantity_order_flaky`):** Picks `qty = random.randint(1, 8)` against a `Bookstore({"BOOK-A": 5})`. Quantities `1..5` pass (62.5% probability), while `6..8` raise `ValueError: insufficient stock` (37.5% probability), causing intermittent pass/fail outcomes across identical runs.
2. **Shared Mutable Global State (`SHARED_SHOP`):** `test_order_dependent_step1_consumes_shared_stock` reduces global `SHARED_SHOP.stock["BOOK-B"]` from `5` to `3`, causing `test_order_dependent_step2_assumes_fresh_stock` (ordering `4`) to **pass when executed in isolation** (`5 >= 4`) but **fail when executed sequentially after step 1** (`3 < 4`).

#### Repair (`evidence/flaky_demo/test_flaky_after.py`)
1. Replaced `random.randint(1, 8)` with explicit, deterministic parametrized valid boundaries (`[1, 3, 5]`) and an explicit negative boundary test (`qty = 6` expecting `ValueError`).
2. Replaced module-level `SHARED_SHOP` with a function-scoped `@pytest.fixture` (`isolated_shop`) providing a fresh `Bookstore` instance per test.

#### 10x Before vs. After Experiment Results (`evidence/07_flaky_experiment.txt`)

| Experiment Suite | Runs | Passed | Failed | Observation |
|---|---:|---:|---:|---|
| Before Repair — `test_random_quantity_order_flaky` only | 10 | **9** | **1** | Intermittent failure on Run 8 due to unseeded randomness |
| Before Repair — `step2` isolated vs. `step1 -> step2` sequential | 2 | **1** (isolated) | **1** (sequential) | Classic test-order dependency caused by shared mutable global state |
| Before Repair — Full `test_flaky_before.py` (3 tests) | 10 | **0** | **10** | Unstable failure counts: 7 runs had `1 failed, 2 passed`; 3 runs (Runs 2, 5, 6) had `2 failed, 1 passed` |
| **After Repair — Full `test_flaky_after.py` (6 tests)** | **10** | **10** | **0** | **100% deterministic (`6 passed` on all 10 runs, order-independent)** |

---

## 5. Conclusion

1. **Most Effective Test Techniques:** **Boundary Value Analysis (BVA)** and **State-Transition Testing** were the most effective fault-finding techniques in this project. Exact boundary tests (`subtotal=10000`, `qty=stock`) immediately caught `DEF-1` and `DEF-2`, while exhaustive terminal-state transition testing (`SHIPPED → cancel`) immediately caught `DEF-3`. Complete **Decision Tables** additionally prevented subtle logic regressions (such as `M3`, `M5`, and non-stacking rules), and **Mutation Testing** uncovered a subtle state-isolation gap (`M13`) that black-box requirements alone had not asserted.
2. **Did High Coverage Guarantee Fault Detection?** **No.** Even at **100.00% statement coverage and 100.00% branch coverage**, Round 1 still failed to kill non-equivalent mutant `M13` (`92.31%` mutation score), and CI Run 2 demonstrated that faulty code failing 7 tests can still register 100% coverage. High coverage is necessary to avoid blind spots, but strong specification-based assertions and mutation analysis are required to ensure genuine fault-detection capability.
3. **Role of CI in Regression Testing:** The GitHub Actions workflow enforces repeatable regression verification on every `push` and `pull_request` in a clean Python 3.12 environment, catches boundary regressions immediately (as demonstrated in Run 2), and preserves `coverage.xml` artifacts unconditionally (`if: always()`) for post-mortem analysis.
4. **Remaining Limitations:** Per the specification, non-integer/non-Boolean input types (e.g., `float`, `None`, `bool` passed as `int` since `isinstance(True, int)` in Python) and negative initial stock dictionaries were outside the required scope. In addition, the application is in-memory and single-threaded (no concurrency, persistence, or distributed transaction tests), and manual controlled mutation covers a curated set of 14 mutants rather than exhaustive automated mutation generation across larger codebases.
