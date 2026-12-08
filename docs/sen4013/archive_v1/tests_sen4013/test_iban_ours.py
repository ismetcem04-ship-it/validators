"""SEN4013 - Functional tests for validators.iban (Equivalence Partitioning + Boundary Value Analysis)."""

import pytest

from validators import ValidationError, iban

# ---------------------------------------------------------------------------
# Equivalence Partitioning - valid classes
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("V1_valid_TR", "TR330006100519786457841326"),
        ("V2_valid_GB_letters_in_bban", "GB82WEST12345698765432"),
        ("V3_lowercase", "gb82west12345698765432"),
    ],
)
def test_iban_valid_classes(test_id, value):
    assert iban(value) is True


# ---------------------------------------------------------------------------
# Equivalence Partitioning - invalid classes
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value"),
    [
        ("I1_empty_string", ""),
        ("I2_digit_in_country_code", "1282WEST12345698765432"),
        ("I3_non_ascii_country_code", "\u00c7B82WEST12345698765432"),
        ("I4_letters_as_check_digits", "GBAAWEST12345698765432"),
        ("I5_print_format_with_spaces", "GB82 WEST 1234 5698 7654 32"),
        ("I6_special_characters", "GB82-WEST-1234-5698-7654-32"),
        ("I7_mod97_single_digit_typo", "GB82WEST12345698765433"),
    ],
)
def test_iban_invalid_classes(test_id, value):
    assert isinstance(iban(value), ValidationError)


# ---------------------------------------------------------------------------
# Equivalence Partitioning - specification (ISO 13616) conformance
# These are KNOWN DEFECTS: the library accepts them, the standard does not.
# xfail(strict=True) documents the incident; if the library is fixed,
# the test will start passing and pytest will flag it.
# ---------------------------------------------------------------------------
@pytest.mark.xfail(strict=True, reason="Known defect: country code is not checked against ISO 13616")
def test_iban_I8_nonexistent_country_code():
    assert isinstance(iban("ZZ8112345678901"), ValidationError)


@pytest.mark.xfail(strict=True, reason="Known defect: country-specific length is not checked (DE must be 22 chars)")
def test_iban_I9_wrong_length_for_country():
    assert isinstance(iban("DE03123456789012345"), ValidationError)


# ---------------------------------------------------------------------------
# Boundary Value Analysis - BBAN length rule {11,30} implemented in the code
# Check digits are computed so every value PASSES mod-97:
# only the length varies (single variable isolated).
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("B1_bban_len_10_below_min", "GB681111111111", False),
        ("B2_bban_len_11_min", "GB0611111111111", True),
        ("B3_bban_len_12_above_min", "GB65111111111111", True),
        ("B4_bban_len_29_below_max", "GB4411111111111111111111111111111", True),
        ("B5_bban_len_30_max", "GB57111111111111111111111111111111", True),
        ("B6_bban_len_31_above_max", "GB901111111111111111111111111111111", False),
    ],
)
def test_iban_bban_length_boundaries(test_id, value, expected_valid):
    result = iban(value)
    if expected_valid:
        assert result is True
    else:
        assert isinstance(result, ValidationError)
