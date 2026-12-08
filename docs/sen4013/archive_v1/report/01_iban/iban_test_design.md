# iban - Functional Test Design (EP + BVA)

Module: `src/validators/iban.py` | Test file: `tests/sen4013/test_iban_ours.py`
Result: 16 passed, 2 xfailed (known defects)

## Input conditions

| # | Condition | Source |
|---|---|---|
| C1 | Input is empty | Code |
| C2 | Country code: 2 ASCII letters | Code (regex) |
| C3 | Check digits: 2 digits | Code (regex) |
| C4 | BBAN length 11-30 | Code (regex) |
| C5 | BBAN: only letters/digits | Code (regex) |
| C6 | Case-insensitive | Code (re.IGNORECASE) |
| C7 | Mod-97 remainder == 1 | Code (_mod_check) |
| C8 | Real country + country-specific length | ISO 13616 only (not in code) |

## Equivalence classes

| ID | Class | Value | Expected | Actual |
|---|---|---|---|---|
| V1 | Valid IBAN (TR) | TR330006100519786457841326 | Valid | Valid |
| V2 | Valid IBAN, letters in BBAN (GB) | GB82WEST12345698765432 | Valid | Valid |
| V3 | Lowercase | gb82west12345698765432 | Valid | Valid |
| I1 | Empty string | "" | Invalid | Invalid |
| I2 | Digit in country code | 1282WEST12345698765432 | Invalid | Invalid |
| I3 | Non-ASCII country code | ÇB82WEST12345698765432 | Invalid | Invalid |
| I4 | Letters as check digits | GBAAWEST12345698765432 | Invalid | Invalid |
| I5 | Print format with spaces | GB82 WEST 1234 5698 7654 32 | Invalid | Invalid |
| I6 | Special characters | GB82-WEST-1234-5698-7654-32 | Invalid | Invalid |
| I7 | Mod-97 fail (one-digit typo) | GB82WEST12345698765433 | Invalid | Invalid |
| I8 | Non-existent country code | ZZ8112345678901 | Invalid | **Valid (DEFECT)** |
| I9 | Wrong length for country (DE=22) | DE03123456789012345 | Invalid | **Valid (DEFECT)** |

## Boundary values (BBAN length, rule {11,30})
Check digits computed so every value passes mod-97 (only length varies).

| ID | BBAN length | Value | Expected | Actual |
|---|---|---|---|---|
| B1 | 10 | GB681111111111 | Invalid | Invalid |
| B2 | 11 | GB0611111111111 | Valid | Valid |
| B3 | 12 | GB65111111111111 | Valid | Valid |
| B4 | 29 | GB4411111111111111111111111111111 | Valid | Valid |
| B5 | 30 | GB57111111111111111111111111111111 | Valid | Valid |
| B6 | 31 | GB901111111111111111111111111111111 | Invalid | Invalid |

## Structural testing (branch coverage)
Command: `pytest tests/sen4013/test_iban_ours.py --cov=validators.iban --cov-branch --cov-report=term-missing`
Result (our tests only): iban.py 10 statements, 0 missed, 0 branches -> 100%

Note: coverage.py measured 0 branches because all decisions are in one return expression
(`(regex and _mod_check(value)) if value else False`). 100% does not prove every condition outcome was exercised,
so condition coverage was checked manually:

| Decision | Outcome | Covered by |
|---|---|---|
| if value | False | I1 |
| if value | True | all other tests |
| regex match | False | I2, I3, I4, I5, I6, B1, B6 |
| regex match | True | V1-V3, I7, B2-B5 |
| _mod_check | False | I7 |
| _mod_check | True | V1-V3, B2-B5 |

All condition outcomes are covered. Test effectiveness is measured next with mutation testing.

## Mutation testing (mutmut 3.10.0)
Config (pyproject.toml): only_mutate = iban.py, tests = tests/sen4013/test_iban_ours.py (our tests only).

### Tool limitation and workaround
mutmut skips decorated functions by design (see mutmut source, `mutation/file_mutation.py`: "ignore decorated functions").
Every public validator in this library uses `@validator`, so by default only helper functions (`_char_value`, `_mod_check`) were mutated.
Workaround, applied ONLY during the mutation run: `@validator def iban(...)` was rewritten as `def iban(...)` + `iban = validator(iban)`.
The two forms are semantically identical (PEP 318). Verified: original + our tests still pass. The change was reverted after the run.

### Results

| Run | Mutants | Killed | Survived | Score |
|---|---|---|---|---|
| Default (decorated iban() skipped) | 23 | 23 | 0 | 100% (helpers only) |
| With workaround (iban() included) | 37 | 35 | 2 | 94.6% raw |
| Excluding equivalent mutants | 35 | 35 | 0 | 100% adjusted |

### Surviving mutants (both equivalent)

| Mutant | Change | Why it is equivalent |
|---|---|---|
| x_iban__mutmut_2 | `if value` -> `if (value) or True` | Empty string still fails the regex; None raises TypeError, which the @validator wrapper converts to ValidationError. Output is identical. |
| x_iban__mutmut_11 | `[a-z]` -> `[A-Z]` in regex | Regex uses re.IGNORECASE, so letter case in the pattern has no effect. |

Example killed mutant (for the video): x__mod_check__mutmut_10 changes `% 97` to `% 98`; valid-IBAN tests V1-V3 fail, so it is killed.
