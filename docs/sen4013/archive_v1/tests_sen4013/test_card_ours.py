"""SEN4013 - Functional tests for validators.card (card_number, visa, mastercard, amex).

Techniques: Equivalence Partitioning (EP) + Boundary Value Analysis (BVA).
All BVA values are generated with a correct Luhn check digit, so only the
variable under test (prefix or length) changes (single variable isolated).
"""

import pytest

from validators import ValidationError, amex, card_number, mastercard, visa


def is_valid(result):
    return result is True


def is_invalid(result):
    return isinstance(result, ValidationError)


# ---------------------------------------------------------------------------
# card_number (Luhn algorithm) - Equivalence Partitioning
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("CN_V1_valid_16_digits", "4242424242424242"),
        ("CN_V2_valid_15_digits", "378282246310005"),
        ("CN_V3_valid_19_digits", "4000000000000000006"),
    ],
)
def test_card_number_valid_classes(test_id, value):
    assert is_valid(card_number(value))


@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("CN_I1_empty_string", ""),
        ("CN_I2_none", None),
        ("CN_I3_letters", "4242abcd42424242"),
        ("CN_I4_spaces", "4242 4242 4242 4242"),
        ("CN_I5_dashes", "4242-4242-4242-4242"),
        ("CN_I6_luhn_check_digit_wrong", "4242424242424241"),
        ("CN_I7_negative_sign", "-4242424242424242"),
    ],
)
def test_card_number_invalid_classes(test_id, value):
    assert is_invalid(card_number(value))


# Specification conformance: KNOWN DEFECTS (library accepts, real card numbers would not)
@pytest.mark.xfail(strict=True, reason="Known defect: no length check, a single digit '0' passes Luhn")
def test_card_number_D1_too_short():
    assert is_invalid(card_number("0"))


@pytest.mark.xfail(strict=True, reason="Known defect: int() accepts non-ASCII Unicode digits (fullwidth)")
def test_card_number_D2_fullwidth_digits():
    assert is_invalid(card_number("４２４２" * 4))


@pytest.mark.xfail(strict=True, reason="Known defect: int() accepts non-ASCII Unicode digits (Arabic-Indic)")
def test_card_number_D3_arabic_indic_digits():
    assert is_invalid(card_number("٤٢٤٢" * 4))


# ---------------------------------------------------------------------------
# visa - EP + BVA (prefix "4", length 16)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("VI_V1_valid", "4242424242424242", True),
        ("VI_I1_wrong_prefix_5", "5100000000000008", False),
        ("VI_I2_luhn_fail", "4242424242424241", False),
        ("VI_B1_len_15", "400000000000006", False),
        ("VI_B2_len_16", "4000000000000002", True),
        ("VI_B3_len_17", "40000000000000006", False),
    ],
)
def test_visa(test_id, value, expected_valid):
    result = visa(value)
    assert is_valid(result) if expected_valid else is_invalid(result)


# Visa issues 13- and 19-digit card numbers too; the library hard-codes length 16.
@pytest.mark.xfail(strict=True, reason="Known limitation: 13-digit Visa numbers are rejected")
def test_visa_D4_13_digits():
    assert is_valid(visa("4222222222222"))


@pytest.mark.xfail(strict=True, reason="Known limitation: 19-digit Visa numbers are rejected")
def test_visa_D5_19_digits():
    assert is_valid(visa("4000000000000000006"))


# ---------------------------------------------------------------------------
# mastercard - BVA on both prefix ranges: 51-55 and 2221-2720 (length 16)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("MC_B1_prefix_50_below_range", "5000000000000009", False),
        ("MC_B2_prefix_51_range_start", "5100000000000008", True),
        ("MC_B3_prefix_55_range_end", "5500000000000004", True),
        ("MC_B4_prefix_56_above_range", "5600000000000003", False),
        ("MC_B5_prefix_2220_below_range", "2220000000000000", False),
        ("MC_B6_prefix_2221_range_start", "2221000000000009", True),
        ("MC_B7_prefix_2720_range_end", "2720000000000005", True),
        ("MC_B8_prefix_2721_above_range", "2721000000000004", False),
        ("MC_B9_len_15", "510000000000003", False),
        ("MC_B10_len_17", "51000000000000003", False),
    ],
)
def test_mastercard_boundaries(test_id, value, expected_valid):
    result = mastercard(value)
    assert is_valid(result) if expected_valid else is_invalid(result)


# ---------------------------------------------------------------------------
# amex - BVA on prefixes 34/37 and length 15
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("AX_B1_prefix_33", "330000000000001", False),
        ("AX_B2_prefix_34", "340000000000009", True),
        ("AX_B3_prefix_37", "370000000000002", True),
        ("AX_B4_prefix_38", "380000000000000", False),
        ("AX_B5_len_14", "37000000000007", False),
        ("AX_B6_len_15", "370000000000002", True),
        ("AX_B7_len_16", "3700000000000007", False),
    ],
)
def test_amex_boundaries(test_id, value, expected_valid):
    result = amex(value)
    assert is_valid(result) if expected_valid else is_invalid(result)
