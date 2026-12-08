"""SEN4013 - Share A - iban()  (src/validators/iban.py)

Specification used as test oracle
    * Library docstring: "Return whether or not given value is a valid IBAN code."
    * ISO 13616-1 generic IBAN structure: 2-letter country code, 2 check digits,
      BBAN of up to 30 alphanumerics (15..34 characters in total), mod-97 == 1.
    * ISO 13616 IBAN registry: every country code has ONE fixed length (DE = 22,
      NO = 15, GB = 22 ...). This rule is examined separately (INC-01, INC-02).

Equivalence classes
    Valid    V1 upper-case IBAN, digits-only BBAN      V2 lower-case IBAN
             V3 BBAN containing letters (GB)
    Invalid  I1 wrong check digits (mod-97 fails)      I2 empty string
             I3 country code is not letters            I4 check digits are not digits
             I5 separators inside (printed form)       I6 non-ASCII characters
             I7 not a string (None, int)               I8 trailing newline

Boundary values (implementation rule: total length 15..34)
    14 / 15 and 34 / 35 characters, all with CORRECT check digits so that only the
    length decides the outcome.
"""

from validators import iban

from .helpers import Case, Incident, check, iban_with_checksum, incident_params, params

VALID_DE = "DE29100500001061045672"  # example from the library documentation

EP_CASES = [
    Case("TC-IBAN-EP-01", "EP", "V1 valid German IBAN, upper case", VALID_DE, True),
    Case("TC-IBAN-EP-02", "EP", "V2 same IBAN in lower case", VALID_DE.lower(), True),
    Case("TC-IBAN-EP-03", "EP", "V3 valid UK IBAN, BBAN contains letters", "GB82WEST12345698765432", True),
    Case("TC-IBAN-EP-04", "EP", "I1 wrong check digits (29 -> 28)", "DE28100500001061045672", False),
    Case("TC-IBAN-EP-05", "EP", "I1 one BBAN digit changed (typo)", "DE29100500001061045673", False),
    Case("TC-IBAN-EP-06", "EP", "I2 empty string", "", False),
    Case("TC-IBAN-EP-07", "EP", "I3 country code made of digits", "1229100500001061045672", False),
    Case("TC-IBAN-EP-08", "EP", "I4 check digits are letters", "DEAB100500001061045672", False),
    Case("TC-IBAN-EP-09", "EP", "I5 printed form with spaces", "DE29 1005 0000 1061 0456 72", False),
    Case("TC-IBAN-EP-10", "EP", "I5 hyphen separators", "DE29-1005-0000-1061-0456-72", False),
    Case("TC-IBAN-EP-11", "EP", "I6 full-width digit inside BBAN", "DE29100500001061045６72", False),
]

BVA_CASES = [
    Case("TC-IBAN-BVA-01", "BVA", "14 chars (min-1), correct check digits", iban_with_checksum("NO", "1234567890"), False),
    Case("TC-IBAN-BVA-02", "BVA", "15 chars (min), real Norwegian IBAN", "NO9386011117947", True),
    Case("TC-IBAN-BVA-03", "BVA", "34 chars (max), correct check digits", iban_with_checksum("NO", "1" * 30), True),
    Case("TC-IBAN-BVA-04", "BVA", "35 chars (max+1), correct check digits", iban_with_checksum("NO", "1" * 31), False),
]

ROBUSTNESS_CASES = [
    Case("TC-IBAN-ROB-01", "ROB", "None instead of a string", None, False),
    Case("TC-IBAN-ROB-02", "ROB", "integer instead of a string", 12345678901234567, False),
    Case("TC-IBAN-ROB-03", "ROB", "I8 valid IBAN + trailing newline", VALID_DE + "\n", False),
]

# Added after mutation analysis: mutant `if value else False` -> `else True` survived
# the project's own tests, because no test passed an empty value.
MUTATION_CASES = [
    Case("TC-IBAN-MUT-01", "MUT", "empty value must be rejected (kills mutant #19)", "", False),
]

INCIDENTS = [
    Incident(
        "INC-01",
        Case("TC-IBAN-INC-01", "EP", "non-existent country code ZZ", "ZZ8112345678901", False),
        oracle="ISO 13616 registry: ZZ is not an assigned country code",
        actual="returns True - only the mod-97 checksum is verified",
    ),
    Incident(
        "INC-02",
        Case("TC-IBAN-INC-02", "BVA", "German IBAN with 19 instead of 22 chars", "DE03123456789012345", False),
        oracle="ISO 13616 registry: a German IBAN is exactly 22 characters",
        actual="returns True - any length 15..34 is accepted for every country",
    ),
]


@params(EP_CASES + BVA_CASES + ROBUSTNESS_CASES + MUTATION_CASES)
def test_iban(case):
    check(iban, case)


@incident_params(INCIDENTS)
def test_iban_incidents(incident):
    check(iban, incident.case)
