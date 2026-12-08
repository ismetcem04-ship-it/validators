# SEN4013 V&V project: validators

Verification and validation of the `validators` library (version 0.36.0, upstream commit
`22786cc6e728`). The library source in this fork is unchanged; our work is in two places.

| Path | Content |
|---|---|
| `tests/sen4013/` | Our test suite: one file per module (iban, card, uuid, cron, between, length, email, ip_address, url) and `helpers.py`. 380 tests: 366 pass, 14 are strict expected failures that document the open defects INC-01 to INC-14. |
| `docs/sen4013/scripts/` | `run_mutation.py` runs mutmut 2.5.1 module by module and writes the summaries; `mutmut3_summary.py` summarises the mutmut 3 comparison run. `collect.py` gathers the test cases and results; `build_report.py` and `build_tools_review.py` (with the shared styles in `pdfstyle.py`, ReportLab) generate the Part 3 report and the Part 1 tools review PDFs. They expect the original layout (`scripts/`, `results/`, `deliverables/` next to the `validators/` checkout) and macOS system fonts. |
| `docs/sen4013/results/` | Raw results before and after our tests: coverage JSON, JUnit XML, mutation summaries and the diffs of the surviving mutants. |
| `docs/sen4013/pyproject_mutmut_config.diff` | The mutmut 3 configuration used for the comparison run described in the report (section 6.1). |

## Reproducing the results

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[crypto-eth-addresses]" pytest pytest-cov "mutmut==2.5.1"
pytest tests/sen4013 -rx                                           # 366 passed, 14 xfailed
pytest tests --cov=validators --cov-branch --cov-report=html       # coverage after: 93.0 %
pytest tests --ignore=tests/sen4013 --cov=validators --cov-branch  # coverage before: 90.6 %
python docs/sen4013/scripts/run_mutation.py before                 # 303 of 408 mutants killed
python docs/sen4013/scripts/run_mutation.py after                  # 379 of 408 mutants killed
```

The 29 mutants that survive are equivalent; the argument for each one is in the project
report (Table 11).

## Earlier iteration

`docs/sen4013/archive_v1/` keeps the group's first iteration (7 modules, 274 tests) with its
test files, design tables and run script. It is superseded by the suite above and is not part
of the reported results.
