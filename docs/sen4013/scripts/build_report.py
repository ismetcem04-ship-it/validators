"""Build the SEN4013 Part 3 project report (PDF) from the test catalogue and measured results.

    ../.venv/bin/python scripts/build_report.py      (from the project root)
"""

import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from reportlab.platypus import CondPageBreak, NextPageTemplate, PageBreak  # noqa: E402

from collect import MODULES, RES, ROOT, junit_results, junit_totals, load_cases, summaries  # noqa: E402
from pdfstyle import (  # noqa: E402
    ACCENT, FAIL, MUTED, PASS, Doc, KeepTogether, P, S, Spacer, bullets, cm, code, colors, esc, table, toc,
)

OUT = ROOT / "deliverables" / "SEN4013_Project_Report_validators.pdf"
COMMIT = "22786cc6e7283a0fa452c179797e447f798db9f0"
MEMBERS = [("", "Abdulaziz Abdukhamidov"), ("", "İsmet Cem Gökçe"), ("", "Koray Karadağ")]
# Work shares as proposed in the group briefing of 7 Dec 2026. Update the names once the
# group has confirmed who took which share; the rest of the report does not depend on it.
SHARES = {
    "A": ("iban, card, uuid", "Abdulaziz Abdukhamidov"),
    "B": ("cron, between, length", "İsmet Cem Gökçe"),
    "C": ("email, ip_address, url", "Koray Karadağ"),
}

CASES = load_cases()
RESULTS = junit_results(RES / "after" / "junit_ours.xml")
OURS = junit_totals(RES / "after" / "junit_ours.xml")
PROJECT = junit_totals(RES / "before" / "junit_project.xml")
COV, MUT_BEFORE, MUT_AFTER, MM3 = summaries()
MB = {r["module"]: r for r in MUT_BEFORE}
MA = {r["module"]: r for r in MUT_AFTER}
TECH_NAMES = {"EP": "Equivalence partitioning", "BVA": "Boundary value analysis", "CEG": "Cause-effect graphing",
              "COMB": "Pairwise combinatorial", "BR": "Branch-targeted (white box)", "MUT": "Mutation-driven",
              "ROB": "Robustness", "VAL": "Validation scenario"}
ALL_CASES = [c for m in CASES.values() for c in m["cases"]]
ALL_INCIDENTS = sorted([i for m in CASES.values() for i in m["incidents"]], key=lambda i: int(i.id[4:]))
N_CASES = len(ALL_CASES)
N_EXTRA = OURS["tests"] - N_CASES - len(ALL_INCIDENTS)  # reason checks + pairwise self-check

EQUIVALENT = [
    ("between", "#1, #2", "TypeVar name / TypeVar replaced by None", "Only used in type annotations; no run-time effect."),
    ("email", "#15", "rsplit('@', 1) -> rsplit('@', 2)", "Reached only when the value contains exactly one '@'."),
    ("email", "#20", "domain limit 253 -> 254", "Redundant check: hostname()/domain() rejects domains > 253 characters anyway."),
    ("email", "#27, #28", "lstrip('[') -> lstrip('XX[XX'), rstrip likewise", "str.lstrip/rstrip take a set of characters; the set still contains the bracket."),
    ("ip_address", "#23, #39", "text of the strict-mode ValueError", "The ValueError is caught by the function's own except clause; the message never reaches the caller."),
    ("uuid", "#6", "regex in `UUID(value) or re.match(...)`", "Infeasible operand: UUID(value) is always truthy or raises."),
    ("url", "#1, #7", "@lru_cache removed", "Caching only; results are identical."),
    ("url", "#4, #10, #12", "'XX' inserted into regular expressions", "The changed alternative is subsumed by another one / 'X' is merely added to a character class."),
    ("url", "#44, #69", "rsplit(..., 1) -> rsplit(..., 2)", "Reached only with exactly one ':' or '@'."),
    ("url", "#47 - #50", "characters in the password blacklist", "Infeasible: urlsplit() already cut the netloc at '/', '?', '#'; a 2nd '@' is rejected at url.py:102."),
    ("url", "#64, #74", "lstrip('[') -> lstrip('XX[XX')", "Same character-set argument as email #27."),
    ("url", "#67, #77", "replace(']', '', 1) -> replace(..., 2)", "A second ']' is rejected by urlsplit() (Python >= 3.11.4) before this line runs."),
    ("url", "#81", "`&=` -> `=` on the first assignment", "optional_segments is still True at that point."),
    ("url", "#89 - #92", "fallback for Python < 3.9.2", "except TypeError branch (url.py:151-154) cannot run on Python 3.12."),
]
N_EQUIV = 29


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "n/a"


def show(value):
    """Readable, ASCII-safe rendering of a test input for the tables."""
    if isinstance(value, str):
        r = ascii(value)
        if len(r) > 46:
            r = r[:30] + "..." + r[-12:] + f" ({len(value)} chars)"
        return r
    return ascii(value)


def show_kwargs(kw):
    if not kw:
        return ""
    return ", ".join(f"{k}={v}" for k, v in kw.items())


def status_cell(cid):
    st = RESULTS.get(cid, "?")
    color = {"passed": PASS, "xfailed": colors.HexColor("#b54708"), "failed": FAIL}.get(st, MUTED)
    label = {"passed": "pass", "xfailed": "defect", "failed": "FAIL"}.get(st, st)
    return P(f'<font color="{color.hexval().replace("0x", "#")}"><b>{label}</b></font>', "cell")


# --------------------------------------------------------------------------------- content
story = []
A = story.append

# Title page -----------------------------------------------------------------------
A(Spacer(1, 2.2 * cm))
A(P("SEN4013 Software Verification and Validation", "subtitle"))
A(P("Verification and Validation of <i>validators</i>, an Open-Source Python Data Validation Library", "title"))
A(P("Project Report (Part 2 and Part 3)", "subtitle"))
A(Spacer(1, 0.6 * cm))
A(table([["Student ID", "Name"]] + [[i, n] for i, n in MEMBERS], [4 * cm, 9 * cm]))
A(Spacer(1, 0.8 * cm))
meta = [
    ["Course", "SEN4013 Software Verification and Validation, Fall 2026-2027"],
    ["Instructor", "Derya Bodur"],
    ["Software under test", "validators 0.36.0 - https://github.com/python-validators/validators"],
    ["Version tested", f"commit {COMMIT[:12]} (22 October 2026), branch master"],
    ["Our test suite", f"tests/sen4013/ ({N_CASES} test cases, {len(ALL_INCIDENTS)} incident tests)"],
    ["Date", "December 2026"],
]
A(table(meta, [4 * cm, 12.6 * cm], header=False))
A(Spacer(1, 1.2 * cm))
A(P("The Part 1 tools review is submitted as a separate document. The Student AI Declaration is "
    "submitted together with this report.", "caption"))
A(NextPageTemplate("rest"))
A(PageBreak())

A(P("Contents", "h1nt"))
A(toc())
A(PageBreak())

# 1 Introduction -------------------------------------------------------------------
A(P("1. Introduction", "h1"))
A(P("1.1 Purpose", "h2"))
A(P("This report documents the verification and validation (V&amp;V) work our group carried out on "
    "<i>validators</i>, a widely used open-source Python library that checks whether a value is a well-formed "
    "e-mail address, URL, IP address, IBAN, payment-card number, cron expression and so on. Such a library sits "
    "at the edge of many systems: a web form or an API trusts its answer before it stores or forwards the data. "
    "A validator that wrongly accepts input lets bad data in; one that wrongly rejects input blocks legitimate "
    "users; one that crashes turns a harmless input into a server error."))
A(P("The purpose of the project is therefore twofold. <b>Verification</b> - <i>did they build the system right?</i> - "
    "asks whether each validator behaves as its documentation and the standards it implements (ISO 13616 for "
    "IBAN, ISO/IEC 7812 for card numbers, RFC 5321 for e-mail, RFC 3986 for URLs, crontab(5) for cron) say it "
    "should. <b>Validation</b> - <i>did they build the right system?</i> - asks whether those answers are actually "
    "useful for the job a developer gives the library, for example protecting a payment form."))
A(P("1.2 What we did, in one paragraph", "h2"))
A(P(f"We selected nine modules with non-trivial branching, designed {N_CASES} test cases with four black-box "
    "techniques (equivalence partitioning, boundary value analysis, cause-effect graphing and pairwise "
    "combinatorial testing), measured branch coverage before and after our tests, and used mutation testing to "
    "judge - and then improve - the fault-detection power of both the project's own test suite and ours. "
    f"The work raised the mutation score of the nine modules from {MB['TOTAL']['score']}% to {MA['TOTAL']['score']}% "
    f"(100% of the non-equivalent mutants), raised branch coverage of the modules to 100% wherever it is reachable, "
    f"and revealed <b>{len(ALL_INCIDENTS)} defects</b> that the project's 1,516 existing tests do not detect."))
A(P("1.3 Structure of the report", "h2"))
A(P("Section 2 covers validation: the software, its objectives, our scope and test oracles. Section 3 explains "
    "and justifies the verification strategy. Sections 4-6 present functional, structural and mutation testing "
    "with their results; Section 7 summarises all results; Section 8 lists resolved and unresolved test incidents; "
    "Section 9 gives recommendations. Appendix A lists every test case with its result and Appendix B shows how "
    "to reproduce all numbers."))

# 2 Validation ----------------------------------------------------------------------
A(P("2. Validation: Objectives and Scope of the Software", "h1"))
A(P("2.1 The software under test", "h2"))
A(P("<i>validators</i> (MIT licence, published on PyPI) describes itself as \"Python Data Validation for Humans\". "
    "Version 0.36.0 consists of about 2,500 lines of Python in <font face='Mono'>src/validators/</font>, one small "
    "module per data type, and ships with 1,516 pytest tests. It has no mandatory run-time dependencies."))
A(P("All public functions share one contract, implemented by the decorator <font face='Mono'>@validator</font> in "
    "<font face='Mono'>utils.py</font>: a validator <b>returns <font face='Mono'>True</font></b> for a valid value and "
    "<b>returns a <font face='Mono'>ValidationError</font></b> object (which is falsy) for an invalid one. Exceptions "
    "of type ValueError, TypeError and UnicodeError raised inside a validator are caught and converted into a "
    "ValidationError; only with <font face='Mono'>r_ve=True</font> (or the environment variable "
    "RAISE_VALIDATION_ERROR) is the error raised instead. This contract is central to our robustness tests: "
    "<b>a validator must never crash</b>, whatever it is given."))
A(code(">>> import validators\n>>> validators.iban('DE29100500001061045672')\nTrue\n"
       ">>> validators.iban('123456')\nValidationError(func=iban, args={'value': '123456'})"))
A(P("2.2 Software life cycle and existing quality assurance", "h2"))
A(P("The library is developed on GitHub. Its continuous-integration workflows run the pytest suite on several "
    "Python versions, the Bandit security linter (SAST) and code-quality tooling, and publish releases to PyPI. "
    "There is <b>no coverage threshold and no mutation testing</b> in the pipeline. The project's own tests reach "
    f"90.6% branch coverage overall; this is a mature, actively maintained code base (last commit 22 October 2026), "
    "which makes the defects we found more interesting rather than less."))
A(P("2.3 Objectives of our V&amp;V work", "h2"))
A(KeepTogether(bullets([
    "<b>O1</b> - Verify the selected validators against their documented behaviour and the standards they implement.",
    "<b>O2</b> - Verify the decorator contract (return True / ValidationError, never raise) for unexpected input types.",
    "<b>O3</b> - Measure how thoroughly the existing test suite exercises the code (branch coverage) and close the gaps.",
    "<b>O4</b> - Measure how well the existing and our tests detect injected faults (mutation score) and improve it.",
    "<b>O5</b> - Judge, as validation, whether the behaviour is fit for the typical purpose (e.g. guarding a form).",
    "<b>O6</b> - Report every defect with input, expected result, its source, actual result and a recommendation.",
])))
A(P("2.4 Scope", "h2"))
A(P("Nine modules were selected because they contain the most decision logic and because they map onto three "
    "equal work shares. Everything else (country codes, hashes, encodings, crypto addresses, i18n identifiers, "
    "slugs, MAC addresses) is out of scope; those modules are mostly single regular expressions."))
scope_rows = [["Share", "Module", "Public functions tested", "Key logic", "Statements / branches"]]
LOGIC = {
    "iban": ("iban", "regex + ISO 13616 mod-97 checksum"),
    "card": ("card_number, visa, mastercard, amex, diners, discover, jcb, unionpay, mir", "Luhn algorithm, brand prefix and length rules"),
    "uuid": ("uuid", "UUID parsing, type dispatch"),
    "cron": ("cron", "5 fields, ranges, lists, steps, per-field bounds"),
    "between": ("between", "min/max comparison for any comparable type"),
    "length": ("length", "parameter checks, delegates to between"),
    "email": ("email", "length limits, IP literals, 5 options, local-part regex"),
    "ip_address": ("ipv4, ipv6", "CIDR, strict, host bits, private ranges"),
    "url": ("url", "scheme, userinfo, host (domain/IPv4/IPv6), port, path, query, fragment"),
}
covmap = {r["module"]: r for r in COV}
for share, mod, _ in MODULES:
    b = covmap[mod]["after"]
    scope_rows.append([share, f"<font face='Mono'>{mod}.py</font>", LOGIC[mod][0], LOGIC[mod][1], f"{b[1]} branches"])
A(table(scope_rows, [1.1 * cm, 2.3 * cm, 5.0 * cm, 5.4 * cm, 2.8 * cm]))
A(P("Table 1 - Modules in scope and the work share they belong to.", "caption"))
A(P("2.5 Test environment", "h2"))
A(table([
    ["Item", "Version / setting"],
    ["Operating system", "macOS 26 (Darwin 25.5), Apple silicon"],
    ["Python", "3.12.16 (Homebrew); validators requires Python >= 3.11"],
    ["Installation", "pip install -e \".[crypto-eth-addresses]\" pytest pytest-cov mutmut"],
    ["pytest / coverage.py", "pytest 9.2.0, pytest-cov 7.1.0, coverage.py 7.18.0 (branch mode)"],
    ["Mutation testing", "mutmut 2.5.1 (main results), mutmut 3.10.0 (comparison, Section 6.1)"],
    ["Source under test", f"github.com/python-validators/validators @ {COMMIT[:12]}"],
], [4.2 * cm, 12.4 * cm]))
A(P("Table 2 - Test environment.", "caption"))
A(P("2.6 Test oracles", "h2"))
A(P("A test needs an independent statement of the expected result. Because the library's docstrings are short, "
    "we used the standards the library itself refers to, and recorded the source of every expected result that "
    "goes beyond the docstring:"))
A(table([
    ["Module", "Oracle(s)"],
    ["iban", "Docstring; ISO 13616-1 (structure, mod-97 = 1); ISO 13616 registry (country code, fixed length per country)"],
    ["card", "Docstrings (brand prefixes and lengths); ISO/IEC 7812-1 (PAN of 8-19 decimal digits); Luhn algorithm"],
    ["uuid", "Docstring (\"valid UUID-v4 string\"); RFC 9562 (text form, version digit)"],
    ["cron", "Docstring examples; crontab(5) field ranges and syntax"],
    ["between, length", "Docstrings (inclusive bounds, error conditions and their messages)"],
    ["email", "Docstring (options, 64/253 limits); RFC 5321 (local part, quoted strings, 254-character path limit)"],
    ["ip_address", "Docstrings; semantics of Python's ipaddress module (CIDR, strict, host bits); private ranges listed in the code"],
    ["url", "Docstring (schemes, options); RFC 3986 (userinfo, port, fragment); RFC 8089 (file URLs)"],
    ["all", "Decorator contract in utils.py: return True or ValidationError, never raise"],
], [3.2 * cm, 13.4 * cm]))
A(P("Table 3 - Sources of expected results (test oracles).", "caption"))
A(P("2.7 Validation findings", "h2"))
A(P("Validation looks at fitness for purpose rather than conformance. Three observations stand out:"))
A(KeepTogether(bullets([
    "<b>Syntactically right, semantically impossible.</b> <font face='Mono'>cron('0 0 31 2 *')</font> returns True "
    "(TC-CRON-VAL-01). The string is well formed, so verification passes, but a job scheduled for 31 February never "
    "runs. Whether a validator should catch this is a requirements question, not a coding error - a textbook case of "
    "the difference between verification and validation.",
    "<b>Checksum is not validity.</b> <font face='Mono'>iban()</font> only checks the structure and the mod-97 "
    "checksum. A payment form protected by it accepts the non-existent IBAN <font face='Mono'>ZZ8112345678901</font> "
    "(INC-01) and a German IBAN that is three characters short (INC-02). Developers expect \"valid IBAN\" to mean "
    "\"could be a real account\".",
    "<b>Names are not supported in cron.</b> crontab(5) allows <font face='Mono'>JAN</font> or "
    "<font face='Mono'>MON</font>; the library rejects them. This is not documented, so users cannot know.",
])))

# 3 Strategy ------------------------------------------------------------------------
A(P("3. Verification Strategy", "h1"))
A(P("3.1 Choice and justification of the approaches", "h2"))
A(P("We applied the three approaches announced when the group was formed - functional, structural and mutation "
    "testing - and added cause-effect graphing and pairwise combinatorial testing where the structure of the "
    "specification called for them. The reasons:"))
A(KeepTogether(bullets([
    "<b>Functional (black-box) testing first.</b> Validators are pure functions with a clear input domain, so the "
    "input space partitions naturally (valid / invalid formats, inside / outside numeric ranges). Functional testing "
    "is \"best for missing logic faults\" (Lecture 7): it is the only technique that can detect a rule the code does "
    "not implement at all, such as the missing IBAN country check.",
    "<b>Boundary value analysis</b>, because almost every validator is a set of ranges (octets 0-255, minutes 0-59, "
    "local part &lt;= 64 characters, Mastercard 2221-2720) and off-by-one errors live at range ends.",
    "<b>Cause-effect graphing</b> for the eight card-brand validators: each is the conjunction of three causes "
    "(Luhn checksum, brand prefix, brand length), which a decision table covers with four rows per brand.",
    "<b>Pairwise combinatorial testing</b> for <font face='Mono'>email()</font>, which has five independent "
    "boolean options (32 combinations). An all-pairs design needs only 6 rows (Lecture 8).",
    "<b>Structural testing (branch coverage)</b> as an adequacy criterion: after writing the functional tests we "
    "measured which branches were still unexercised and asked why (Lecture 9: \"create functional test suite first, "
    "then measure structural coverage to identify what is missing\").",
    "<b>Mutation testing</b> as a fault-based adequacy criterion (Lecture 9, test obligations derived from "
    "hypothesised faults). Coverage only says code was executed; a mutant survives when the tests execute a faulty "
    "line but do not check its effect. This was decisive for between/length, whose 100% coverage hid weak assertions.",
])))
A(P("Approaches we did not use: model-based testing (the validators are stateless, so there is no meaningful "
    "state machine), symbolic execution and data-flow testing (the functions are short; regular expressions and "
    "library calls such as <font face='Mono'>ipaddress</font> dominate the logic and are not handled well by these "
    "techniques). Regression testing is covered implicitly: the full project suite (1,516 tests) was re-run after "
    "every change and stayed green.", "body"))
A(P("3.2 Test case identification and organisation", "h2"))
A(P("Every test case has an identifier <font face='Mono'>TC-&lt;MODULE&gt;-&lt;TECHNIQUE&gt;-&lt;nn&gt;</font>, "
    "e.g. TC-CRON-BVA-03. Each case is a record (<font face='Mono'>Case</font>: id, technique, description, input, "
    "options, expected result) in <font face='Mono'>tests/sen4013/test_&lt;module&gt;_ours.py</font>; pytest runs "
    "the records and this report's tables are generated from the same records, so the report cannot drift from "
    "the code. Our tests are kept apart from the project's own tests to make our contribution visible."))
A(P("Defects are recorded as <b>incidents</b> INC-01 ... INC-14. Each incident is an executable test that asserts "
    "the <i>correct</i> behaviour and is marked <font face='Mono'>xfail(strict=True)</font>: the suite stays green "
    "while the defect exists, and turns red the day someone fixes it - a reminder to promote the test."))
A(P("3.3 Tools", "h2"))
A(table([
    ["Tool", "Purpose"],
    ["pytest 9.2", "Test runner; parametrised tests from the Case records; JUnit XML for the results in Appendix A"],
    ["coverage.py 7.18 (pytest-cov)", "Statement and branch coverage, HTML reports for the uncovered lines"],
    ["mutmut 2.5.1", "Mutation testing of all nine modules (Section 6)"],
    ["mutmut 3.10", "Run for comparison; skips decorated functions (Section 6.1, incident R-03)"],
], [4.6 * cm, 12 * cm]))
A(P("Table 4 - Tools used.", "caption"))

# 4 Functional testing ---------------------------------------------------------------
A(P("4. Functional Testing", "h1"))
A(P("For each module we first listed the equivalence classes (valid V1, V2 ... and invalid I1, I2 ...) and the "
    "boundaries from the specification, then derived test cases. The complete class lists are in the header of each "
    "test file; Appendix A lists every case. Below, each module's design is summarised with representative cases."))

DESIGN = {
    "iban": ("Valid: upper case (V1), lower case (V2), BBAN with letters (V3). Invalid: wrong check digits (I1), "
             "empty (I2), digits as country code (I3), letters as check digits (I4), separators (I5), non-ASCII (I6), "
             "not a string (I7), trailing newline (I8).",
             "Total length 14 | 15 and 34 | 35 with correct check digits, so only the length decides."),
    "card": ("card_number(): Luhn-valid / wrong check digit / empty / letter / spaces / hyphens / leading space / "
             "19-digit PAN / not a string. Brands: cause-effect graph C1 Luhn ok AND C2 prefix ok AND C3 length ok -> "
             "valid; rows TTT, FTT, TFT, TTF for each of the 8 brands (32 cases).",
             "Prefix ranges: Mastercard 50|51, 55|56, 2220|2221, 2719, 2720|2721; Mir 2199, 2204|2205; lengths: Visa "
             "15|16|17, Amex 14|15|16, Diners 13|14|15|16|17; Discover 64, 65, 66. Each number is generated with a "
             "correct Luhn digit."),
    "uuid": ("Valid: canonical v4 (V1), upper case (V2), uuid.UUID object (V3). Invalid: wrong separator, too short, "
             "non-hex, empty, None.", "-"),
    "cron": ("Valid: wildcards, single values, list, range, */n, range with step, n/m, tabs. Invalid: empty, 4 and 6 "
             "fields, non-numeric item, step 0, non-numeric step, reversed range, 3-part range, missing range start, "
             "empty list item.",
             "Every field at min-1, min, max, max+1 (minute 59|60, hour 23|24, day 0|1 and 31|32, month 0|1 and "
             "12|13, weekday 7|8); range end 60; step 0|1."),
    "between": ("Valid: int inside, only min, only max, no bounds, float, str, datetime. Invalid: below, above, None, "
                "min &gt; max, incomparable value, incomparable bounds.",
                "[1, 10]: 0, 1, 2, 9, 10, 11; 0.999 and 10.001; degenerate range [5, 5]."),
    "length": ("Valid: inside, only min, only max, empty string with min 0. Invalid: too short, too long, negative "
               "min, negative max, int, None.",
               "[3, 5]: lengths 2, 3, 4, 5, 6; parameter domain: min_val -1|0, max_val -1|0."),
    "email": ("Valid: simple, dotted, plus tag, quoted, extended Latin, sub-domain. Invalid: no @, two @, empty, "
              "leading/trailing/double dot, no TLD, label starting with '-', unquoted space, port.",
              "Local part 64|65, domain 253|254 characters. Pairwise: 6 option rows x 6 probe addresses = 36 cases, "
              "expected results derived from the option docstrings."),
    "ip_address": ("ipv4 valid: dotted quad, CIDR network, CIDR with host bits; invalid: octet &gt; 255, 3 or 5 "
                   "octets, leading zero, letters, '/' without prefix, IPv6. ipv6 valid: compressed, full, loopback, "
                   "IPv4-mapped, CIDR; invalid: ':::', two '::', non-hex, IPv4.",
                   "Octet 0, 255|256; prefix /0, /32|/33 and /128|/129; private block 172.15|172.16 ... 172.31|172.32; "
                   "'broadcast' block 223|224."),
    "url": ("Valid: domain, path+query+fragment, port, userinfo, IPv4, [IPv6], [IPv6]:port, file URL, upper case, "
            "each of the 13 schemes. Invalid: empty, space, no scheme, unsupported scheme, empty scheme, two @, illegal "
            "path / fragment character, query without '=', bad port, bad host, not a string.",
            "Port 0, 65535|65536."),
}
for share, mod, _ in MODULES:
    cases = CASES[mod]["cases"]
    by_t = collections.Counter(c.technique for c in cases)
    A(CondPageBreak(6 * cm))
    A(P(f"4.{[m for _, m, _ in MODULES].index(mod) + 1} {mod} (share {share})", "h2"))
    A(P(f"<b>Equivalence classes.</b> {DESIGN[mod][0]}", "bodyleft"))
    if DESIGN[mod][1] != "-":
        A(P(f"<b>Boundaries.</b> {DESIGN[mod][1]}", "bodyleft"))
    A(P("Cases per technique: " + ", ".join(f"{TECH_NAMES[t]} {n}" for t, n in sorted(by_t.items())) +
        f"; plus {len(CASES[mod]['incidents'])} incident test(s).", "caption"))
    sample = [c for c in cases if c.technique in ("EP", "BVA", "CEG", "COMB")]
    pick = sample[:: max(1, len(sample) // 7)][:8]
    rows = [["ID", "Description", "Input", "Exp.", "Result"]]
    for c in pick:
        inp = show(c.value) + (f" <i>[{esc(show_kwargs(c.kwargs))}]</i>" if c.kwargs else "")
        rows.append([c.id, esc(c.description), P(esc(show(c.value)) + (f"<br/><font name='Sans-Italic' size='7'>{esc(show_kwargs(c.kwargs))}</font>" if c.kwargs else ""), "cellmono"),
                     "valid" if c.expected else "invalid", status_cell(c.id)])
    A(table(rows, [3.3 * cm, 5.0 * cm, 5.2 * cm, 1.3 * cm, 1.4 * cm]))
    A(P(f"Table 5.{[m for _, m, _ in MODULES].index(mod) + 1} - Representative functional test cases for {mod}.", "caption"))

A(P("4.10 Pairwise design for email()", "h2"))
A(P("The five boolean options of <font face='Mono'>email()</font> - ipv6_address, ipv4_address, simple_host, "
    "rfc_1034, rfc_2782 - give 2<super>5</super> = 32 combinations. The six rows below form an all-pairs covering "
    "array: every pair of options takes all four value combinations at least once (checked by the test "
    "<font face='Mono'>test_pairwise_coverage</font>). Each row is run against six probe addresses (ordinary domain, "
    "single label, trailing dot, SRV labels, IPv4 literal, IPv6 literal) and the expected result is derived from "
    "the option documentation. All 36 cases passed: the options do not interfere with each other."))
from sen4013.test_email_ours import PAIRWISE_ROWS  # noqa: E402
A(table([["Row", "ipv6_address", "ipv4_address", "simple_host", "rfc_1034", "rfc_2782"]] +
        [[f"R{i}"] + ["T" if x else "F" for x in r] for i, r in enumerate(PAIRWISE_ROWS, 1)],
        [1.6 * cm] + [3 * cm] * 5))
A(P("Table 6 - All-pairs covering array for the options of email() (T = True, F = False).", "caption"))

# 5 Structural ------------------------------------------------------------------------
A(P("5. Structural Testing", "h1"))
A(P("5.1 Branch coverage before and after", "h2"))
A(P("Coverage was measured with coverage.py in branch mode, first with the project's own 1,516 tests and then "
    "with those tests plus ours. The 'ours only' column shows that our suite alone reaches the same coverage, i.e. "
    "it does not depend on the project's tests."))
rows = [["Module", "Branches", "Before: covered", "Before: missing lines", "After: covered", "Ours only", "After: missing"]]
for share, mod, _ in MODULES:
    r = covmap[mod]
    b, a, o = r["before"], r["after"], r["ours_only"]
    rows.append([mod, str(b[1]) if b[1] else "0 (no branches)", f"{b[0]}/{b[1]} ({b[2]}%)", ", ".join(map(str, b[3])) or "-",
                 f"{a[0]}/{a[1]} ({a[2]}%)", f"{o[2]}%", ", ".join(map(str, a[3])) or "-"])
A(table(rows, [2.2 * cm, 1.9 * cm, 2.6 * cm, 2.6 * cm, 2.6 * cm, 1.8 * cm, 2.9 * cm]))
A(P("Table 7 - Branch coverage of the modules in scope. The percentage is coverage.py's combined statement+branch figure; "
    "line numbers refer to commit 22786cc. For iban the 100% is statement coverage: the module has no branches.", "caption"))
A(P("5.2 How the gaps were closed", "h2"))
A(table([
    ["Uncovered element (before)", "Meaning", "Closed by"],
    ["card.py:33", "card_number() with an empty value", "TC-CARD-EP-03, TC-CARD-MUT-01"],
    ["cron.py:29", "item that is neither '*', range nor number", "TC-CRON-EP-12 ('a * * * *')"],
    ["cron.py:56", "empty cron string", "TC-CRON-EP-09"],
    ["cron.py:70", "invalid month field", "TC-CRON-BVA-11, TC-CRON-BVA-14"],
    ["email.py:68, 70, 72", "whole IP-literal branch (ipv4_address / ipv6_address)", "TC-MAIL-BR-01 ... BR-04"],
    ["ip_address.py:86, 131", "empty value for ipv4() / ipv6()", "TC-IP4-BR-01, TC-IP6-BR-01"],
    ["ip_address.py:90, 135", "strict=True without '/prefix'", "TC-IP4-BR-02, TC-IP6-BR-02"],
    ["url.py:77", "empty userinfo ('http://@example.com')", "TC-URL-BR-01"],
    ["uuid.py:35", "empty value", "TC-UUID-EP-07"],
    ["url.py:151-154", "except TypeError fallback for Python &lt; 3.9.2", "infeasible on Python 3.12 (justified, 5.3)"],
], [4 * cm, 6.6 * cm, 6 * cm]))
A(P("Table 8 - Coverage gaps and the test cases that closed them.", "caption"))
A(P("Most gaps were not obscure: the empty-input check of card_number(), the whole IP-literal handling of email() "
    "and the strict mode of ipv4()/ipv6() had simply never been executed by any test. Branch coverage pointed at "
    "them immediately - exactly its intended use as an <i>inadequacy</i> criterion."))
A(P("5.3 Infeasible elements and the limits of branch coverage", "h2"))
A(P("Lecture 9 warns that some coverage obligations cannot be satisfied (\"can't happen\" defensive checks, code "
    "for other environments) and asks for a justification of each element left uncovered. We found four such "
    "elements; two of them are invisible to branch coverage and were only found through mutation analysis:"))
A(KeepTogether(bullets([
    "<b>url.py:151-154</b> - an <font face='Mono'>except TypeError</font> fallback that only runs on Python "
    "&lt; 3.9.2. It is unreachable in the supported environment (Python &gt;= 3.11) and should be removed.",
    "<b>uuid.py:39</b> - <font face='Mono'>return UUID(value) or re.match(...)</font>. "
    "<font face='Mono'>UUID(value)</font> either raises or returns a UUID object, which is always truthy, so the "
    "regular expression can never be evaluated: an <i>infeasible condition</i> (Lecture 10). Branch coverage reports "
    "100% for this line because coverage.py does not measure the operands of <font face='Mono'>or</font>; only a "
    "condition-coverage criterion would expose it.",
    "<b>url.py:85-87</b> - the password blacklist for '/', '?', '#', '@' can never reject anything, because "
    "<font face='Mono'>urlsplit()</font> has already ended the netloc at '/', '?' and '#', and a second '@' was "
    "rejected at url.py:102. The check is dead logic that suggests protection which does not exist.",
    "<b>ip_address.py:90 and 135</b> - strict mode raises <font face='Mono'>ValueError('IPv4 address was expected "
    "in CIDR notation')</font>, but the raise sits inside the function's own <font face='Mono'>try ... except "
    "ValueError: return False</font>. The line is covered, yet the message can never reach the caller.",
])))

# 6 Mutation --------------------------------------------------------------------------
A(P("6. Mutation Testing", "h1"))
A(P("6.1 Tool selection: why mutmut 2.5.1", "h2"))
A(P("We first ran the current mutmut 3.10, as planned. It generated 317 mutants, but none in "
    "<font face='Mono'>card.py</font>, <font face='Mono'>between.py</font>, <font face='Mono'>length.py</font> or "
    "<font face='Mono'>email.py</font>. Reading its source showed why: mutmut 3 skips every decorated function, "
    "because it re-wires functions through a 'trampoline' that decorators could break. In this library <b>all "
    "55 public validators are decorated with @validator</b>, so mutmut 3 only mutated undecorated helper functions "
    "and silently left the actual validation logic untested. A mutation score from that run would have looked "
    "meaningful but measured the wrong code. We therefore used mutmut 2.5.1, which mutates whole files, for all "
    "results below, running each module against its own test file(s) for a clean attribution."))
mm3rows = [["mutmut 3.10 (project tests)", "Mutants", "Killed", "Score"]]
for r in MM3:
    mm3rows.append([r["module"], str(r["total"]), str(r["killed"]), f"{r['score']}%"])
mm3rows.append(["card, between, length, email", "0", "-", "not mutated"])
A(table(mm3rows, [6 * cm, 3 * cm, 3 * cm, 3 * cm]))
A(P("Table 9 - mutmut 3.10 run, kept for comparison: decorated validators are not mutated at all.", "caption"))

A(P("6.2 Results before and after", "h2"))
rows = [["Module", "Mutants", "Killed before", "Score before", "Killed after", "Score after", "Survivors after"]]
for share, mod, _ in MODULES:
    b, a = MB[mod], MA[mod]
    rows.append([mod, str(b["total"]), str(b["killed"]), f"{b['score']}%", str(a["killed"]), f"{a['score']}%", str(a["survived"])])
b, a = MB["TOTAL"], MA["TOTAL"]
rows.append(["<b>Total</b>", f"<b>{b['total']}</b>", f"<b>{b['killed']}</b>", f"<b>{b['score']}%</b>", f"<b>{a['killed']}</b>",
             f"<b>{a['score']}%</b>", f"<b>{a['survived']}</b>"])
A(table(rows, [2.6 * cm, 2 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm, 2.4 * cm]))
A(P("Table 10 - mutmut 2.5.1: 'before' = the module's own project test file; 'after' = the same file plus our "
    "test file.", "caption"))
A(P(f"All {a['survived']} mutants that survive our suite were inspected one by one and are <b>equivalent</b>: no "
    "input can distinguish them from the original program (Table 11). Excluding them, the score rises from "
    f"{b['killed']}/{b['total'] - N_EQUIV} = {pct(b['killed'], b['total'] - N_EQUIV)} to "
    f"{a['killed']}/{a['total'] - N_EQUIV} = <b>100%</b>. Note how misleading coverage alone was: between.py and "
    "length.py had 100% branch coverage before, yet 4 of 15 and 4 of 12 mutants survived, because no test checked "
    "the error messages or the legal boundary <font face='Mono'>max_val=0</font>."))
A(P("6.3 Iterations", "h2"))
A(KeepTogether(bullets([
    f"<b>Iteration 0</b> (project tests): {MB['TOTAL']['killed']} of {MB['TOTAL']['total']} mutants killed "
    f"({MB['TOTAL']['score']}%). Survivors pointed at missing tests: empty input to iban() and card_number(), "
    "cron step 1 (<font face='Mono'>int(step) &lt; 1</font> -> <font face='Mono'>&lt;= 1</font> survived), "
    "cron ranges with start = end, start = max, end = min, minute 60, month 13, unchecked error messages, "
    "the scheme list of url(), the IP-literal branch of email().",
    "<b>Iteration 1</b> (our first suite): 369 killed (90.4%), 39 survivors.",
    "<b>Iteration 2</b>: of the 39 survivors, 10 were killable. Two showed errors in our own test design "
    "(R-04, R-05 in Section 8.1). Cases added: <font face='Mono'>'+5-10 * * * *'</font> (int('+5') succeeds although "
    "'+5' is not a decimal string), email() called without options (the pairwise cases always passed every option "
    "explicitly, so mutated <i>defaults</i> survived), and an IPv6 URL with port 65535 (port 8080 happens to be a "
    "valid hexadecimal IPv6 group, which hid mutants #71 and #73). Result: "
    f"{MA['TOTAL']['killed']} killed ({MA['TOTAL']['score']}%), {MA['TOTAL']['survived']} equivalent survivors.",
])))
A(P("6.4 Mutants that are 'more correct' than the original", "h2"))
A(P("Five url() mutants (#38-#42) survived iteration 1 for an unusual reason: on the inputs that distinguish them, "
    "the <i>mutant</i> agrees with RFC 3986 and the <i>original</i> does not. Mutants #38, #39, #41 and #42 reject "
    "<font face='Mono'>http://user:p\"w@example.com</font>, which RFC 3986 forbids because '\"' is not allowed in "
    "userinfo; the original accepts it (INC-13). Mutant #40 accepts the correctly percent-encoded user name in "
    "<font face='Mono'>http://us%22er:a:b@example.com</font>, which the original rejects (INC-14). These mutants are "
    "killed by the incident tests, which assert the RFC behaviour. Mutation analysis here did more than grade the "
    "test suite: it led us to two defects that none of our functional cases had targeted."))
A(P("6.5 Equivalent mutants", "h2"))
A(table([["Module", "Mutant(s)", "Change", "Why it is equivalent"]] +
        [[m, n, P(esc(c), "cellmono"), w] for m, n, c, w in EQUIVALENT],
        [2.2 * cm, 1.9 * cm, 5.2 * cm, 7.3 * cm]))
A(P(f"Table 11 - The {N_EQUIV} surviving mutants and the argument for their equivalence.", "caption"))

# 7 Results ---------------------------------------------------------------------------
A(P("7. Test Results Summary", "h1"))
rows = [["Module", "Share", "Test cases", "Passed", "Defects found (xfail)", "Techniques"]]
tot_c = tot_p = tot_x = 0
for share, mod, _ in MODULES:
    cs = CASES[mod]["cases"]
    p = sum(1 for c in cs if RESULTS.get(c.id) == "passed")
    x = len(CASES[mod]["incidents"])
    tot_c += len(cs); tot_p += p; tot_x += x
    rows.append([mod, share, str(len(cs)), str(p), str(x), ", ".join(sorted({c.technique for c in cs}))])
rows.append(["<b>Total</b>", "", f"<b>{tot_c}</b>", f"<b>{tot_p}</b>", f"<b>{tot_x}</b>", ""])
A(table(rows, [2.6 * cm, 1.3 * cm, 2.2 * cm, 1.8 * cm, 3.2 * cm, 5.5 * cm]))
A(P(f"Table 12 - Results per module. In addition, {N_EXTRA} parametrised checks (error-message assertions and the "
    "pairwise self-check) passed.", "caption"))
A(P(f"Overall, the suite in <font face='Mono'>tests/sen4013</font> executes {OURS['tests']} tests: "
    f"{OURS['tests'] - OURS['skipped']} pass and {OURS['skipped']} are expected failures, one for each open "
    f"defect. The project's own {PROJECT['tests']} tests still pass with our changes, so no regression was "
    "introduced. Every functional expectation that disagreed with the implementation was investigated against its "
    "oracle; where the implementation was wrong it became an incident, where our expectation was wrong the test was "
    "corrected and the correction is listed in Section 8.1."))

# 8 Incidents -------------------------------------------------------------------------
A(P("8. Test Incidents", "h1"))
A(P("8.1 Resolved test incidents", "h2"))
A(table([
    ["ID", "Incident", "Resolution"],
    ["R-01", "28 of the project's tests (Ethereum addresses) failed after a plain <font face='Mono'>pip install -e .</font>: "
             "ImportError for the optional dependency eth-hash.", "Install the extra: <font face='Mono'>pip install -e \".[crypto-eth-addresses]\"</font>; "
             "afterwards all 1,516 tests pass."],
    ["R-02", "The system Python (3.9) could not install validators 0.36.0, which requires Python &gt;= 3.11.", "Virtual environment with Python 3.12.16."],
    ["R-03", "mutmut 3.10 produced no mutants for card, between, length and email (decorated functions are skipped).",
             "Switched to mutmut 2.5.1 for all reported results; mutmut 3 run kept for comparison (6.1)."],
    ["R-04", "Our case 'a-5 * * * *' was meant to kill cron mutant #21 but did not: int('a') raises anyway.",
             "Replaced by '+5-10 * * * *' (TC-CRON-MUT-06): int('+5') succeeds, so only the removed check rejects it."],
    ["R-05", "We expected strict mode to return the reason 'IPv4 address was expected in CIDR notation'. Wrong: the "
             "message is swallowed inside the function.", "Test rewritten to document the behaviour; mutants #23/#39 classified as equivalent; recommendation 9.2."],
    ["R-06", "Cases with a second ']' (TC-URL-MUT-05/06) were meant to kill url mutants #67/#77, but urlsplit() "
             "rejects such URLs first.", "Kept as valid invalid-input cases; mutants classified as equivalent."],
], [1.2 * cm, 8.4 * cm, 7 * cm]))
A(P("Table 13 - Resolved incidents (environment problems and errors in our own test design).", "caption"))
A(P("8.2 Unresolved test incidents (defects in validators 0.36.0)", "h2"))
SEV = {"INC-01": "Medium", "INC-02": "Medium", "INC-03": "Medium", "INC-04": "Medium", "INC-05": "High",
       "INC-06": "Low", "INC-07": "High", "INC-08": "Medium", "INC-09": "High", "INC-10": "Low", "INC-11": "Low",
       "INC-12": "High", "INC-13": "Medium", "INC-14": "Low"}
MOD_OF = {i.id: m for m, v in CASES.items() for i in v["incidents"]}
rows = [["ID", "Module", "Input", "Expected (oracle)", "Actual", "Sev."]]
for i in ALL_INCIDENTS:
    c = i.case
    inp = esc(show(c.value)) + (f"<br/><font name='Sans-Italic' size='7'>{esc(show_kwargs(c.kwargs))}</font>" if c.kwargs else "")
    rows.append([i.id, MOD_OF[i.id], P(inp, "cellmono"),
                 P(f"<b>{'valid' if c.expected else 'invalid'}</b> - {esc(i.oracle)}", "cellsmall"),
                 P(esc(i.actual), "cellsmall"), SEV[i.id]])
A(table(rows, [1.3 * cm, 1.7 * cm, 3.6 * cm, 4.6 * cm, 3.9 * cm, 1.5 * cm]))
A(P("Table 14 - Open defects. Severity: High = the validator crashes and breaks its own contract; Medium = invalid "
    "data is accepted; Low = rare valid data is rejected or the documentation is inaccurate. Each row is an "
    "executable strict-xfail test (TC-...-INC-nn).", "caption"))
A(P("The defects fall into four groups. <b>(1) Crashes on unexpected types</b> (INC-05, 07, 09, 12): "
    "uuid(), cron(), email() and ipv4(private=...) call string methods on their argument; an AttributeError is not "
    "among the exceptions the decorator converts, so the caller receives an exception instead of a "
    "ValidationError. Other validators (iban, slug, card_number, url) handle the same input correctly, which shows "
    "the contract is intended. <b>(2) Unicode digits</b> (INC-03, 08): Python's <font face='Mono'>int()</font> and "
    "<font face='Mono'>str.isdecimal()</font> accept any Unicode decimal digit, so full-width or Arabic-Indic digits "
    "pass as card numbers and cron values. <b>(3) Missing rules</b> (INC-01, 02, 04, 10): the IBAN country registry, "
    "the minimum PAN length and the 254-character e-mail limit are not implemented. <b>(4) Inconsistent or "
    "over-permissive parsing</b> (INC-06, 11, 13, 14)."))

# 9 Recommendations -------------------------------------------------------------------
A(P("9. Recommendations", "h1"))
A(P("9.1 Fixes for the defects", "h2"))
A(table([
    ["Defect(s)", "Recommendation"],
    ["INC-05, 07, 09, 12", "Enforce the contract once, in the decorator: return a ValidationError for any value that is not "
                           "a str (or add AttributeError to the caught exceptions). One change fixes all four crashes."],
    ["INC-03, 08", "Accept ASCII digits only: <font face='Mono'>value.isascii() and value.isdigit()</font>, or a regex with "
                   "<font face='Mono'>re.ASCII</font>, before calling int()."],
    ["INC-01, 02", "Add the ISO 13616 registry (country code -> IBAN length, about 90 entries) and check it before mod-97; "
                   "offer <font face='Mono'>strict_country=False</font> for backward compatibility."],
    ["INC-04", "Require 8-19 digits in card_number() (ISO/IEC 7812-1)."],
    ["INC-10", "Reject addresses longer than 254 characters in email()."],
    ["INC-11", "Add the space character (%d32) to the quoted-string character class of the local part."],
    ["INC-13, 14", "Validate userinfo against the RFC 3986 grammar (unreserved / pct-encoded / sub-delims / ':') instead "
                   "of the e-mail local-part regex, and treat one or several ':' the same way."],
    ["INC-06", "Either check the version digit or change the docstring from 'UUID-v4' to 'UUID'."],
], [3.4 * cm, 13.2 * cm]))
A(P("Table 15 - Recommended fixes.", "caption"))
A(P("9.2 Code-quality recommendations", "h2"))
A(KeepTogether(bullets([
    "Remove the unreachable code found by structural and mutation analysis: the <font face='Mono'>or re.match(...)</font> "
    "in uuid(), the Python &lt; 3.9.2 fallback in url(), the no-op password blacklist in url(), and the redundant "
    "253-character check in email().",
    "In ipv4()/ipv6() strict mode, return the reason to the caller (raise outside the try block or return a "
    "ValidationError with a message) so that users learn <i>why</i> their value was rejected.",
    "Document unsupported cron features (month and weekday names) and the meaning of 'valid' for each validator.",
])))
A(P("9.3 Process recommendations", "h2"))
A(KeepTogether(bullets([
    "Add a branch-coverage threshold to the CI pipeline; the gaps we closed (e.g. the whole IP-literal branch of "
    "email()) would have been caught automatically.",
    "Add mutation testing for the core modules, using a tool that handles decorated functions (mutmut 2.x or "
    "cosmic-ray), or apply the decorator by assignment so that mutmut 3 can see the functions.",
    "Add property-based tests (Hypothesis) for the robustness contract: 'for any object x, validator(x) is True or "
    "a ValidationError'. Such a test would have found INC-05, 07, 09 and 12 at once.",
    "Merge our test suite (tests/sen4013) upstream; the incident tests are ready-made regression tests for the fixes.",
])))

# 10 Conclusion -----------------------------------------------------------------------
A(P("10. Conclusion", "h1"))
A(P(f"Starting from a project that already had 1,516 passing tests and 90.6% branch coverage, systematic "
    f"black-box design, coverage analysis and mutation analysis together found {len(ALL_INCIDENTS)} real defects, "
    "four pieces of unreachable code and two errors in our own reasoning. The techniques complemented each other: "
    "boundary value analysis found the length and range defects, robustness partitions found the crashes, branch "
    "coverage found never-executed features, and mutation testing exposed weak assertions behind 100% coverage, "
    "the blind spot of mutmut 3 for decorated code, and two URL defects. The most important lesson is that "
    "coverage measures execution, not checking: only mutation analysis showed how much of the 'fully covered' code "
    "was still effectively untested."))

# References --------------------------------------------------------------------------
A(P("References", "h1"))
REFS = [
    "Anthropic. (2026). <i>Claude</i> (Opus 5.5) [Large language model]. https://www.anthropic.com/claude",
    "Berners-Lee, T., Fielding, R., &amp; Masinter, L. (2005). <i>Uniform resource identifier (URI): Generic syntax</i> (RFC 3986). IETF. https://doi.org/10.17487/RFC3986",
    "Davis, K., Peabody, B., &amp; Leach, P. (2024). <i>Universally unique identifiers (UUIDs)</i> (RFC 9562). IETF. https://doi.org/10.17487/RFC9562",
    "International Organization for Standardization. (2017). <i>Identification cards - Identification of issuers - Part 1: Numbering system</i> (ISO/IEC 7812-1:2017).",
    "International Organization for Standardization. (2020). <i>Financial services - International bank account number (IBAN) - Part 1: Structure of the IBAN</i> (ISO 13616-1:2020).",
    "Jia, Y., &amp; Harman, M. (2011). An analysis and survey of the development of mutation testing. <i>IEEE Transactions on Software Engineering, 37</i>(5), 649-678.",
    "Klensin, J. (2008). <i>Simple mail transfer protocol</i> (RFC 5321). IETF. https://doi.org/10.17487/RFC5321",
    "Kuhn, D. R., Wallace, D. R., &amp; Gallo, A. M. (2004). Software fault interactions and implications for software testing. <i>IEEE Transactions on Software Engineering, 30</i>(6), 418-421.",
    "Pezzè, M., &amp; Young, M. (2008). <i>Software testing and analysis: Process, principles, and techniques</i>. Wiley.",
    "python-validators contributors. (2026). <i>validators</i> (Version 0.36.0) [Computer software]. GitHub. https://github.com/python-validators/validators",
    "Inozemtseva, L., &amp; Holmes, R. (2014). Coverage is not strongly correlated with test suite effectiveness. In <i>Proceedings of the 36th International Conference on Software Engineering</i> (pp. 435-445). ACM.",
]
for r in sorted(REFS):
    A(P(r, "ref"))

# Appendix A --------------------------------------------------------------------------
A(PageBreak())
A(P("Appendix A - Complete Test Case Catalogue", "h1"))
A(P("Every test case of tests/sen4013 with its result from the final run. 'pass' = actual result equals the "
    "expected result; 'defect' = expected failure documenting an open incident. Inputs are shown as Python "
    "literals with non-ASCII characters escaped; options are shown in italics.", "bodyleft"))
for share, mod, _ in MODULES:
    A(CondPageBreak(4 * cm))
    A(P(f"A.{[m for _, m, _ in MODULES].index(mod) + 1} {mod}", "h2"))
    rows = [["ID", "Tech.", "Description", "Input", "Exp.", "Result"]]
    items = [(c, c.id) for c in CASES[mod]["cases"]] + [(i.case, i.id) for i in CASES[mod]["incidents"]]
    for c, rid in items:
        inp = esc(show(c.value)) + (f"<br/><font name='Sans-Italic' size='6.5'>{esc(show_kwargs(c.kwargs))}</font>" if c.kwargs else "")
        rows.append([P(c.id, "cellsmall"), P(c.technique, "cellsmall"), P(esc(c.description), "cellsmall"),
                     P(inp, "cellmono"), P("valid" if c.expected else "invalid", "cellsmall"), status_cell(rid)])
    A(table(rows, [3.3 * cm, 1.4 * cm, 4.9 * cm, 4.6 * cm, 1.2 * cm, 1.2 * cm]))

# Appendix B --------------------------------------------------------------------------
A(P("Appendix B - Reproducing the Results", "h1"))
A(code("git clone https://github.com/python-validators/validators.git && cd validators\n"
       f"git checkout {COMMIT[:12]}\n"
       "python3.12 -m venv .venv && source .venv/bin/activate\n"
       "pip install -e \".[crypto-eth-addresses]\" pytest pytest-cov \"mutmut==2.5.1\"\n"
       "# copy tests/sen4013 from our submission into tests/\n"
       "pytest tests/sen4013 -rx                       # our suite, lists the 14 incidents\n"
       "pytest tests --cov=validators --cov-branch --cov-report=html   # coverage after\n"
       "pytest tests --ignore=tests/sen4013 --cov=validators --cov-branch   # coverage before\n"
       "python scripts/run_mutation.py before   # mutmut 2.5.1, project tests only\n"
       "python scripts/run_mutation.py after    # project tests + tests/sen4013"))
A(P("Appendix C - Work Shares", "h1"))
A(P("Following the group briefing of 7 December 2026, the work was split by module so that every member applied "
    "all techniques to their own modules and presents them in the video.", "bodyleft"))
A(table([["Share", "Modules", "Member"]] + [[k, v[0], v[1]] for k, v in SHARES.items()], [2 * cm, 7 * cm, 7.6 * cm]))

OUT.parent.mkdir(exist_ok=True)
doc = Doc(str(OUT), "SEN4013 - V&V of validators - Project Report", title="SEN4013 Project Report - validators",
          author="Abdukhamidov, Gökçe, Karadağ")
doc.multiBuild(story)
print("written", OUT)
