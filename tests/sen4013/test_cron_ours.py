"""SEN4013 - Functional tests for validators.cron.

Techniques: Equivalence Partitioning (EP) + Boundary Value Analysis (BVA).
A cron string has 5 fields: minute (0-59), hour (0-23), day (1-31),
month (1-12), weekday (0-7). Each field item can be '*', a number,
a range 'a-b', a step 'x/n' (n >= 1) or a comma-separated list.
In BVA tests only ONE field changes; the other four stay '*'.
"""

import pytest

from validators import ValidationError, cron


def is_valid(result):
    return result is True


def is_invalid(result):
    return isinstance(result, ValidationError)


# ---------------------------------------------------------------------------
# Equivalence Partitioning - valid classes
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("V1_all_wildcards", "* * * * *"),
        ("V2_all_numbers", "30 12 15 6 3"),
        ("V3_step_on_wildcard", "*/5 * * * *"),
        ("V4_range", "0 9-17 * * *"),
        ("V5_range_with_step", "1-30/2 * * * *"),
        ("V6_number_with_step", "5/10 * * * *"),
        ("V7_list", "0,15,30,45 * * * *"),
        ("V8_mixed_list", "0 8-12,14,16-18 * * 1-5"),
        ("V9_surrounding_whitespace_and_tabs", "\t* * * * *  "),
    ],
)
def test_cron_valid_classes(test_id, value):
    assert is_valid(cron(value))


# ---------------------------------------------------------------------------
# Equivalence Partitioning - invalid classes
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("I1_empty_string", ""),
        ("I2_four_fields", "* * * *"),
        ("I3_six_fields", "* * * * * *"),
        ("I4_letters", "a * * * *"),
        ("I5_negative_number", "-1 * * * *"),
        ("I6_reversed_range", "30-20 * * * *"),
        ("I7_range_with_three_parts", "1-2-3 * * * *"),
        ("I8_wildcard_in_range", "*-5 * * * *"),
        ("I9_step_not_a_number", "*/a * * * *"),
        ("I10_step_missing", "*/ * * * *"),
        ("I11_base_missing", "/5 * * * *"),
        ("I12_empty_list_item", "1,,2 * * * *"),
        ("I13_trailing_comma", "1, * * * *"),
        ("I14_macro_not_supported", "@daily"),
    ],
)
def test_cron_invalid_classes(test_id, value):
    assert is_invalid(cron(value))


# ---------------------------------------------------------------------------
# Boundary Value Analysis - every field: below min, min, max, above max
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("B_minute_0_min", "0 * * * *", True),
        ("B_minute_59_max", "59 * * * *", True),
        ("B_minute_60_above_max", "60 * * * *", False),
        ("B_hour_0_min", "* 0 * * *", True),
        ("B_hour_23_max", "* 23 * * *", True),
        ("B_hour_24_above_max", "* 24 * * *", False),
        ("B_day_0_below_min", "* * 0 * *", False),
        ("B_day_1_min", "* * 1 * *", True),
        ("B_day_31_max", "* * 31 * *", True),
        ("B_day_32_above_max", "* * 32 * *", False),
        ("B_month_0_below_min", "* * * 0 *", False),
        ("B_month_1_min", "* * * 1 *", True),
        ("B_month_12_max", "* * * 12 *", True),
        ("B_month_13_above_max", "* * * 13 *", False),
        ("B_weekday_0_min", "* * * * 0", True),
        ("B_weekday_7_max", "* * * * 7", True),
        ("B_weekday_8_above_max", "* * * * 8", False),
        ("B_range_end_60_above_max", "0-60 * * * *", False),
        ("B_range_start_equals_end", "5-5 * * * *", True),
    ],
)
def test_cron_field_boundaries(test_id, value, expected_valid):
    result = cron(value)
    assert is_valid(result) if expected_valid else is_invalid(result)


# ---------------------------------------------------------------------------
# Boundary Value Analysis - step value (rule: step >= 1)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("S1_step_0_below_min", "*/0 * * * *", False),
        ("S2_step_1_min", "*/1 * * * *", True),
        ("S3_step_2_above_min", "*/2 * * * *", True),
        ("S4_range_step_0", "1-5/0 * * * *", False),
        ("S5_range_step_1", "1-5/1 * * * *", True),
    ],
)
def test_cron_step_boundaries(test_id, value, expected_valid):
    result = cron(value)
    assert is_valid(result) if expected_valid else is_invalid(result)


# ---------------------------------------------------------------------------
# Specification conformance (crontab(5) format)
# ---------------------------------------------------------------------------
@pytest.mark.xfail(strict=True, reason="Known defect: str.isdecimal() accepts non-ASCII digits (Arabic-Indic five)")
def test_cron_D1_arabic_indic_digit():
    assert is_invalid(cron("٥ * * * *"))


@pytest.mark.xfail(strict=True, reason="Known defect: str.isdecimal() accepts non-ASCII digits (fullwidth five)")
def test_cron_D2_fullwidth_digit():
    assert is_invalid(cron("５ * * * *"))


@pytest.mark.xfail(strict=True, reason="Known limitation: month names (JAN-DEC) from crontab(5) are not supported")
def test_cron_D3_month_name():
    assert is_valid(cron("0 0 1 JAN *"))


@pytest.mark.xfail(strict=True, reason="Known limitation: weekday names (SUN-SAT) from crontab(5) are not supported")
def test_cron_D4_weekday_name():
    assert is_valid(cron("0 9 * * MON"))


# Validation observation (not a defect of syntax checking):
# fields are checked independently, so impossible dates are accepted.
# Real cron also accepts them, but such a job would never run.
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("O1_february_31", "0 0 31 2 *"),
        ("O2_april_31", "0 0 31 4 *"),
    ],
)
def test_cron_observation_impossible_dates_accepted(test_id, value):
    assert is_valid(cron(value))


# ---------------------------------------------------------------------------
# ITERATION 2 - tests added after mutation analysis (surviving mutants)
# ---------------------------------------------------------------------------
# BVA on RANGE endpoints (a-b). Iteration 1 tested single numbers at the
# field limits but no range started or ended exactly at a limit, so mutants
# changing `<=` to `<` in the range check survived (mutmut_38..41).
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("R1_range_start_at_min", "0-5 * * * *", True),
        ("R2_range_start_at_max", "59-59 * * * *", True),
        ("R3_range_end_at_min", "0-0 * * * *", True),
        ("R4_range_end_at_max", "0-59 * * * *", True),
    ],
)
def test_cron_range_endpoint_boundaries(test_id, value, expected_valid):
    result = cron(value)
    assert is_valid(result) if expected_valid else is_invalid(result)


# The error message for a wrong number of fields is part of the public
# behaviour (ValidationError.reason). Without checking it, mutants that
# changed the message survived (mutmut_4..7).
@pytest.mark.parametrize("value", ["* * * *", "* * * * * *"])
def test_cron_wrong_field_count_error_message(value):
    result = cron(value)
    assert is_invalid(result)
    assert result.reason == "Badly formatted cron string"
