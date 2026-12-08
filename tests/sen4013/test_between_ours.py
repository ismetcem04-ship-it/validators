"""SEN4013 - Share B - between()  (src/validators/between.py)

Specification used as test oracle (library docstring)
    * True if min_val <= value <= max_val; a missing bound is not checked.
    * Works for any comparable type (int, float, str, datetime).
    * value None -> failure.  min_val > max_val -> ValueError (returned as
      ValidationError with reason "`min_val` cannot be greater than `max_val`").
      Incomparable bounds -> TypeError "Comparison type mismatch".

Equivalence classes
    Valid    V1 int inside [min,max]  V2 only min given  V3 only max given
             V4 no bounds  V5 float  V6 str  V7 datetime
    Invalid  I1 below min  I2 above max  I3 value None  I4 min > max
             I5 value type differs from bounds  I6 bounds of different types

Boundary values for [1, 10]: 0, 1, 2, 9, 10, 11 and the degenerate range [5, 5].
"""

from datetime import datetime

import pytest

from validators import ValidationError, between

from .helpers import Case, check, params

EP_CASES = [
    Case("TC-BETW-EP-01", "EP", "V1 int inside [1,10]", 5, True, {"min_val": 1, "max_val": 10}),
    Case("TC-BETW-EP-02", "EP", "V2 only min_val", 5, True, {"min_val": 2}),
    Case("TC-BETW-EP-03", "EP", "V3 only max_val", 5, True, {"max_val": 400}),
    Case("TC-BETW-EP-04", "EP", "V4 no bounds at all", 5, True),
    Case("TC-BETW-EP-05", "EP", "V5 float (docstring example)", 13.2, True, {"min_val": 13, "max_val": 14}),
    Case("TC-BETW-EP-06", "EP", "V6 string comparison", "b", True, {"min_val": "a", "max_val": "c"}),
    Case("TC-BETW-EP-07", "EP", "V7 datetime", datetime(2020, 1, 1), True,
         {"min_val": datetime(2019, 1, 1), "max_val": datetime(2021, 1, 1)}),
    Case("TC-BETW-EP-08", "EP", "I1 below min_val", -5, False, {"min_val": 1, "max_val": 10}),
    Case("TC-BETW-EP-09", "EP", "I2 above max_val (docstring example)", 500, False, {"max_val": 400}),
    Case("TC-BETW-EP-10", "EP", "I3 value is None", None, False, {"min_val": 1}),
    Case("TC-BETW-EP-11", "EP", "I4 min_val > max_val", 5, False, {"min_val": 10, "max_val": 1}),
    Case("TC-BETW-EP-12", "EP", "I5 str value, int bound", "a", False, {"min_val": 1}),
    Case("TC-BETW-EP-13", "EP", "I6 int min_val, str max_val", 5, False, {"min_val": 1, "max_val": "z"}),
]

R = {"min_val": 1, "max_val": 10}
BVA_CASES = [
    Case("TC-BETW-BVA-01", "BVA", "min-1", 0, False, R),
    Case("TC-BETW-BVA-02", "BVA", "min", 1, True, R),
    Case("TC-BETW-BVA-03", "BVA", "min+1", 2, True, R),
    Case("TC-BETW-BVA-04", "BVA", "max-1", 9, True, R),
    Case("TC-BETW-BVA-05", "BVA", "max", 10, True, R),
    Case("TC-BETW-BVA-06", "BVA", "max+1", 11, False, R),
    Case("TC-BETW-BVA-07", "BVA", "float just below min", 0.999, False, R),
    Case("TC-BETW-BVA-08", "BVA", "float just above max", 10.001, False, R),
    Case("TC-BETW-BVA-09", "BVA", "degenerate range min = max = value", 5, True, {"min_val": 5, "max_val": 5}),
]


@params(EP_CASES + BVA_CASES)
def test_between(case):
    check(between, case)


# Added after mutation analysis: the two error messages were never checked, so mutants that
# change them (#12, #13) survived. The reason text is what a caller sees, so it is asserted.
@pytest.mark.parametrize(
    "kwargs,reason",
    [
        ({"min_val": 10, "max_val": 1}, "`min_val` cannot be greater than `max_val`"),
        ({"min_val": 1, "max_val": "z"}, "Comparison type mismatch"),
    ],
    ids=["TC-BETW-MUT-01", "TC-BETW-MUT-02"],
)
def test_between_error_reason(kwargs, reason):
    with pytest.raises(ValidationError) as exc:
        between(5, r_ve=True, **kwargs)
    assert exc.value.reason == reason
