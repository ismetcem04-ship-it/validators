# Report material index

| Folder / file | Content | Goes to report section |
|---|---|---|
| 00_baseline/baseline_coverage.txt | Original test suite: 1516 passed, 91% branch coverage | Introduction / Test environment |
| 01_iban/iban_test_design.md | iban: EP + BVA (16 passed, 2 xfailed), coverage 100% + condition coverage, mutation 35/37 (100% adjusted) | Test Cases and Results (iban) |
| 04_between_length/between_length_test_design.md | between + length: EP + BVA (45 passed, 1 xfailed), coverage 100% in both suites, mutation 51.3% (original) -> 100% (ours) | Test Cases and Results (between/length) |
| 05_email_ip_url/email_ip_url_test_design.md | email + ipv4/ipv6 + url: EP + BVA (105 passed, 8 xfailed), coverage email 74->100%, ip 84->100%, url 92->95% (rest dead code), mutation 60.0% (original) -> 67.5% -> 83.8% (ours, 2 iterations) | Test Cases and Results (email/ip/url) |
| 06_summary/summary.md + final_run.txt | All modules: totals, per-module table, main messages, defect list (20) | Test Results summary, Recommendations, video |
| screenshots/ | Terminal and HTML coverage screenshots | Figures in report + video |
| ../ai_usage_log.md | AI usage record | Student AI Declaration |

Each new module gets its own folder: 02_card/, 03_cron/, ...
Screenshot naming: `<module>_<step>.png`, e.g. `iban_ep_bva_tests.png`, `iban_coverage.png`.

## How to re-run everything
`./docs/sen4013/run_sen4013.sh` runs our tests and opens the HTML coverage report (htmlcov/ours/index.html).
`./docs/sen4013/run_sen4013.sh mutation <iban|card|cron|between_length|email_ip>` runs mutation testing for one module and restores the source files afterwards.
