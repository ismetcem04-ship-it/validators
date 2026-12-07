# Report material index

| Folder / file | Content | Goes to report section |
|---|---|---|
| 00_baseline/baseline_coverage.txt | Original test suite: 1516 passed, 91% branch coverage | Introduction / Test environment |
| 01_iban/iban_test_design.md | iban: EP + BVA (16 passed, 2 xfailed), coverage 100% + condition coverage, mutation 35/37 (100% adjusted) | Test Cases and Results (iban) |
| 04_between_length/between_length_test_design.md | between + length: EP + BVA (45 passed, 1 xfailed), coverage 100% in both suites, mutation 51.3% (original) -> 100% (ours) | Test Cases and Results (between/length) |
| screenshots/ | Terminal and HTML coverage screenshots | Figures in report + video |
| ../ai_usage_log.md | AI usage record | Student AI Declaration |

Each new module gets its own folder: 02_card/, 03_cron/, ...
Screenshot naming: `<module>_<step>.png`, e.g. `iban_ep_bva_tests.png`, `iban_coverage.png`.
