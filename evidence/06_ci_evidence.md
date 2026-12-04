# GitHub Actions CI Workflow Analysis & Verification Evidence (Phase C1)

## 1. Workflow Inspection (`.github/workflows/tests.yml`)

| Workflow Element | Configuration in `.github/workflows/tests.yml` | Engineering Purpose |
|---|---|---|
| **Workflow Name** | `Bookstore tests` | Identifies the CI pipeline in the GitHub Actions tab |
| **Triggers (`on`)** | `[push, pull_request]` | Runs automatically on every branch push and pull request for continuous regression feedback |
| **Job & Runner** | `jobs.test`, `runs-on: ubuntu-latest` | Executes on a fresh, ephemeral Linux virtual machine, eliminating local environment drift |
| **Repository Checkout** | `actions/checkout@v4` | Checks out the commit being tested |
| **Python Setup** | `actions/setup-python@v5` with `python-version: '3.12'` | Pins a deterministic Python 3.12 runtime matching the project brief |
| **Dependency Installation** | `python -m pip install -r requirements.txt` | Installs pinned compatible versions (`pytest>=8,<9`, `pytest-cov>=5,<8`) |
| **Test Execution & Coverage** | `python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml` | Runs the test suite (scoped to `tests/` via `pytest.ini`), measures statement + branch coverage, prints missing lines/branches, and writes `coverage.xml` |
| **Artifact Upload** | `actions/upload-artifact@v4`, `if: always()`, `name: coverage`, `path: coverage.xml` | Uploads `coverage.xml` as a downloadable build artifact even when tests fail (`if: always()`), enabling post-failure diagnostics |

---

## 2. Three-Run CI Verification Plan & Local Exact-Command Verification

> **Remote Push Note:** This local Git repository does not yet have a configured GitHub remote (`origin`) or GitHub credentials. All three CI scenarios were verified locally using the exact workflow command (`python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml`), and the repository is left in the clean, passing state. Once the GitHub remote is configured, run the commands in Section 3 to trigger the three live GitHub Actions runs and fill in the URL/screenshot placeholders below.

### Run 1 — Passing Baseline (Corrected Application + Full Test Suite)
- **Expected CI Status:** PASS (`exit code 0`)
- **Local Exact-Command Result:** `77 passed in 0.22s`, Statement Coverage `50/50 (100.00%)`, Branch Coverage `26/26 (100.00%)`, `Coverage XML written to file coverage.xml`
- **GitHub Actions Run URL:** `[TODO: Insert GitHub Actions Run 1 URL after pushing main/master]`
- **Commit SHA:** `[TODO: Insert pushed Commit SHA for Run 1]`
- **Artifact Verification:** `[TODO: Confirm 'coverage' artifact (coverage.xml) uploaded]`
- **Screenshot:** `[TODO: Attach screenshot of passing Run 1]`

### Run 2 — Failing Run (Temporary Fault Detection)
- **Temporary Fault Scenario:** Change `bookstore/pricing.py` line 16 from `if subtotal >= 15000:` to `if subtotal > 15000:` (reintroducing an off-by-one boundary defect at the free-shipping threshold).
- **Expected CI Status:** FAIL (`exit code 1`)
- **Local Exact-Command Result:** `7 failed, 70 passed in 0.40s` (`exit code 1`), `Coverage XML written to file coverage.xml` (still uploaded by `if: always()`):
  - `FAILED tests/test_orders.py::test_place_quantity_exactly_equal_to_stock_permitted`
  - `FAILED tests/test_pricing.py::test_shipping_fee_threshold_boundaries[bva_15000_std]`
  - `FAILED tests/test_pricing.py::test_shipping_fee_threshold_boundaries[bva_15000_exp]`
  - `FAILED tests/test_pricing.py::test_shipping_fee_threshold_boundaries[bva_15000_prem_std]`
  - `FAILED tests/test_pricing.py::test_shipping_fee_threshold_boundaries[bva_15000_prem_exp]`
  - `FAILED tests/test_pricing.py::test_order_total_shipping_uses_original_subtotal[pre_discount_ship_15000_prem]`
  - `FAILED tests/test_pricing.py::test_order_total_shipping_uses_original_subtotal[pre_discount_ship_15000_nonprem_coup_exp]`
- **GitHub Actions Run URL:** `[TODO: Insert GitHub Actions Run 2 URL after pushing temporary fault commit]`
- **Commit SHA:** `[TODO: Insert pushed Commit SHA for Run 2]`
- **Screenshot:** `[TODO: Attach screenshot of failing Run 2 logs and uploaded coverage artifact]`

### Run 3 — Restored Passing Run (Regression Resolved)
- **Action:** Revert the temporary fault commit (`git revert HEAD --no-edit`) and push.
- **Expected CI Status:** PASS (`exit code 0`)
- **Local Exact-Command Result (after `git checkout -- bookstore/`):** `77 passed in 0.25s`, Statement Coverage `50/50 (100.00%)`, Branch Coverage `26/26 (100.00%)`, `Coverage XML written to file coverage.xml`.
- **GitHub Actions Run URL:** `[TODO: Insert GitHub Actions Run 3 URL after pushing revert commit]`
- **Commit SHA:** `[TODO: Insert pushed Commit SHA for Run 3]`
- **Screenshot:** `[TODO: Attach screenshot of restored passing Run 3]`

---

## 3. Reproducible Commands to Trigger Live GitHub Actions Runs

```powershell
# 1. Connect to your GitHub repository and push Run 1 (Pass)
git remote add origin https://github.com/<USERNAME>/<REPO>.git
git branch -M main
git push -u origin main

# 2. Introduce temporary fault and push Run 2 (Fail)
(Get-Content bookstore/pricing.py) -replace 'subtotal >= 15000', 'subtotal > 15000' | Set-Content bookstore/pricing.py
git add bookstore/pricing.py
git commit -m "ci-demo: introduce temporary shipping threshold fault for Run 2"
git push

# 3. Revert the temporary fault and push Run 3 (Pass)
git revert HEAD --no-edit
git push
```
