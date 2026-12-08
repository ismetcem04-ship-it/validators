# Project summary - all modules

## Totals
- Our tests: **274 test cases** -> 254 passed, 20 xfailed (20 = documented defects / limitations)
- Whole library, original + our tests: 1770 passed, 20 xfailed; branch coverage **91% -> 93%**
  (our scope covered 7 of 27 modules; out-of-scope modules unchanged)

## Results per module

| Module | Our tests | Branch coverage (original -> with ours) | Mutation score (original -> ours) | Defects / limitations |
|---|---|---|---|---|
| iban | 16 passed, 2 xfailed | 100% -> 100% | 100% helpers only* -> 94.6% raw / 100% adjusted | 2 |
| card | 33 passed, 5 xfailed | 96% -> 100% | 96.7% -> 100% | 5 |
| cron | 55 passed, 4 xfailed | 90% -> 100% | 84.1% -> 97.3% (100% adjusted) | 4 |
| between + length | 45 passed, 1 xfailed | 100% -> 100% | **51.3% -> 100%** | 1 |
| email + ip_address | 105 passed, 8 xfailed (incl. url) | email 74% -> 100%, ip 84% -> 100% | 60.0% -> 83.8% (100% adjusted) | 8 |
| url | (in file above) | 92% -> 95% (rest = dead code) | not measured (future work) | 0 |
*iban: before the workaround, mutmut skipped the decorated iban() function.

## Main messages for the report
1. Coverage shows that code was executed, not that tests would catch a fault. between/length: 100% coverage but only
   51.3% mutation score for the original suite.
2. Mutation testing guided test improvement: in cron and email/ip, iteration 2 tests were written for surviving mutants
   (e.g. range endpoints at field limits were never tested), raising the score each time.
3. Functional testing against the specification (not the code) found defects that coverage and mutation cannot find,
   because they are missing requirements: IBAN country/length (ISO 13616), e-mail total length (RFC 5321),
   quoted-string rules (RFC 5322), Visa 13/19 digits.
4. Same root cause in several modules: Python's `int()` / `str.isdecimal()` accept non-ASCII Unicode digits
   (card, cron).
5. Tool limitation: mutmut skips decorated functions; workaround `f = validator(f)` (PEP 318) applied only during runs.

## Defect list (all documented with xfail(strict=True) tests)

| # | Module | Defect / limitation |
|---|---|---|
| 1 | iban | Non-existent country code accepted (ZZ) |
| 2 | iban | Country-specific length not checked (DE must be 22) |
| 3 | card | No length check: "0" passes Luhn |
| 4 | card | Fullwidth Unicode digits accepted |
| 5 | card | Arabic-Indic digits accepted |
| 6 | card | 13-digit Visa rejected (limitation) |
| 7 | card | 19-digit Visa rejected (limitation) |
| 8 | cron | Arabic-Indic digit accepted |
| 9 | cron | Fullwidth digit accepted |
| 10 | cron | Month names (JAN) not supported (limitation) |
| 11 | cron | Weekday names (MON) not supported (limitation) |
| 12 | length | min_val > max_val configuration error hidden |
| 13 | email | Total length > 254 accepted |
| 14 | email | NO-BREAK SPACE in local part accepted |
| 15 | email | Multiplication sign in local part accepted |
| 16 | email | Double brackets [[...]] accepted |
| 17 | email | Quoted-pair \" rejected |
| 18 | email | Space in quoted-string rejected |
| 19 | ipv4 | Strict CIDR error message lost |
| 20 | ipv6 | Strict CIDR error message lost |
