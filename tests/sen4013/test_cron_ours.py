"""SEN4013 - Share B - cron()  (src/validators/cron.py)

Specification used as test oracle
    * Library docstring: valid cron string = 5 whitespace-separated fields.
    * Field ranges (crontab(5) and the implementation): minute 0-59, hour 0-23,
      day-of-month 1-31, month 1-12, day-of-week 0-7 (0 and 7 = Sunday).
    * Item syntax per field: '*', single number, range 'a-b' with a <= b,
      comma-separated list, optional step '/n' with n >= 1.

Equivalence classes (whole string)
    Valid    V1 all wildcards  V2 single values  V3 list  V4 range  V5 '*/n' step
             V6 range with step  V7 number with step  V8 tabs / surrounding spaces
    Invalid  I1 empty  I2 4 fields  I3 6 fields  I4 non-numeric item  I5 step 0
             I6 non-numeric step  I7 reversed range  I8 range with 3 parts
             I9 range with empty start  I10 empty list item  I11 not a string

Boundary values
    For each of the five fields: min-1, min, max, max+1 (minute 59|60, hour 23|24,
    day 0|1 and 31|32, month 0|1 and 12|13, weekday 7|8). For ranges: start = end,
    start = max, end = min. For steps: 0 | 1.
"""

import pytest

from validators import ValidationError, cron

from .helpers import Case, Incident, check, incident_params, params

EP_CASES = [
    Case("TC-CRON-EP-01", "EP", "V1 all wildcards", "* * * * *", True),
    Case("TC-CRON-EP-02", "EP", "V2 single values in every field", "30 12 15 6 3", True),
    Case("TC-CRON-EP-03", "EP", "V3 comma list", "0,15,30,45 * * * *", True),
    Case("TC-CRON-EP-04", "EP", "V4 range", "* 9-17 * * *", True),
    Case("TC-CRON-EP-05", "EP", "V5 wildcard with step", "*/5 * * * *", True),
    Case("TC-CRON-EP-06", "EP", "V6 range with step", "1-30/2 * * * *", True),
    Case("TC-CRON-EP-07", "EP", "V7 single number with step", "5/10 * * * *", True),
    Case("TC-CRON-EP-08", "EP", "V8 tab separated, surrounding spaces", "  *\t*\t*\t*\t*  ", True),
    Case("TC-CRON-EP-09", "EP", "I1 empty string", "", False),
    Case("TC-CRON-EP-10", "EP", "I2 only 4 fields", "* * * *", False),
    Case("TC-CRON-EP-11", "EP", "I3 6 fields (seconds field)", "* * * * * *", False),
    Case("TC-CRON-EP-12", "EP", "I4 non-numeric item", "a * * * *", False),
    Case("TC-CRON-EP-13", "EP", "I5 step 0", "*/0 * * * *", False),
    Case("TC-CRON-EP-14", "EP", "I6 non-numeric step", "*/a * * * *", False),
    Case("TC-CRON-EP-15", "EP", "I7 reversed range (docstring example)", "30-20 * * * *", False),
    Case("TC-CRON-EP-16", "EP", "I8 range with three parts", "1-2-3 * * * *", False),
    Case("TC-CRON-EP-17", "EP", "I9 range without start", "-5 * * * *", False),
    Case("TC-CRON-EP-18", "EP", "I10 empty item in list", "1,,2 * * * *", False),
    Case("TC-CRON-EP-19", "EP", "I5 step 0 on a range", "1-5/0 * * * *", False),
]

BVA_CASES = [
    Case("TC-CRON-BVA-01", "BVA", "minute 0 (min)", "0 * * * *", True),
    Case("TC-CRON-BVA-02", "BVA", "minute 59 (max)", "59 * * * *", True),
    Case("TC-CRON-BVA-03", "BVA", "minute 60 (max+1)", "60 * * * *", False),
    Case("TC-CRON-BVA-04", "BVA", "hour 0 (min)", "* 0 * * *", True),
    Case("TC-CRON-BVA-05", "BVA", "hour 23 (max)", "* 23 * * *", True),
    Case("TC-CRON-BVA-06", "BVA", "hour 24 (max+1)", "* 24 * * *", False),
    Case("TC-CRON-BVA-07", "BVA", "day 0 (min-1)", "* * 0 * *", False),
    Case("TC-CRON-BVA-08", "BVA", "day 1 (min)", "* * 1 * *", True),
    Case("TC-CRON-BVA-09", "BVA", "day 31 (max)", "* * 31 * *", True),
    Case("TC-CRON-BVA-10", "BVA", "day 32 (max+1)", "* * 32 * *", False),
    Case("TC-CRON-BVA-11", "BVA", "month 0 (min-1)", "* * * 0 *", False),
    Case("TC-CRON-BVA-12", "BVA", "month 1 (min)", "* * * 1 *", True),
    Case("TC-CRON-BVA-13", "BVA", "month 12 (max)", "* * * 12 *", True),
    Case("TC-CRON-BVA-14", "BVA", "month 13 (max+1)", "* * * 13 *", False),
    Case("TC-CRON-BVA-15", "BVA", "weekday 0 (min, Sunday)", "* * * * 0", True),
    Case("TC-CRON-BVA-16", "BVA", "weekday 7 (max, Sunday)", "* * * * 7", True),
    Case("TC-CRON-BVA-17", "BVA", "weekday 8 (max+1)", "* * * * 8", False),
    Case("TC-CRON-BVA-18", "BVA", "range end 60 (max+1)", "0-60 * * * *", False),
    Case("TC-CRON-BVA-19", "BVA", "step 1 (smallest legal step)", "*/1 * * * *", True),
]

# Added after mutation analysis of the project's own tests (13 mutants survived in cron.py).
MUTATION_CASES = [
    Case("TC-CRON-MUT-01", "MUT", "range start = end (kills `start < end`, #33)", "5-5 * * * *", True),
    Case("TC-CRON-MUT-02", "MUT", "range start = max (kills `start < max_val`, #30)", "59-59 * * * *", True),
    Case("TC-CRON-MUT-03", "MUT", "range end = min (kills `min_val < end`, #31)", "0-0 * * * *", True),
    Case("TC-CRON-MUT-04", "MUT", "non-numeric range start (kills #21)", "a-5 * * * *", False),
    Case("TC-CRON-MUT-05", "MUT", "step 1 on a range (kills `int(step) <= 1` / `< 2`, #6 #7)", "0-30/1 * * * *", True),
    # Second iteration: "a-5" did not kill #21 because int("a") raises anyway. "+5" is not
    # isdecimal() but int("+5") == 5, so only the parts[0] check rejects it.
    Case("TC-CRON-MUT-06", "MUT", "signed range start '+5' (kills #21)", "+5-10 * * * *", False),
]

# Validation (not verification) example: the string satisfies the specification, but a job
# scheduled on 31 February never runs. The validator is "right" yet does not serve the purpose.
VALIDATION_CASES = [
    Case("TC-CRON-VAL-01", "VAL", "31 February: syntactically valid, never fires", "0 0 31 2 *", True),
]


@params(EP_CASES + BVA_CASES + MUTATION_CASES + VALIDATION_CASES)
def test_cron(case):
    check(cron, case)


@pytest.mark.parametrize("value", ["* * * *", "* * * * * *"], ids=["TC-CRON-MUT-06a", "TC-CRON-MUT-06b"])
def test_cron_bad_field_count_reason(value):
    """Kills mutant #44: the error message of a wrong field count is part of the contract."""
    with pytest.raises(ValidationError) as exc:
        cron(value, r_ve=True)
    assert exc.value.reason == "Badly formatted cron string"


INCIDENTS = [
    Incident(
        "INC-07",
        Case("TC-CRON-INC-07", "ROB", "integer instead of string", 123, False),
        oracle="validator contract (utils.validator): return True or ValidationError, never raise",
        actual="raises AttributeError: 'int' object has no attribute 'strip'",
    ),
    Incident(
        "INC-08",
        Case("TC-CRON-INC-08", "EP", "Arabic-Indic digit five in minute field", "٥ * * * *", False),
        oracle="crontab(5): numbers are ASCII decimal digits",
        actual="returns True - str.isdecimal() and int() accept any Unicode decimal digit",
    ),
]


@incident_params(INCIDENTS)
def test_cron_incidents(incident):
    check(cron, incident.case)
