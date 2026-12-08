"""SEN4013 - Share A (extra module) - uuid()  (src/validators/uuid.py)

Specification used as test oracle
    * Library docstring: "Return whether or not given value is a valid UUID-v4 string."
      Args: "UUID string or object to validate."
    * RFC 9562: canonical text form 8-4-4-4-12 hex digits; the version is the first
      hex digit of the third group (4 for UUIDv4).

Equivalence classes
    Valid    V1 canonical lower-case v4 string   V2 upper-case v4 string
             V3 uuid.UUID object
    Invalid  I1 wrong separator   I2 too short   I3 non-hex character   I4 empty
             I5 not a string or UUID (None, int)

Structural note (see report, section 5.3)
    uuid.py:39  `return UUID(value) or re.match(...)`
    UUID(value) either raises ValueError or returns a UUID object, which is always truthy,
    so the `re.match(...)` operand can never be evaluated: an infeasible condition.
    Branch coverage cannot reveal this, because coverage.py measures lines and
    branches, not the operands of `or`.
"""

from uuid import UUID

from validators import uuid

from .helpers import Case, Incident, check, incident_params, params

V4 = "2bc1c94f-0deb-43e9-92a1-4775189ec9f8"  # example from the library documentation

EP_CASES = [
    Case("TC-UUID-EP-01", "EP", "V1 canonical lower-case v4", V4, True),
    Case("TC-UUID-EP-02", "EP", "V2 upper-case v4", V4.upper(), True),
    Case("TC-UUID-EP-03", "EP", "V3 uuid.UUID object", UUID(V4), True),
    Case("TC-UUID-EP-04", "EP", "I1 space instead of first hyphen", V4.replace("-", " ", 1), False),
    Case("TC-UUID-EP-05", "EP", "I2 last character missing", V4[:-1], False),
    Case("TC-UUID-EP-06", "EP", "I3 non-hex character 'g'", "g" + V4[1:], False),
    Case("TC-UUID-EP-07", "EP", "I4 empty string (hits uuid.py:35)", "", False),
    Case("TC-UUID-EP-08", "EP", "I5 None", None, False),
]

INCIDENTS = [
    Incident(
        "INC-05",
        Case("TC-UUID-INC-05", "ROB", "integer instead of string", 123, False),
        oracle="validator contract (utils.validator): return True or ValidationError, never raise",
        actual="raises AttributeError: 'int' object has no attribute 'replace'",
    ),
    Incident(
        "INC-06",
        Case("TC-UUID-INC-06", "EP", "version-1 UUID (time based)", "a8098c1a-f86e-11da-bd1a-00112444be1e", False),
        oracle="docstring promises a 'valid UUID-v4 string'; RFC 9562 version digit is 1 here",
        actual="returns True - any version (1-8, nil) is accepted",
    ),
]


@params(EP_CASES)
def test_uuid(case):
    check(uuid, case)


@incident_params(INCIDENTS)
def test_uuid_incidents(incident):
    check(uuid, incident.case)
