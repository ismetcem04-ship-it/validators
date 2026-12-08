"""SEN4013 - Share B - length()  (src/validators/length.py)

Specification used as test oracle (library docstring)
    * True if min_val <= len(value) <= max_val; a missing bound is not checked.
    * ValueError (returned as ValidationError) if min_val or max_val is negative.

Equivalence classes
    Valid    V1 length inside [min,max]  V2 only min  V3 only max  V4 empty string, min 0
    Invalid  I1 too short  I2 too long  I3 negative min_val  I4 negative max_val
             I5 value without len() (int, None)

Boundary values
    Length for [3, 5]: 2, 3, 4, 5, 6.
    Parameter domain (bounds must be >= 0): min_val -1 | 0, max_val -1 | 0.
"""

import pytest

from validators import ValidationError, length

from .helpers import Case, check, params

EP_CASES = [
    Case("TC-LEN-EP-01", "EP", "V1 length 9 inside [2, 10]", "something", True, {"min_val": 2, "max_val": 10}),
    Case("TC-LEN-EP-02", "EP", "V2 only min_val (docstring example)", "something", True, {"min_val": 2}),
    Case("TC-LEN-EP-03", "EP", "V3 only max_val", "abc", True, {"max_val": 5}),
    Case("TC-LEN-EP-04", "EP", "V4 empty string with min_val 0", "", True, {"min_val": 0}),
    Case("TC-LEN-EP-05", "EP", "I1 shorter than min_val", "ab", False, {"min_val": 5}),
    Case("TC-LEN-EP-06", "EP", "I2 longer than max_val (docstring example)", "something", False, {"max_val": 5}),
    Case("TC-LEN-EP-07", "EP", "I3 negative min_val", "abc", False, {"min_val": -1}),
    Case("TC-LEN-EP-08", "EP", "I4 negative max_val", "abc", False, {"max_val": -1}),
    Case("TC-LEN-EP-09", "EP", "I5 int has no len()", 5, False, {"min_val": 1}),
    Case("TC-LEN-EP-10", "EP", "I5 None has no len()", None, False, {"min_val": 1}),
]

R = {"min_val": 3, "max_val": 5}
BVA_CASES = [
    Case("TC-LEN-BVA-01", "BVA", "length 2 (min-1)", "ab", False, R),
    Case("TC-LEN-BVA-02", "BVA", "length 3 (min)", "abc", True, R),
    Case("TC-LEN-BVA-03", "BVA", "length 4 (inside)", "abcd", True, R),
    Case("TC-LEN-BVA-04", "BVA", "length 5 (max)", "abcde", True, R),
    Case("TC-LEN-BVA-05", "BVA", "length 6 (max+1)", "abcdef", False, R),
    Case("TC-LEN-BVA-06", "BVA", "min_val -1 (parameter min-1)", "", False, {"min_val": -1}),
    Case("TC-LEN-BVA-07", "BVA", "min_val 0 (parameter min)", "", True, {"min_val": 0}),
    Case("TC-LEN-BVA-08", "BVA", "max_val -1 (parameter min-1)", "", False, {"max_val": -1}),
    # Added after mutation analysis: `max_val < 0` -> `<= 0` / `< 1` survived (#9, #10).
    Case("TC-LEN-BVA-09", "MUT", "max_val 0 is legal: empty string passes", "", True, {"max_val": 0}),
]


@params(EP_CASES + BVA_CASES)
def test_length(case):
    check(length, case)


@pytest.mark.parametrize(
    "kwargs,reason",
    [
        ({"min_val": -1}, "Length cannot be negative. `min_val` is less than zero."),
        ({"max_val": -1}, "Length cannot be negative. `max_val` is less than zero."),
    ],
    ids=["TC-LEN-MUT-01", "TC-LEN-MUT-02"],
)
def test_length_error_reason(kwargs, reason):
    """Kills mutants #7 and #12, which change the error messages."""
    with pytest.raises(ValidationError) as exc:
        length("abc", r_ve=True, **kwargs)
    assert exc.value.reason == reason
