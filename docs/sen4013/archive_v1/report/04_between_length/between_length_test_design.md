# between + length - Test Design and Results

Modules: `src/validators/between.py`, `src/validators/length.py` | Test file: `tests/sen4013/test_between_length_ours.py`
Result: 45 passed, 1 xfailed (known defect)

## How the code works
- `between(value, min_val, max_val)`: None value -> invalid; missing bounds replaced by AbsMin/AbsMax (always smaller/greater than anything);
  `min_val > max_val` -> ValueError("`min_val` cannot be greater than `max_val`"); incomparable bounds -> TypeError("Comparison type mismatch");
  result: `min_val <= value <= max_val`. Errors are converted by `@validator` into a ValidationError with a `reason`.
- `length(value, min_val, max_val)`: negative bound -> ValueError with a message; otherwise `bool(between(len(value), ...))`.

## between - Equivalence classes

| ID | Class | Input | Expected | Actual |
|---|---|---|---|---|
| BE_V1 | No bounds | 5 | Valid | Valid |
| BE_V2 | Only min | 5, min 1 | Valid | Valid |
| BE_V3 | Only max | 5, max 10 | Valid | Valid |
| BE_V4 | Both bounds | 5, [1, 10] | Valid | Valid |
| BE_I1 | Below, only min | 0, min 1 | Invalid | Invalid |
| BE_I2 | Above, only max | 11, max 10 | Invalid | Invalid |
| BE_V5 | Float | 13.2, [13, 14] | Valid | Valid |
| BE_V6 | String (lexicographic) | "b", ["a", "c"] | Valid | Valid |
| BE_V7 | datetime | 2000-01-01, [1999, 2001] | Valid | Valid |
| BE_V8 | Infinity, no max | inf, min 0 | Valid | Valid |
| BE_I3 | None value | None, min 1 | Invalid | Invalid |
| BE_I4 | NaN | nan, [0, 10] | Invalid | Invalid |
| BE_I5 | Value type mismatch | "5", [1, 10] | Invalid | Invalid |

## between - Boundary values (range [5, 10])

| ID | Value | Expected | Actual |
|---|---|---|---|
| BE_B1 | 4 (min-1) | Invalid | Invalid |
| BE_B2 | 5 (min) | Valid | Valid |
| BE_B3 | 6 (min+1) | Valid | Valid |
| BE_B4 | 9 (max-1) | Valid | Valid |
| BE_B5 | 10 (max) | Valid | Valid |
| BE_B6 | 11 (max+1) | Invalid | Invalid |
| BE_B7 | 4.999 (min-epsilon) | Invalid | Invalid |
| BE_B8 | 10.001 (max+epsilon) | Invalid | Invalid |
| BE_B9 | min = max = 5: value 5 / 6 | Valid / Invalid | Valid / Invalid |

## between - Error handling

| ID | Input | Expected reason | Actual |
|---|---|---|---|
| BE_E1 | 5, min 10, max 1 | "`min_val` cannot be greater than `max_val`" | as expected |
| BE_E2 | 5, min "a", max 10 | "Comparison type mismatch" | as expected |

## length - Boundary values

| ID | Input | Expected | Actual |
|---|---|---|---|
| LE_B1 | "ab", min 3 | Invalid | Invalid |
| LE_B2 | "abc", min 3 | Valid | Valid |
| LE_B3 | "abcd", min 3 | Valid | Valid |
| LE_B4 | "abcd", max 5 | Valid | Valid |
| LE_B5 | "abcde", max 5 | Valid | Valid |
| LE_B6 | "abcdef", max 5 | Invalid | Invalid |
| LE_B7 | "abc", min 3 = max 3 | Valid | Valid |
| LE_B8 | "", min 0 | Valid | Valid |
| LE_B9 | "", min 1 | Invalid | Invalid |
| LE_B10 | "", max 0 | Valid | Valid |
| LE_B11 | "a", max 0 | Invalid | Invalid |

Rule "bound >= 0" (BVA on the error condition):

| ID | Input | Expected | Actual |
|---|---|---|---|
| LE_E1 | min -1 | Error: "Length cannot be negative. `min_val` is less than zero." | as expected |
| LE_E2 | max -1 | Error: "Length cannot be negative. `max_val` is less than zero." | as expected |
| LE_E3 | min 0 | No error (valid) | as expected |
| LE_E4 | max 0 | No error (valid) | as expected |

## length - Equivalence classes

| ID | Class | Input | Expected | Actual |
|---|---|---|---|---|
| LE_V1 | No bounds | "anything" | Valid | Valid |
| LE_V2 | Turkish letters | "çşğ", [3, 3] | Valid | Valid |
| LE_I1 | None value | None, min 1 | Invalid | Invalid |
| LE_I2 | Non-string (int) | 12345, max 10 | Invalid | Invalid |
| LE_D1 | min 5 > max 2 | "abc" | Invalid with reason | **Invalid, reason lost (DEFECT)** |

LE_D1 root cause: `between()` returns a ValidationError with a reason, but `length()` wraps it in `bool(...)`, so the
configuration error becomes a plain False and the caller cannot tell "string too long" from "wrong configuration".

Validation observation: `length` counts Unicode code points, not visible characters. "é" written as e + combining accent
(2 code points) and a thumbs-up emoji with skin tone (2 code points) are both rejected with max 1, although a user sees one character.

## Structural testing (branch coverage)
Full output: `coverage_output.txt`

| Test set | between.py | length.py |
|---|---|---|
| Original tests | 100% | 100% |
| Our tests | 100% | 100% |
Coverage is 100% for both suites, so coverage cannot tell which suite is stronger. Mutation testing can.

## Mutation testing (mutmut 3.10.0)
Workaround as before: `@validator` -> `f = validator(f)` for between and length, only during the run, reverted afterwards.

| Test set | Mutants | Killed | Survived | Score |
|---|---|---|---|---|
| Original tests (test_between.py + test_length.py) | 39 | 20 | 19 | **51.3%** |
| **Our tests** | 39 | **39** | **0** | **100%** |

**Key finding: the original suite has 100% branch coverage but only 51.3% mutation score.**
Coverage shows the code was executed, not that the tests would detect a fault in it.

Most important mutants that the ORIGINAL suite misses (all killed by our tests):

| Mutant | Change | Meaning | Killed by |
|---|---|---|---|
| x_length__mutmut_20, 23 | `max_val=max_val` -> `max_val=None` / argument removed | `length()` would ignore the maximum completely and still pass the original tests | LE_B6, LE_B11 |
| x_length__mutmut_11, 12 | `max_val < 0` -> `max_val <= 0` / `< 1` | max 0 would wrongly become an error | LE_E4 (max 0, boundary of rule "bound >= 0") |
| x_length__mutmut_5-8, 13-16 | Error message text changed | Original tests only check "invalid", not the message | LE_E1, LE_E2 |
| x_between__mutmut_8-14 | Error message text changed | Same as above | BE_E1, BE_E2 |
