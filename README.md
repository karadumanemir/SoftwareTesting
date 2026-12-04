# Online Bookstore — Software Testing Project

A Python application (`bookstore/pricing.py` and `bookstore/orders.py`) verified through systematic black-box test design (Equivalence Partitioning, Boundary Value Analysis, Decision Tables, State-Transition Testing), separate statement & branch coverage measurement, controlled mutation testing, GitHub Actions CI verification, and flaky/order-dependent test isolation analysis.

## Project Structure

- `bookstore/` — Application modules (`pricing.py`, `orders.py`) with all confirmed defects fixed in separate commits.
- `tests/` — Final automated test suite:
  - `tests/test_starter.py` — Original starter tests (kept untouched).
  - `tests/test_pricing.py` — Systematic pricing tests (`REQ-P1`–`REQ-P4`).
  - `tests/test_orders.py` — Systematic inventory & order lifecycle tests (`REQ-O1`–`REQ-O4`).
- `.github/workflows/tests.yml` — GitHub Actions CI workflow (Python 3.12, pytest, branch coverage, `coverage.xml` artifact upload).
- `pytest.ini` — Restricts default test discovery to `tests/` and excludes `evidence/` so isolated demonstration files never interfere with the main suite.
- `evidence/` — Reproducible terminal outputs, `coverage.xml` snapshots, mutation logs, CI evidence, and isolated flaky-test demonstrations (`evidence/flaky_demo/`).
- `REPORT.md` — Full project report ready for PDF/DOCX export.

## Setup & Installation

Run all commands from the `bookstore_project/` directory (Python 3.12 recommended; CI runs Python 3.12):

```bash
python -m pip install -r requirements.txt
```

## Running the Test Suite

Run all 77 tests in verbose mode:

```bash
python -m pytest -v
```

Run tests with statement and branch coverage reporting (terminal missing lines + `coverage.xml`):

```bash
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

## Running the Isolated Flaky-Test Demonstration (Optional)

The flaky/order-dependent demonstrations are intentionally stored outside `tests/` under `evidence/flaky_demo/` and excluded from default pytest discovery:

```bash
# Unrepaired flaky & order-dependent demo (expected intermittent / order failures)
python -m pytest evidence/flaky_demo/test_flaky_before.py -v

# Repaired deterministic & isolated demo (always passes)
python -m pytest evidence/flaky_demo/test_flaky_after.py -v
```
