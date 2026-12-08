# cron - Test Design and Results

Module: `src/validators/cron.py` | Test file: `tests/sen4013/test_cron_ours.py`
Result: 55 passed, 4 xfailed (known defects / limitations)

## How the code works
- Empty input -> invalid. Input is split on whitespace; not exactly 5 fields -> `ValueError("Badly formatted cron string")`,
  converted by `@validator` into a ValidationError with that `reason`.
- Fields and limits: minute 0-59, hour 0-23, day 1-31, month 1-12, weekday 0-7.
- Each field is a comma-separated list; each item is `*`, a number, a range `a-b` (a <= b), optionally with a step `/n` (n >= 1).
- Numbers are checked with `str.isdecimal()`.

## Test design rule
In BVA tests only ONE field changes; the other four fields stay `*`.

## Equivalence classes

| ID | Class | Value | Expected | Actual |
|---|---|---|---|---|
| V1 | All wildcards | `* * * * *` | Valid | Valid |
| V2 | All numbers | `30 12 15 6 3` | Valid | Valid |
| V3 | Step on wildcard | `*/5 * * * *` | Valid | Valid |
| V4 | Range | `0 9-17 * * *` | Valid | Valid |
| V5 | Range with step | `1-30/2 * * * *` | Valid | Valid |
| V6 | Number with step | `5/10 * * * *` | Valid | Valid |
| V7 | List | `0,15,30,45 * * * *` | Valid | Valid |
| V8 | Mixed list | `0 8-12,14,16-18 * * 1-5` | Valid | Valid |
| V9 | Surrounding whitespace / tabs | `\t* * * * *  ` | Valid | Valid |
| I1 | Empty string | `""` | Invalid | Invalid |
| I2 | Four fields | `* * * *` | Invalid | Invalid |
| I3 | Six fields | `* * * * * *` | Invalid | Invalid |
| I4 | Letters | `a * * * *` | Invalid | Invalid |
| I5 | Negative number | `-1 * * * *` | Invalid | Invalid |
| I6 | Reversed range | `30-20 * * * *` | Invalid | Invalid |
| I7 | Range with three parts | `1-2-3 * * * *` | Invalid | Invalid |
| I8 | Wildcard inside range | `*-5 * * * *` | Invalid | Invalid |
| I9 | Step not a number | `*/a * * * *` | Invalid | Invalid |
| I10 | Step missing | `*/ * * * *` | Invalid | Invalid |
| I11 | Base missing | `/5 * * * *` | Invalid | Invalid |
| I12 | Empty list item | `1,,2 * * * *` | Invalid | Invalid |
| I13 | Trailing comma | `1, * * * *` | Invalid | Invalid |
| I14 | Macro (not supported) | `@daily` | Invalid | Invalid |

## Boundary values - field limits

| Field | Below min | Min | Max | Above max |
|---|---|---|---|---|
| minute (0-59) | (-1 = I5) | 0 Valid | 59 Valid | 60 Invalid |
| hour (0-23) | - | 0 Valid | 23 Valid | 24 Invalid |
| day (1-31) | 0 Invalid | 1 Valid | 31 Valid | 32 Invalid |
| month (1-12) | 0 Invalid | 1 Valid | 12 Valid | 13 Invalid |
| weekday (0-7) | - | 0 Valid | 7 Valid | 8 Invalid |
Extra: range end 60 (`0-60`) Invalid; range start = end (`5-5`) Valid. All actual results = expected.

## Boundary values - step (rule n >= 1)

| ID | Value | Expected | Actual |
|---|---|---|---|
| S1 | `*/0 * * * *` | Invalid | Invalid |
| S2 | `*/1 * * * *` | Valid | Valid |
| S3 | `*/2 * * * *` | Valid | Valid |
| S4 | `1-5/0 * * * *` | Invalid | Invalid |
| S5 | `1-5/1 * * * *` | Valid | Valid |

## Specification conformance (crontab(5))

| ID | Case | Value | Expected | Actual |
|---|---|---|---|---|
| D1 | Arabic-Indic digit five | `٥ * * * *` | Invalid | **Valid (DEFECT)** |
| D2 | Fullwidth digit five | `５ * * * *` | Invalid | **Valid (DEFECT)** |
| D3 | Month name | `0 0 1 JAN *` | Valid | **Invalid (LIMITATION)** |
| D4 | Weekday name | `0 9 * * MON` | Valid | **Invalid (LIMITATION)** |
Root cause of D1/D2: `str.isdecimal()` is True for any Unicode decimal digit (same root cause as card D2/D3).

Validation observation: `0 0 31 2 *` (31 February) and `0 0 31 4 *` (31 April) are accepted. Fields are checked
independently, so the string is syntactically valid but the job can never run. Real cron behaves the same, so this is
recorded as a validation finding (does the product meet the user's real need?), not as a verification defect.

## Structural testing (branch coverage of cron.py)
Full output: `cron_coverage_output.txt`

| Test set | Coverage | Missing |
|---|---|---|
| Original tests (tests/test_cron.py) | 90% | 29 (non-numeric item), 56 (empty input), 70 (invalid month) |
| **Our tests only** | **100%** | - |
| Original + ours | 100% | - |

## Mutation testing (mutmut 3.10.0) - mutation-guided test improvement
Same workaround as iban/card: `@validator def cron` -> `cron = validator(cron)` (PEP 318) only during the run, reverted afterwards.

| Test set | Mutants | Killed | Survived | Score |
|---|---|---|---|---|
| Original tests (tests/test_cron.py) | 113 | 95 | 18 | 84.1% |
| Our tests - iteration 1 (EP + BVA) | 113 | 102 | 11 | 90.3% |
| **Our tests - iteration 2 (after mutation analysis)** | 113 | **110** | **3** | **97.3%** |
| Iteration 2, excluding 3 equivalent mutants | 110 | 110 | 0 | 100% adjusted |

### What iteration 1 missed and how iteration 2 fixed it

| Surviving mutants | Change | Gap in our tests | Test added |
|---|---|---|---|
| mutmut_38, 39, 40, 41 | `<=` -> `<` in range check `min <= start <= max`, `min <= end <= max` | We tested single numbers at the limits, but no RANGE started or ended exactly at a limit | R1-R4: `0-5`, `59-59`, `0-0`, `0-59` |
| x_cron mutmut_4, 5, 6, 7 | Error message text changed / removed | We checked that 6 fields is invalid, but not the reason message | Check `result.reason == "Badly formatted cron string"` |

Lesson: BVA was applied to single values but not to range endpoints; mutation testing exposed this blind spot.

### Remaining surviving mutants (equivalent)

| Mutant | Change | Why equivalent |
|---|---|---|
| mutmut_5 | `item.partition("/")` -> `item.rpartition("/")` | Differs only for items with 2+ slashes (e.g. `1/2/3`); in both versions one part is non-numeric, so the result is invalid either way. |
| mutmut_22 | `or not parts[1].isdecimal()` -> `and not ...` | Mutant skips the early return for e.g. `a-5`, but `int("a")` then raises ValueError, which `@validator` converts to ValidationError: still invalid. |
| mutmut_27 | `parts[0].isdecimal()` -> `parts[1].isdecimal()` | Same as mutmut_22: non-numeric start reaches `int()`, ValueError -> ValidationError, still invalid. |
mutmut_22 and mutmut_27 are equivalent at the level of the public result (valid / invalid); only the internal path differs.
