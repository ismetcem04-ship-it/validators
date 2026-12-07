# AI Usage Log (for Student AI Declaration)

| Date | Tool | Purpose | What AI did | How we verified / our contribution |
|---|---|---|---|---|
| 2026-12-06 | Claude | Brainstorming | Explained assignment parts, suggested candidate projects and testing approaches | Group chose validators and the approaches |
| 2026-12-07 | Claude | Environment setup / debugging | Helped fix Python 3.12 + pip error on macOS (switched to uv) | Ran setup ourselves, verified 1516 passed / 91% baseline |
| 2026-12-07 | Claude | Test idea brainstorming + code support | Proposed EP/BVA classes for iban and drafted the pytest file | Ran tests locally (16 passed, 2 xfailed); to review each class and its rationale before the report |
| 2026-12-07 | Claude | Tool usage / debugging | Explained mutation testing, found that mutmut skips decorated functions (checked mutmut source) and proposed the PEP 318 workaround; explained the 2 equivalent mutants | Ran mutmut ourselves (37 mutants, 35 killed, 2 survived) and confirmed results; workaround reverted after the run |
| 2026-12-07 | Claude | Test idea brainstorming + code support | Analysed card.py, proposed EP/BVA classes for card_number/visa/mastercard/amex, drafted test file, ran coverage and mutation comparison (original vs ours) | Results recorded in report/02_card; to review classes, defects (D1-D5) and mutation comparison before the report |
| 2026-12-07 | Claude | Test idea brainstorming + code support | Analysed cron.py, proposed EP/BVA classes, drafted tests, ran coverage and mutation (original vs ours), analysed surviving mutants and proposed iteration-2 tests (range endpoints, error message) | Results recorded in report/03_cron; to review the mutation-guided iteration and equivalent-mutant reasoning before the report |
| 2026-12-07 | Claude | Test idea brainstorming + code support | Analysed between.py/length.py, proposed EP/BVA classes, drafted tests, ran coverage and mutation (original vs ours) | Results recorded in report/04_between_length; to review the coverage-vs-mutation finding (100% vs 51.3%) and defect LE_D1 before the report |
