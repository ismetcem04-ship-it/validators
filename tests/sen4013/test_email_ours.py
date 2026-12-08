"""SEN4013 - Share C - email()  (src/validators/email.py)

Specification used as test oracle
    * Library docstring (exactly one '@'; local part <= 64, domain <= 253 characters;
      options ipv6_address / ipv4_address = domain is a bracketed IP literal,
      simple_host = domain may be a single label, rfc_1034 = trailing dot allowed,
      rfc_2782 = service-record labels with '_' allowed).
    * RFC 5321 (SMTP): local part <= 64 octets, domain <= 255, whole address used
      in a path <= 254 characters; quoted local parts may contain spaces
      (qtextSMTP = %d32-33 / %d35-91 / %d93-126).

Equivalence classes (default options)
    Valid    V1 simple address  V2 dots in local part  V3 '+' tag  V4 quoted local part
             V5 extended-Latin local part  V6 sub-domain
    Invalid  I1 no '@'  I2 two '@'  I3 empty  I4 leading dot  I5 trailing dot
             I6 double dot  I7 domain without TLD  I8 domain label starts with '-'
             I9 space in local part  I10 port in domain

Boundary values: local part 64 | 65, domain 253 | 254 characters.
Combinatorial: pairwise (all-pairs) design over the 5 boolean options (6 rows instead
of 2^5 = 32), each row executed against 6 probe addresses (see COMB cases).
"""

import itertools

import pytest

from validators import email

from .helpers import Case, Incident, check, incident_params, params

DOMAIN_253 = ("b" * 63 + ".") * 3 + "c" * 61
DOMAIN_254 = ("b" * 63 + ".") * 3 + "c" * 62

EP_CASES = [
    Case("TC-MAIL-EP-01", "EP", "V1 simple address", "someone@example.com", True),
    Case("TC-MAIL-EP-02", "EP", "V2 dots in local part", "first.last@example.com", True),
    Case("TC-MAIL-EP-03", "EP", "V3 plus tag", "user+tag@example.com", True),
    Case("TC-MAIL-EP-04", "EP", "V4 quoted local part", '"john"@example.com', True),
    Case("TC-MAIL-EP-05", "EP", "V5 extended-Latin local part", "üser@example.com", True),
    Case("TC-MAIL-EP-06", "EP", "V6 sub-domain", "user@mail.example.co.uk", True),
    Case("TC-MAIL-EP-07", "EP", "I1 no @", "someone.example.com", False),
    Case("TC-MAIL-EP-08", "EP", "I2 two @", "a@b@example.com", False),
    Case("TC-MAIL-EP-09", "EP", "I3 empty", "", False),
    Case("TC-MAIL-EP-10", "EP", "I4 leading dot in local part", ".user@example.com", False),
    Case("TC-MAIL-EP-11", "EP", "I5 trailing dot in local part", "user.@example.com", False),
    Case("TC-MAIL-EP-12", "EP", "I6 double dot in local part", "us..er@example.com", False),
    Case("TC-MAIL-EP-13", "EP", "I7 domain without TLD", "user@example", False),
    Case("TC-MAIL-EP-14", "EP", "I8 domain label starts with hyphen", "user@-example.com", False),
    Case("TC-MAIL-EP-15", "EP", "I9 unquoted space in local part", "us er@example.com", False),
    Case("TC-MAIL-EP-16", "EP", "I10 port after domain (kills may_have_port mutant #33)", "user@example.com:25", False),
]

BVA_CASES = [
    Case("TC-MAIL-BVA-01", "BVA", "local part 64 chars (max)", "a" * 64 + "@example.com", True),
    Case("TC-MAIL-BVA-02", "BVA", "local part 65 chars (max+1)", "a" * 65 + "@example.com", False),
    Case("TC-MAIL-BVA-03", "BVA", "domain 253 chars (max)", "a@" + DOMAIN_253, True),
    Case("TC-MAIL-BVA-04", "BVA", "domain 254 chars (max+1)", "a@" + DOMAIN_254, False),
]

# Branch-targeted cases: email.py lines 68, 70 and 72 (IP-literal handling) were never
# executed by the project's own tests (coverage 73.9 %).
BRANCH_CASES = [
    Case("TC-MAIL-BR-01", "BR", "IPv4 literal, ipv4_address=True (email.py:70)", "user@[192.168.0.1]", True, {"ipv4_address": True}),
    Case("TC-MAIL-BR-02", "BR", "IPv6 literal, ipv6_address=True (email.py:70)", "user@[2001:db8::1]", True, {"ipv6_address": True}),
    Case("TC-MAIL-BR-03", "BR", "IP without brackets, ipv4_address=True (email.py:72)", "user@192.168.0.1", False, {"ipv4_address": True}),
    Case("TC-MAIL-BR-04", "BR", "missing closing bracket (kills `and`->`or` #26)", "user@[192.168.0.1", False, {"ipv4_address": True}),
    Case("TC-MAIL-BR-05", "BR", "IPv4 literal without the option", "user@[192.168.0.1]", False),
]

ROBUSTNESS_CASES = [
    Case("TC-MAIL-ROB-01", "ROB", "None", None, False),
]

# Second mutation iteration: the pairwise cases always pass every option explicitly, so
# mutants that change the DEFAULT of rfc_1034 / rfc_2782 (#6, #7) survived. These two cases
# call email() without options.
MUTATION_CASES = [
    Case("TC-MAIL-MUT-01", "MUT", "trailing dot rejected by default (kills #6)", "user@example.com.", False),
    Case("TC-MAIL-MUT-02", "MUT", "SRV labels rejected by default (kills #7)", "user@_sip._tcp.example.com", False),
]


@params(EP_CASES + BVA_CASES + BRANCH_CASES + ROBUSTNESS_CASES + MUTATION_CASES)
def test_email(case):
    check(email, case)


# ------------------------------------------------------------- pairwise combinatorial testing
OPTIONS = ["ipv6_address", "ipv4_address", "simple_host", "rfc_1034", "rfc_2782"]
# All-pairs covering array for 5 boolean factors: every pair of options takes every
# combination (FF, FT, TF, TT) in at least one row. Verified by test_pairwise_coverage.
PAIRWISE_ROWS = [
    (0, 0, 0, 0, 0),
    (0, 1, 1, 1, 1),
    (1, 0, 0, 1, 1),
    (1, 1, 1, 0, 0),
    (0, 0, 1, 0, 1),
    (0, 1, 0, 1, 0),
]
PROBES = {
    "P1": "user@example.com",  # ordinary domain
    "P2": "user@localhost",  # single label
    "P3": "user@example.com.",  # trailing dot
    "P4": "user@_sip._tcp.example.com",  # service-record labels
    "P5": "user@[192.168.0.1]",  # IPv4 literal
    "P6": "user@[2001:db8::1]",  # IPv6 literal
}


def oracle(probe, o):
    """Expected result derived from the docstring of each option."""
    ip_literal_expected = o["ipv4_address"] or o["ipv6_address"]  # then the domain must be [..]
    return {
        "P1": not ip_literal_expected,
        "P2": o["simple_host"] and not ip_literal_expected,
        "P3": o["rfc_1034"] and not ip_literal_expected,
        "P4": o["rfc_2782"] and not ip_literal_expected,
        "P5": o["ipv4_address"],
        "P6": o["ipv6_address"],
    }[probe]


def _comb_cases():
    cases = []
    for r, row in enumerate(PAIRWISE_ROWS, start=1):
        opts = dict(zip(OPTIONS, map(bool, row)))
        flags = "".join("T" if x else "F" for x in row)
        for probe, value in PROBES.items():
            cases.append(Case(f"TC-MAIL-COMB-R{r}{probe}", "COMB", f"options {flags} / {probe}", value, oracle(probe, opts), opts))
    return cases


COMB_CASES = _comb_cases()


@params(COMB_CASES)
def test_email_pairwise(case):
    check(email, case)


def test_pairwise_coverage():
    """The 6 rows really are an all-pairs design for the 5 options."""
    needed = {(i, j, a, b) for i, j in itertools.combinations(range(5), 2) for a in (0, 1) for b in (0, 1)}
    covered = {(i, j, r[i], r[j]) for r in PAIRWISE_ROWS for i, j in itertools.combinations(range(5), 2)}
    assert needed <= covered


INCIDENTS = [
    Incident(
        "INC-09",
        Case("TC-MAIL-INC-09", "ROB", "integer instead of string", 123, False),
        oracle="validator contract (utils.validator): return True or ValidationError, never raise",
        actual="raises AttributeError: 'int' object has no attribute 'count'",
    ),
    Incident(
        "INC-10",
        Case("TC-MAIL-INC-10", "BVA", "64-char local + 253-char domain = 318 chars", "a" * 64 + "@" + DOMAIN_253, False),
        oracle="RFC 5321 4.5.3.1.3: a path is at most 256 octets incl. '<' '>', i.e. 254 characters",
        actual="returns True - only the two parts are limited, not the whole address",
    ),
    Incident(
        "INC-11",
        # expected True: this address is VALID, the validator wrongly rejects it
        Case("TC-MAIL-INC-11", "EP", "quoted local part containing a space", '"john doe"@example.com', True),
        oracle="RFC 5321 4.1.2: qtextSMTP includes %d32 (space), so the address is valid",
        actual="returns ValidationError - the quoted-string regex omits the space character",
    ),
]


@incident_params(INCIDENTS)
def test_email_incidents(incident):
    check(email, incident.case)
