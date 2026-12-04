# Online Bookstore — 3-Week Software Testing Project Execution Plan

You are acting as a senior software test engineer executing a complete Software Testing project on an existing Python application (`bookstore_project`).
Execute all steps **strictly in order** from scratch. Do **not** skip the baseline, do **not** fix defects before recording baseline failures, and do **not** fabricate any terminal output, coverage metric, or mutation result. Every numerical result must come from real command executions.

---

## Global Rules & Constraints

1. **Test Oracle Rule:** The supplied implementation (`bookstore/pricing.py` and `bookstore/orders.py`) is **not** the specification. It may contain defects. Discover them through systematic tests derived from the Authoritative Functional Requirements below—not by guessing or rewriting the application.
2. **Git Discipline:**
   - Initialize a Git repository in `bookstore_project/` if one does not exist.
   - Preserve the completely untouched starter project (including `.github/workflows/tests.yml` and `tests/test_starter.py`) in the **initial commit**.
   - Keep `tests/test_starter.py` untouched; add new tests in `tests/test_pricing.py` and `tests/test_orders.py`.
   - Fix each confirmed defect in its **own separate Git commit**.
3. **Evidence Preservation:** Save all raw terminal outputs, `coverage.xml` snapshots, mutation logs, flaky-test logs, and CI run notes in an `evidence/` folder so every result is reproducible.
4. **Clean Final State:** Do **not** leave active mutants or intentionally flaky tests in the final codebase or test suite. Exclude virtual environments, caches (`__pycache__`, `.pytest_cache`), and credentials from the final submission.

---

## Authoritative Functional Requirements (Test Oracle)

Monetary values are **integer cents**. Assume Boolean flags, integer quantities and prices, and string order IDs and SKUs. Initial stock quantities are nonnegative integers. Other input types are outside the required scope.

### Pricing (`bookstore/pricing.py`)
- **REQ-P1:** Negative subtotals must raise `ValueError`. Zero (`0`) is a valid subtotal.
- **REQ-P2 (Discount):**
  - Premium customers receive `15%` discount for subtotals of at least `10,000` cents, otherwise `10%`.
  - Non-premium customers receive `5%` with a coupon, otherwise `0%`.
  - Premium and coupon discounts do **not** stack.
- **REQ-P3 (Shipping):**
  - Free (`0` cents) for subtotals of at least `15,000` cents.
  - Below `15,000` cents: premium shipping costs `500` cents; non-premium express shipping costs `1,500` cents; other shipping costs `1,000` cents.
- **REQ-P4 (Order Total):**
  - `order_total = subtotal - discount + shipping`.
  - The discount amount is rounded **down** (floor) to whole cents.
  - Shipping eligibility is based on the **original** subtotal (before discount).

### Inventory & Order Lifecycle (`bookstore/orders.py`)
- **REQ-O1 (Order Validation):** A new order requires a unique `order_id`, an existing `sku`, a positive `quantity` (`> 0`), a positive `unit_price` (`> 0`), and sufficient stock (`quantity <= stock[sku]`). Ordering exactly the available stock is permitted. Invalid orders must raise `ValueError` and must **not** change inventory or orders.
- **REQ-O2 (Order Placement):** A successful order decreases stock by its `quantity`, stores its calculated `total`, and enters `PLACED` status.
- **REQ-O3 (Valid Lifecycle Transitions):** Only `PLACED` orders can be shipped or cancelled.
  - Shipping changes status to `SHIPPED` without changing stock.
  - Cancellation changes status to `CANCELLED` and restores the reserved stock **exactly once**.
- **REQ-O4 (Invalid Transitions & Unknown IDs):** `SHIPPED` and `CANCELLED` are terminal states. Invalid transitions must raise `ValueError` and must **not** change state or inventory. Shipping or cancelling an unknown `order_id` must raise `KeyError`.

---

## Step 0 — Setup & Baseline

1. Ensure you are in `bookstore_project/` (containing `requirements.txt`) using **Python 3.12**.
2. Install dependencies and record baseline test and coverage results **without** modifying any starter files or tests:

    python -m pip install -r requirements.txt
    python -m pytest -v
    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

3. Save the baseline terminal outputs to `evidence/00_baseline.txt` and copy `coverage.xml` to `evidence/coverage_baseline.xml`.
4. Initialize Git, ensure `.github/workflows/tests.yml` is included, and create the initial baseline commit:

    git init
    git add .
    git commit -m "chore: initial starter baseline"

---

## Phase A — Systematic Test Design (Week 1)

1. **Equivalence Partitioning (EP) & Boundary Value Analysis (BVA):**
   - Identify valid and invalid equivalence partitions and exact boundary values for:
     - Pricing subtotals (`-1`, `0`, `1`, `9999`, `10000`, `10001`, `14999`, `15000`, `15001`).
     - Quantities (`-1`, `0`, `1`).
     - Unit prices (`-1`, `0`, `1`).
     - Stock and stock sufficiency (`stock = 0`, `qty = stock - 1`, `qty = stock`, `qty = stock + 1`).
2. **Decision Tables (Complete & Reduced):**
   - Construct **separate** complete (8-rule) and reduced decision tables for:
     - **Discount:** threshold (`subtotal >= 10000`), `premium`, `coupon`.
     - **Shipping:** threshold (`subtotal >= 15000`), `premium`, `express`.
   - Handle negative subtotals separately outside the tables.
   - Use `-` (don't-care) symbols in the reduced tables and clearly justify every reduction.
3. **State-Transition Table:**
   - Document the complete order lifecycle (`Non-existent`, `PLACED`, `SHIPPED`, `CANCELLED`) across `place` (valid/invalid), `ship`, and `cancel`, including all invalid/terminal transitions and unknown order IDs (`KeyError`).
4. **Pytest Implementation & Traceability:**
   - Implement `tests/test_pricing.py` and `tests/test_orders.py` derived directly from the designs above.
   - Use meaningful assertions, `pytest.raises(ValueError)` / `pytest.raises(KeyError)`, and isolated fixtures (`@pytest.fixture`) or fresh objects.
   - Map every test function to its Requirement ID (`REQ-P1`..`REQ-O4`) and design technique (`EP`, `BVA`, `Decision Table`, `State Transition`).
5. Commit the new test suites **before** fixing any application defects:

    git commit -m "test: add systematic pricing and order test suites"

---

## Phase B — Test Effectiveness (Week 2)

### B1. Defect Discovery & Separate Fixes
1. Run the expanded test suite against the **original** implementation and save all failures to `evidence/01_initial_failures.txt`:

    python -m pytest -v

2. For each confirmed defect, document: Defect ID, file & line, violated requirement, reproducing test(s), expected vs. actual result, and proposed correction.
3. Fix each confirmed defect in a **separate Git commit** (e.g., `fix(pricing): ...`, `fix(orders): ...`). Keep the original baseline accessible in Git history. Do not alter requirements or weaken assertions.
4. Re-run `python -m pytest -v` until all tests pass and save the output to `evidence/02_after_fixes.txt`.

### B2. Statement & Branch Coverage
1. Run on a single line:

    python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml

2. Save terminal output to `evidence/03_coverage_after_expansion.txt` and copy `coverage.xml` to `evidence/coverage_after_expansion.xml`.
3. Calculate **Statement Coverage (%)** and **Branch Coverage (%)** **separately** using exact counts from `coverage.xml` and terminal output (do not treat the combined coverage column as either metric). Compare before vs. after extending the suite.
4. If any statements or branch outcomes are missed, add targeted tests, commit them, re-run coverage, and save final results (`evidence/04_coverage_final.txt` and `evidence/coverage_final.xml`). Explain any remaining gaps.

### B3. Controlled Mutation Experiment
1. Use the corrected implementation and passing test suite as the baseline.
2. Create **at least 8 distinct single-change mutants** across `bookstore/pricing.py` and `bookstore/orders.py` using relational, arithmetic, Boolean, or constant replacement operators.
3. Apply **one mutation at a time** and restore the baseline immediately after each run (`git checkout -- bookstore/`). Never commit active mutants to the final application.
4. For each mutant (`M1`..`M8+`), run both:
   - Starter suite: `python -m pytest tests/test_starter.py`
   - Expanded suite: `python -m pytest`
   Record: Mutant ID, file & line, original expression, modified expression, starter outcome, expanded outcome, exact killing test(s), and classification (`killed`, `survived`, `equivalent`, `invalid`, or `timeout`).
5. Save the full reproducible log to `evidence/05_mutation_log.md`.
6. Calculate Mutation Score for both suites:

    Mutation Score = killed / (killed + non-equivalent survived) * 100

   Exclude justified `equivalent`, `invalid`, and `timeout` cases and report their counts separately. Do not assume a surviving mutant is equivalent without proof.
7. Design additional tests for any surviving **non-equivalent** mutants, commit the tests, repeat the experiment, and record updated scores. Explain how coverage and mutation score differ.

---

## Phase C — CI & Reliability (Week 3)

### C1. GitHub Actions CI Verification
1. Inspect `.github/workflows/tests.yml` and document: trigger, runner, Python version, dependency installation, test execution, coverage reporting, and artifact upload.
2. Prepare/execute and record evidence of **three CI runs** (pushing to GitHub once remote is configured):
   - **Run 1 (Pass):** Corrected application and full test suite pass in CI.
   - **Run 2 (Fail):** Introduce a temporary fault that the test suite detects, push, and inspect the failing workflow logs.
   - **Run 3 (Pass):** Restore the correct code, push, and verify the passing run.
3. Document CI workflow analysis and all three runs (with placeholders for run links/screenshots if remote push awaits user credentials) in `evidence/06_ci_evidence.md`.

### C2. Flaky / Order-Dependent Test Investigation
1. Create a **separate demonstration** outside the final `tests/` directory (e.g., `evidence/flaky_demo/test_flaky_before.py` and `evidence/flaky_demo/test_flaky_after.py`) so no intentionally unstable tests remain in the final suite.
2. Demonstrate a clear flaky or order-dependent test, explain its root cause, and repair it using proper isolation or controlled dependencies.
3. Run the test **at least 10 times before** the repair and **at least 10 times after** the repair, recording all outcomes in `evidence/07_flaky_experiment.txt`.

---

## Final Deliverables & Verification

1. **Update `README.md`:** Include clear instructions for installing dependencies and running the final test suite and coverage report.
2. **Generate `REPORT.md` (English):** Write a complete, well-structured English report ready for PDF/DOCX export containing:
   - Header placeholders: Student Name(s), Student ID(s), GitHub Repository Link, Individual Contribution Statement.
   - Baseline setup and initial results.
   - Phase A: EP/BVA tables, Complete & Reduced Decision Tables (with justifications), State-Transition Table, and full Requirement Traceability Matrix.
   - Phase B: Defect Reports, Separate Statement & Branch Coverage calculations (before vs. after), Mutation Experiment Table & Score comparisons (starter vs. expanded, before vs. after extra tests), and Coverage vs. Mutation Score analysis.
   - Phase C: CI Workflow inspection & 3-run evidence section, Flaky-test root cause, repair, and 10x before/after experiment results.
   - Conclusion: Which tests were most effective, whether high coverage guaranteed fault detection, how CI supported regression testing, and what limitations remain.
3. **Final Check:** Run `python -m pytest -v` and `git status` to verify all tests pass, no active mutants or flaky tests exist in `bookstore/` or `tests/`, and the repository is clean.