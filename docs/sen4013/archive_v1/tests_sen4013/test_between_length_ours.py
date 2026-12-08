"""SEN4013 - Functional tests for validators.between and validators.length.

Techniques: Equivalence Partitioning (EP) + Boundary Value Analysis (BVA).
between(value, min_val, max_val): valid if min_val <= value <= max_val (bounds optional).
length(value, min_val, max_val): valid if min_val <= len(value) <= max_val; negative bounds are errors.
"""

from datetime import datetime

import pytest

from validators import ValidationError, between, length


def is_valid(result):
    return result is True


def is_invalid(result):
    return isinstance(result, ValidationError)


# ===========================================================================
# between
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        # EP - which bounds are given
        ("BE_V1_no_bounds", 5, {}, True),
        ("BE_V2_only_min", 5, {"min_val": 1}, True),
        ("BE_V3_only_max", 5, {"max_val": 10}, True),
        ("BE_V4_both_bounds", 5, {"min_val": 1, "max_val": 10}, True),
        ("BE_I1_below_only_min", 0, {"min_val": 1}, False),
        ("BE_I2_above_only_max", 11, {"max_val": 10}, False),
        # EP - value types
        ("BE_V5_float", 13.2, {"min_val": 13, "max_val": 14}, True),
        ("BE_V6_string_lexicographic", "b", {"min_val": "a", "max_val": "c"}, True),
        ("BE_V7_datetime", datetime(2000, 1, 1), {"min_val": datetime(1999, 1, 1), "max_val": datetime(2001, 1, 1)}, True),
        ("BE_V8_infinity_no_max", float("inf"), {"min_val": 0}, True),
        ("BE_I3_none_value", None, {"min_val": 1}, False),
        ("BE_I4_nan", float("nan"), {"min_val": 0, "max_val": 10}, False),
        ("BE_I5_value_type_mismatch", "5", {"min_val": 1, "max_val": 10}, False),
    ],
)
def test_between_equivalence_classes(test_id, value, kwargs, expected_valid):
    result = between(value, **kwargs)
    assert is_valid(result) if expected_valid else is_invalid(result)


# BVA - range [5, 10] with integers and with small float steps
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("BE_B1_min_minus_1", 4, False),
        ("BE_B2_min", 5, True),
        ("BE_B3_min_plus_1", 6, True),
        ("BE_B4_max_minus_1", 9, True),
        ("BE_B5_max", 10, True),
        ("BE_B6_max_plus_1", 11, False),
        ("BE_B7_min_minus_epsilon", 4.999, False),
        ("BE_B8_max_plus_epsilon", 10.001, False),
    ],
)
def test_between_boundaries(test_id, value, expected_valid):
    result = between(value, min_val=5, max_val=10)
    assert is_valid(result) if expected_valid else is_invalid(result)


def test_between_BE_B9_min_equals_max():
    assert is_valid(between(5, min_val=5, max_val=5))
    assert is_invalid(between(6, min_val=5, max_val=5))


# Error handling - wrong configuration must be reported with a reason
def test_between_E1_min_greater_than_max():
    result = between(5, min_val=10, max_val=1)
    assert is_invalid(result)
    assert result.reason == "`min_val` cannot be greater than `max_val`"


def test_between_E2_bounds_type_mismatch():
    result = between(5, min_val="a", max_val=10)
    assert is_invalid(result)
    assert result.reason == "Comparison type mismatch"


# ===========================================================================
# length
# ===========================================================================
# BVA - min_val = 3 and max_val = 5
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        ("LE_B1_len_2_below_min", "ab", {"min_val": 3}, False),
        ("LE_B2_len_3_min", "abc", {"min_val": 3}, True),
        ("LE_B3_len_4_above_min", "abcd", {"min_val": 3}, True),
        ("LE_B4_len_4_below_max", "abcd", {"max_val": 5}, True),
        ("LE_B5_len_5_max", "abcde", {"max_val": 5}, True),
        ("LE_B6_len_6_above_max", "abcdef", {"max_val": 5}, False),
        ("LE_B7_exact_length", "abc", {"min_val": 3, "max_val": 3}, True),
        ("LE_B8_empty_min_0", "", {"min_val": 0}, True),
        ("LE_B9_empty_min_1", "", {"min_val": 1}, False),
        ("LE_B10_max_0_empty", "", {"max_val": 0}, True),
        ("LE_B11_max_0_one_char", "a", {"max_val": 0}, False),
    ],
)
def test_length_boundaries(test_id, value, kwargs, expected_valid):
    result = length(value, **kwargs)
    assert is_valid(result) if expected_valid else is_invalid(result)


@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        ("LE_V1_no_bounds", "anything", {}, True),
        ("LE_V2_unicode_letters", "çşğ", {"min_val": 3, "max_val": 3}, True),
        ("LE_I1_none_value", None, {"min_val": 1}, False),
        ("LE_I2_int_value", 12345, {"max_val": 10}, False),
    ],
)
def test_length_equivalence_classes(test_id, value, kwargs, expected_valid):
    result = length(value, **kwargs)
    assert is_valid(result) if expected_valid else is_invalid(result)


# Error handling - negative bounds (BVA on the rule "bound >= 0")
@pytest.mark.parametrize(
    ("test_id", "kwargs", "reason"),
    [
        ("LE_E1_min_minus_1", {"min_val": -1}, "Length cannot be negative. `min_val` is less than zero."),
        ("LE_E2_max_minus_1", {"max_val": -1}, "Length cannot be negative. `max_val` is less than zero."),
    ],
)
def test_length_negative_bounds_error(test_id, kwargs, reason):
    result = length("abc", **kwargs)
    assert is_invalid(result)
    assert result.reason == reason


@pytest.mark.parametrize(("test_id", "kwargs"), [("LE_E3_min_0", {"min_val": 0}), ("LE_E4_max_0", {"max_val": 0})])
def test_length_zero_bounds_are_allowed(test_id, kwargs):
    # 0 is the boundary of the rule "bound >= 0": it must NOT raise an error
    result = length("", **kwargs)
    assert is_valid(result)


# Known defect: with min_val > max_val, between() reports a reason, but length()
# converts the inner ValidationError to plain False, so the configuration error is lost.
@pytest.mark.xfail(strict=True, reason="Known defect: length() hides the min_val > max_val configuration error")
def test_length_D1_min_greater_than_max_reason_lost():
    result = length("abc", min_val=5, max_val=2)
    assert is_invalid(result)
    assert getattr(result, "reason", "") == "`min_val` cannot be greater than `max_val`"


# Validation observation: length counts Unicode code points, not visible characters.
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("O1_e_plus_combining_accent", "é"),  # displayed as one letter: é
        ("O2_emoji_with_skin_tone", "\U0001F44D\U0001F3FD"),  # displayed as one emoji
    ],
)
def test_length_observation_counts_code_points(test_id, value):
    assert is_invalid(length(value, max_val=1))
