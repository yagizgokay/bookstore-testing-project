# Baseline results (original starter code, unmodified)

- Date: 2026-11-30 09:56 (+03)
- Commit: `4ea39af` (tag `baseline`)
- Environment: macOS, Python 3.12.6, pytest 8.4.2, pytest-cov 7.1.0, coverage 7.18.0

## Test run (`python -m pytest -v`)
2 collected, 2 passed, 0 failed. Full output: `pytest_v.txt`.

## Coverage (`python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing`)
Full output: `coverage_term.txt`, XML: `coverage.xml`.

| File | Statements | Missed | Branches | Covered branches | Combined "Cover" |
|---|---|---|---|---|---|
| orders.py | 27 | 12 | 10 | 3 | 49% |
| pricing.py | 23 | 8 | 16 | 8 | 59% |
| **Total** | **50** | **20** | **26** | **11** | **54%** |

Separate metrics (from coverage.xml: lines-covered/lines-valid, branches-covered/branches-valid):

- Statement coverage = 30 / 50 = **60.0%**
- Branch coverage = 11 / 26 = **42.3%**

The "Cover" column (54%) is the combined value (30 + 11) / (50 + 26) = 41 / 76, so it is neither metric on its own.

Missed lines: orders.py 11, 13, 15, 23-26, 29-33; pricing.py 3, 5, 7, 9, 15, 17, 19, 21.
