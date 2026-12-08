"""SEN4013 - Share A - card_number() and brand validators  (src/validators/card.py)

Specification used as test oracle
    * Library docstrings: card_number() = Luhn check; each brand = Luhn check AND
      brand prefix AND brand length (visa: '4' + 16 digits, mastercard: 51-55 or
      2221-2720 + 16 digits, amex: 34/37 + 15, diners: 30/36/38/39 + 14 or 16,
      discover: 60/64/65 + 16, jcb: 35 + 16, unionpay: 62 + 16, mir: 2200-2204 + 16).
    * ISO/IEC 7812-1: a PAN is 8..19 decimal digits (used for INC-03 / INC-04).

Black-box techniques
    EP   for card_number(): valid Luhn number / wrong check digit / empty / letters /
         separators / not a string.
    CEG  cause-effect graph for every brand validator:
             C1 = Luhn checksum correct, C2 = prefix belongs to brand,
             C3 = length belongs to brand;     effect E = valid  <=>  C1 AND C2 AND C3.
         Decision table rows used: (T,T,T)->T, (F,T,T)->F, (T,F,T)->F, (T,T,F)->F.
    BVA  on the numeric prefix ranges (e.g. Mastercard 2220|2221 ... 2720|2721) and on
         the allowed lengths. Every number is generated with a correct Luhn digit, so
         only the boundary under test decides the result.
"""

import pytest

from validators import amex, card_number, diners, discover, jcb, mastercard, mir, unionpay, visa

from .helpers import Case, Incident, check, incident_params, luhn_break, luhn_complete, params

VISA = "4242424242424242"

EP_CASES = [
    Case("TC-CARD-EP-01", "EP", "valid Luhn number (Visa test card)", VISA, True),
    Case("TC-CARD-EP-02", "EP", "wrong check digit", luhn_break(VISA), False),
    Case("TC-CARD-EP-03", "EP", "empty string", "", False),
    Case("TC-CARD-EP-04", "EP", "contains a letter", "42424242424242a2", False),
    Case("TC-CARD-EP-05", "EP", "printed form with spaces", "4242 4242 4242 4242", False),
    Case("TC-CARD-EP-06", "EP", "printed form with hyphens", "4242-4242-4242-4242", False),
    Case("TC-CARD-EP-07", "EP", "leading space", " " + VISA, False),
    Case("TC-CARD-EP-08", "EP", "19-digit Luhn-valid PAN (ISO max length)", luhn_complete("6", 19), True),
]

ROBUSTNESS_CASES = [
    Case("TC-CARD-ROB-01", "ROB", "None", None, False),
    Case("TC-CARD-ROB-02", "ROB", "integer instead of string", 4242424242424242, False),
]

# Added after mutation analysis: `if not value: return False` -> `return True` survived,
# and coverage showed the same line (card.py:33) was never executed.
MUTATION_CASES = [
    Case("TC-CARD-MUT-01", "MUT", "empty value hits card.py:33 (kills mutant #4)", "", False),
]


@params(EP_CASES + ROBUSTNESS_CASES + MUTATION_CASES)
def test_card_number(case):
    check(card_number, case)


# ----------------------------------------------------------------- brand validators: CEG + BVA
BRANDS = {
    #             func       valid prefix  length  foreign prefix  wrong length
    "visa": (visa, "4", 16, "5", 15),
    "mastercard": (mastercard, "51", 16, "4", 15),
    "amex": (amex, "34", 15, "35", 16),
    "diners": (diners, "30", 14, "31", 15),
    "discover": (discover, "6011", 16, "61", 15),
    "jcb": (jcb, "35", 16, "34", 15),
    "unionpay": (unionpay, "62", 16, "61", 15),
    "mir": (mir, "2200", 16, "2205", 15),
}


def _ceg_cases():
    cases = []
    for n, (brand, (func, prefix, length, foreign, bad_len)) in enumerate(BRANDS.items(), start=1):
        good = luhn_complete(prefix, length)
        rows = [
            ("TTT", "C1 Luhn ok, C2 prefix ok, C3 length ok", good, True),
            ("FTT", "C1 wrong check digit", luhn_break(good), False),
            ("TFT", f"C2 foreign prefix {foreign}", luhn_complete(foreign, length), False),
            ("TTF", f"C3 wrong length {bad_len}", luhn_complete(prefix, bad_len), False),
        ]
        for row, desc, number, expected in rows:
            cases.append((func, Case(f"TC-CARD-CEG-{n:02d}{row}", "CEG", f"{brand}: {desc}", number, expected)))
    return cases


BVA_CASES = [
    (mastercard, Case("TC-CARD-BVA-01", "BVA", "mastercard prefix 50 (below 51-55)", luhn_complete("50", 16), False)),
    (mastercard, Case("TC-CARD-BVA-02", "BVA", "mastercard prefix 51 (lower bound)", luhn_complete("51", 16), True)),
    (mastercard, Case("TC-CARD-BVA-03", "BVA", "mastercard prefix 55 (upper bound)", luhn_complete("55", 16), True)),
    (mastercard, Case("TC-CARD-BVA-04", "BVA", "mastercard prefix 56 (above 51-55)", luhn_complete("56", 16), False)),
    (mastercard, Case("TC-CARD-BVA-05", "BVA", "mastercard prefix 2220 (below 2221-2720)", luhn_complete("2220", 16), False)),
    (mastercard, Case("TC-CARD-BVA-06", "BVA", "mastercard prefix 2221 (lower bound)", luhn_complete("2221", 16), True)),
    (mastercard, Case("TC-CARD-BVA-07", "BVA", "mastercard prefix 2719 (upper bound-1)", luhn_complete("2719", 16), True)),
    (mastercard, Case("TC-CARD-BVA-08", "BVA", "mastercard prefix 2720 (upper bound)", luhn_complete("2720", 16), True)),
    (mastercard, Case("TC-CARD-BVA-09", "BVA", "mastercard prefix 2721 (above 2221-2720)", luhn_complete("2721", 16), False)),
    (mir, Case("TC-CARD-BVA-10", "BVA", "mir prefix 2199 (below 2200-2204)", luhn_complete("2199", 16), False)),
    (mir, Case("TC-CARD-BVA-11", "BVA", "mir prefix 2204 (upper bound)", luhn_complete("2204", 16), True)),
    (mir, Case("TC-CARD-BVA-12", "BVA", "mir prefix 2205 (above 2200-2204)", luhn_complete("2205", 16), False)),
    (visa, Case("TC-CARD-BVA-13", "BVA", "visa length 15 (16-1)", luhn_complete("4", 15), False)),
    (visa, Case("TC-CARD-BVA-14", "BVA", "visa length 17 (16+1)", luhn_complete("4", 17), False)),
    (amex, Case("TC-CARD-BVA-15", "BVA", "amex length 14 (15-1)", luhn_complete("37", 14), False)),
    (amex, Case("TC-CARD-BVA-16", "BVA", "amex prefix 37, length 15", luhn_complete("37", 15), True)),
    (amex, Case("TC-CARD-BVA-17", "BVA", "amex length 16 (15+1)", luhn_complete("37", 16), False)),
    (diners, Case("TC-CARD-BVA-18", "BVA", "diners length 13 (14-1)", luhn_complete("36", 13), False)),
    (diners, Case("TC-CARD-BVA-19", "BVA", "diners length 15 (between 14 and 16)", luhn_complete("36", 15), False)),
    (diners, Case("TC-CARD-BVA-20", "BVA", "diners length 16", luhn_complete("36", 16), True)),
    (diners, Case("TC-CARD-BVA-21", "BVA", "diners length 17 (16+1)", luhn_complete("36", 17), False)),
    (discover, Case("TC-CARD-BVA-22", "BVA", "discover prefix 64", luhn_complete("64", 16), True)),
    (discover, Case("TC-CARD-BVA-23", "BVA", "discover prefix 65", luhn_complete("65", 16), True)),
    (discover, Case("TC-CARD-BVA-24", "BVA", "discover prefix 66 (outside list)", luhn_complete("66", 16), False)),
]

BRAND_CASES = _ceg_cases() + BVA_CASES


@pytest.mark.parametrize("func,case", BRAND_CASES, ids=[c.id for _, c in BRAND_CASES])
def test_card_brands(func, case):
    check(func, case)


INCIDENTS = [
    Incident(
        "INC-03",
        Case("TC-CARD-INC-03", "EP", "full-width (non-ASCII) digits", "４２４２４２４２４２４２４２４２", False),
        oracle="ISO/IEC 7812-1: a PAN consists of decimal digits 0-9; docstring: 'card number string'",
        actual="returns True - int() also converts Unicode digits (full-width, Arabic-Indic ...)",
    ),
    Incident(
        "INC-04",
        Case("TC-CARD-INC-04", "BVA", "one-digit number '0'", "0", False),
        oracle="ISO/IEC 7812-1: a PAN has 8..19 digits",
        actual="returns True - card_number() has no length check, '0' passes Luhn",
    ),
]


@incident_params(INCIDENTS)
def test_card_incidents(incident):
    check(card_number, incident.case)
