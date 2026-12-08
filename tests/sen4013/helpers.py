"""Shared helpers for the SEN4013 V&V test suite (tests/sen4013).

Every test case of the suite is a `Case` record. The same records drive pytest
(parametrisation) and the tables in the project report, so the report always shows
exactly the cases that were executed.

Test-case ID scheme:  TC-<MODULE>-<TECHNIQUE>-<nn>
    EP     equivalence partitioning (black box)
    BVA    boundary value analysis (black box)
    CEG    cause-effect graphing (black box)
    COMB   pairwise combinatorial testing (black box)
    BR     branch-targeted case (white box, chosen from the coverage report)
    MUT    mutation-driven case (added to kill a surviving mutant)
    ROB    robustness case (input outside the documented type)
Incidents (defects found) are numbered INC-nn and kept as strict xfail tests, so the
suite stays green while every open defect is still executed and documented.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict

import pytest

from validators import ValidationError


@dataclass(frozen=True)
class Case:
    id: str
    technique: str
    description: str
    value: Any
    expected: bool  # True -> validator must return True; False -> must return ValidationError
    kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Incident:
    id: str
    case: Case
    oracle: str  # where the expected result comes from (spec, RFC, ISO standard ...)
    actual: str  # observed behaviour of validators 0.36.0 (commit 22786cc)


def check(func: Callable[..., Any], case: Case) -> None:
    """Run one case. A validator must never raise: it returns True or ValidationError."""
    result = func(case.value, **case.kwargs)
    if case.expected:
        assert result is True, f"{case.id}: expected True, got {result!r}"
    else:
        assert isinstance(result, ValidationError), f"{case.id}: expected ValidationError, got {result!r}"


def params(cases):
    """pytest.mark.parametrize arguments with readable test IDs."""
    return pytest.mark.parametrize("case", cases, ids=[c.id for c in cases])


def incident_params(incidents):
    return pytest.mark.parametrize(
        "incident",
        [
            pytest.param(i, id=i.id, marks=pytest.mark.xfail(strict=True, reason=f"{i.id}: {i.actual}"))
            for i in incidents
        ],
    )


# --------------------------------------------------------------------------- data generators
def luhn_complete(prefix: str, length: int) -> str:
    """Return a Luhn-valid digit string of `length` that starts with `prefix`."""
    body = prefix + "0" * (length - len(prefix) - 1)
    for check_digit in "0123456789":
        candidate = body + check_digit
        digits = list(map(int, candidate))
        odd_sum = sum(digits[-1::-2])
        even_sum = sum(sum(divmod(2 * d, 10)) for d in digits[-2::-2])
        if (odd_sum + even_sum) % 10 == 0:
            return candidate
    raise AssertionError("unreachable: one check digit always satisfies Luhn")


def luhn_break(number: str) -> str:
    """Same number with a wrong check digit (last digit + 1)."""
    return number[:-1] + str((int(number[-1]) + 1) % 10)


def iban_with_checksum(country: str, bban: str) -> str:
    """Build an IBAN whose ISO 13616 mod-97 check digits are correct."""
    rearranged = bban + country + "00"
    numeric = "".join(c if c.isdigit() else str(ord(c.upper()) - 55) for c in rearranged)
    return f"{country}{98 - int(numeric) % 97:02d}{bban}"
