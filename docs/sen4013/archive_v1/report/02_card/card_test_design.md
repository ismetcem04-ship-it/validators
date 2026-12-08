# card - Test Design and Results

Module: `src/validators/card.py` | Test file: `tests/sen4013/test_card_ours.py`
Scope: `card_number` (Luhn algorithm), `visa`, `mastercard`, `amex`
(out of scope: unionpay, diners, jcb, discover, mir - candidates for future work)
Result: 33 passed, 5 xfailed (known defects / limitations)

## How the code works
- `card_number`: empty -> invalid; every character converted with `int()`; Luhn checksum (sum % 10 == 0). No length check.
- `visa` / `mastercard` / `amex`: `card_number(value)` AND fixed length AND prefix regex.
  - Visa: prefix `4`, length 16 | Mastercard: `51-55` or `2221-2720`, length 16 | Amex: `34` or `37`, length 15

## Test design rule
Every BVA value has a correct Luhn check digit, so only the prefix or the length changes (single variable isolated).

## card_number - Equivalence classes

| ID | Class | Value | Expected | Actual |
|---|---|---|---|---|
| CN_V1 | Valid, 16 digits | 4242424242424242 | Valid | Valid |
| CN_V2 | Valid, 15 digits | 378282246310005 | Valid | Valid |
| CN_V3 | Valid, 19 digits | 4000000000000000006 | Valid | Valid |
| CN_I1 | Empty string | "" | Invalid | Invalid |
| CN_I2 | None | None | Invalid | Invalid |
| CN_I3 | Letters | 4242abcd42424242 | Invalid | Invalid |
| CN_I4 | Spaces | 4242 4242 4242 4242 | Invalid | Invalid |
| CN_I5 | Dashes | 4242-4242-4242-4242 | Invalid | Invalid |
| CN_I6 | Wrong Luhn check digit | 4242424242424241 | Invalid | Invalid |
| CN_I7 | Negative sign | -4242424242424242 | Invalid | Invalid |
| CN_D1 | Too short (1 digit) | 0 | Invalid | **Valid (DEFECT)** |
| CN_D2 | Fullwidth Unicode digits | ４２４２... (16) | Invalid | **Valid (DEFECT)** |
| CN_D3 | Arabic-Indic digits | ٤٢٤٢... (16) | Invalid | **Valid (DEFECT)** |

Root cause of D2/D3: Python `int()` accepts any Unicode decimal digit, not only ASCII 0-9.

## visa - EP + BVA

| ID | Class | Value | Expected | Actual |
|---|---|---|---|---|
| VI_V1 | Valid | 4242424242424242 | Valid | Valid |
| VI_I1 | Wrong prefix (5) | 5100000000000008 | Invalid | Invalid |
| VI_I2 | Luhn fail | 4242424242424241 | Invalid | Invalid |
| VI_B1 | Length 15 | 400000000000006 | Invalid | Invalid |
| VI_B2 | Length 16 | 4000000000000002 | Valid | Valid |
| VI_B3 | Length 17 | 40000000000000006 | Invalid | Invalid |
| VI_D4 | 13-digit Visa | 4222222222222 | Valid | **Invalid (LIMITATION)** |
| VI_D5 | 19-digit Visa | 4000000000000000006 | Valid | **Invalid (LIMITATION)** |

Visa also issues 13- and 19-digit numbers; the library hard-codes length 16.

## mastercard - BVA on two prefix ranges

| ID | Boundary | Value | Expected | Actual |
|---|---|---|---|---|
| MC_B1 | 50 (below 51-55) | 5000000000000009 | Invalid | Invalid |
| MC_B2 | 51 (range start) | 5100000000000008 | Valid | Valid |
| MC_B3 | 55 (range end) | 5500000000000004 | Valid | Valid |
| MC_B4 | 56 (above range) | 5600000000000003 | Invalid | Invalid |
| MC_B5 | 2220 (below 2221-2720) | 2220000000000000 | Invalid | Invalid |
| MC_B6 | 2221 (range start) | 2221000000000009 | Valid | Valid |
| MC_B7 | 2720 (range end) | 2720000000000005 | Valid | Valid |
| MC_B8 | 2721 (above range) | 2721000000000004 | Invalid | Invalid |
| MC_B9 | Length 15 | 510000000000003 | Invalid | Invalid |
| MC_B10 | Length 17 | 51000000000000003 | Invalid | Invalid |

## amex - BVA on prefix and length

| ID | Boundary | Value | Expected | Actual |
|---|---|---|---|---|
| AX_B1 | Prefix 33 | 330000000000001 | Invalid | Invalid |
| AX_B2 | Prefix 34 | 340000000000009 | Valid | Valid |
| AX_B3 | Prefix 37 | 370000000000002 | Valid | Valid |
| AX_B4 | Prefix 38 | 380000000000000 | Invalid | Invalid |
| AX_B5 | Length 14 | 37000000000007 | Invalid | Invalid |
| AX_B6 | Length 15 | 370000000000002 | Valid | Valid |
| AX_B7 | Length 16 | 3700000000000007 | Invalid | Invalid |

## Structural testing (branch coverage of card.py)
Full output: `card_coverage_output.txt`

| Test set | Coverage | Missing |
|---|---|---|
| Original tests (tests/test_card.py) | 96% | line 33 (`return False` for empty input) |
| Our tests only | 79% | lines 127-216 = out-of-scope functions; in-scope functions 100% |
| Original + ours | **100%** | - |

Line 33 (empty-input branch of `card_number`) was never executed by the original suite. Our test CN_I1 covers it.

## Mutation testing (mutmut 3.10.0)
Same workaround as iban: the 4 in-scope functions were rewritten from `@validator` to `f = validator(f)` (PEP 318, identical behaviour) only during the run, then reverted with `git checkout`.

| Test set | Mutants | Killed | Survived | Score |
|---|---|---|---|---|
| Original tests (tests/test_card.py) | 61 | 59 | 2 | 96.7% |
| **Our tests** | 61 | **61** | **0** | **100%** |

Mutants that survived the ORIGINAL suite and are killed by OUR tests:

| Mutant | Change | Killed by |
|---|---|---|
| x_card_number__mutmut_2 | empty input: `return False` -> `return True` | CN_I1 (empty string) |
| x_amex__mutmut_4 | `len(value) == 15 and pattern.match(...)` -> `... == 15 or pattern.match(...)` | AX_B5 / AX_B7 (amex prefix, wrong length, valid Luhn) |

Key point: AX_B5/AX_B7 only kill this mutant because their Luhn check digit is correct; otherwise `card_number` would reject them first and the length rule would never be tested.
