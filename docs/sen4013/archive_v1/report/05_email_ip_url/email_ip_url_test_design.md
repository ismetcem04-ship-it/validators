# email + ip_address + url - Test Design and Results

Modules: `email.py`, `ip_address.py` (ipv4, ipv6), `url.py` | Test file: `tests/sen4013/test_email_ip_url_ours.py`
Result: 105 passed, 8 xfailed (known defects)
Scope: email and ip_address in depth (EP + BVA + coverage + mutation, 2 iterations); url with EP + port BVA + coverage
(url is the largest module; mutation testing of url is left as future work).

## email - how the code works
Empty or not exactly one `@` -> invalid; local part > 64 or domain > 253 -> invalid; with `ipv4_address`/`ipv6_address`
the domain must be in `[...]`; local part checked by a regex (dot-atom, extended Latin, quoted-string); domain checked by `hostname()`.

### email - Equivalence classes and boundaries

| ID | Class | Value | Expected | Actual |
|---|---|---|---|---|
| EM_V1 | Simple | a@example.com | Valid | Valid |
| EM_V2 | Dots and plus | first.last+tag@example.com | Valid | Valid |
| EM_V3 | Uppercase | A@EXAMPLE.COM | Valid | Valid |
| EM_V4 | Extended Latin (Turkish) | çağrı@example.com | Valid | Valid |
| EM_V5 | IPv4 literal, flag on | a@[1.2.3.4] | Valid | Valid |
| EM_V6 | IPv6 literal, flag on | a@[::1] | Valid | Valid |
| EM_V7 | Simple host, flag on | a@localhost | Valid | Valid |
| EM_I1..I12 | empty / no @ / two @ / no TLD / leading, trailing, double dot / space / IP literal with flag off / IPv4 without brackets / IPv6 with IPv4 flag / simple host with flag off | - | Invalid | Invalid |
| EM_B1 | Local part 63 | a*63@example.com | Valid | Valid |
| EM_B2 | Local part 64 (max) | a*64@example.com | Valid | Valid |
| EM_B3 | Local part 65 | a*65@example.com | Invalid | Invalid |
| EM_B4 | Domain 253 (max) | a@<253 chars> | Valid | Valid |
| EM_B5 | Domain 254 | a@<254 chars> | Invalid | Invalid |

### email - Known defects (RFC 5321 / RFC 5322)

| ID | Case | Value | Expected | Actual |
|---|---|---|---|---|
| EM_D1 | Total length 318 > 254 (RFC 5321) | a*64@<253 chars> | Invalid | **Valid** |
| EM_D2 | NO-BREAK SPACE in local part | a b@example.com | Invalid | **Valid** |
| EM_D3 | Multiplication sign in local part | a×b@example.com | Invalid | **Valid** |
| EM_D4 | Double brackets | a@[[1.2.3.4]] (ipv4 flag) | Invalid | **Valid** |
| EM_D5 | Quoted-pair `\"` | "a\"b"@example.com | Valid | **Invalid** |
| EM_D6 | Space in quoted-string | "a b"@example.com | Valid | **Invalid** |
Root causes: D2/D3 - regex range U+00A0-U+00FF also contains symbols and the no-break space;
D4 - `lstrip("[")`/`rstrip("]")` remove ALL brackets; D5 - in `\\[\011.]` the dot inside `[...]` is a literal dot,
so only `\.` and backslash-TAB are accepted; D6 - the quoted-string character class starts at `!` (0x21) and excludes space.
D5 and D6 were found during iteration 2 (a test written to kill a mutant failed instead).

## ipv4 / ipv6 - Equivalence classes and boundaries

| Group | Cases | Result |
|---|---|---|
| EP ipv4 | typical, empty, 3 and 5 octets, leading zero, negative, letters, Arabic-Indic digits | all as expected |
| BVA octet 0-255 | 0.0.0.0 valid, 255.255.255.255 valid, 256 in first / last octet invalid | as expected |
| BVA prefix 0-32 | /0 valid, /32 valid, /33 invalid | as expected |
| CIDR flags | network valid; strict without prefix invalid; host bits with host_bit=False invalid; cidr=False with prefix invalid | as expected |
| BVA private 172.16-172.31 | 172.15.255.255 no, 172.16.0.0 yes, 172.31.255.255 yes, 172.32.0.0 no | as expected |
| BVA private 192.168 / 10 | 192.167.255.255 no, 192.168.0.0 yes, 192.169.0.0 no; 9.255.255.255 no, 10.0.0.0 yes, 11.0.0.0 no | as expected |
| EP ipv6 | ::1, 2001:db8::1, ::ffff:1.2.3.4, zone id fe80::1%eth0, empty, invalid hex | as expected |
| BVA ipv6 | 8 groups valid / 9 invalid; prefix /128 valid / /129 invalid | as expected |

### ip_address - Known defects

| ID | Case | Expected | Actual |
|---|---|---|---|
| V4_D1 / V6_D1 | strict CIDR without prefix | Invalid with reason "IPv4/IPv6 address was expected in CIDR notation" | **Invalid, reason lost** |
Root cause: the function raises ValueError with a message and then catches it in its own `except` and returns False.
Validation observation: with `private=True`, the library also counts 0.0.0.0 and 224.0.0.0-255.255.255.255 (multicast/reserved) as "private".

## url - Equivalence classes and port boundaries
Valid: https, path+query+fragment, ftp, user:pass, IPv4 host, IPv6 host with port, punycode, Unicode host, empty userinfo (`https://@example.com`).
Invalid: empty, no scheme, no host, space in host, `javascript:` scheme, `localhost` (simple host off by default).
Port BVA: 1 valid, 65535 valid, 65536 invalid. All as expected.

## Structural testing (branch coverage)
Full output: `coverage_output.txt`

| Module | Original tests | Our tests only | Original + ours |
|---|---|---|---|
| email.py | 74% (68-72: IP-literal branch never tested) | **100%** | 100% |
| ip_address.py | 84% (86, 90, 131, 135: empty input, strict CIDR) | **100%** | 100% |
| url.py | 92% (77, 153-154) | 85% | **95%** (153-154 only) |
url.py line 77 (empty userinfo) is covered by our test UR_V9. Lines 153-154 are unreachable on Python >= 3.9.2:
they are a fallback `except TypeError` for old Python versions (dead code), so 100% is not achievable on our environment.

## Mutation testing (mutmut 3.10.0) - email.py + ip_address.py
Workaround as before (`@validator` -> `f = validator(f)` for email, ipv4, ipv6 during the run only, reverted afterwards).

| Test set | Mutants | Killed | Survived | Score |
|---|---|---|---|---|
| Original tests (test_email.py + test_ip_address.py) | 160 | 96 | 64 | 60.0% |
| Our tests - iteration 1 | 160 | 108 | 52 | 67.5% |
| **Our tests - iteration 2** | 160 | **134** | **26** | **83.8%** |
| Iteration 2, excluding 26 equivalent / unobservable | 134 | 134 | 0 | 100% adjusted |

### Iteration 2: gaps found by surviving mutants

| Surviving mutants (iteration 1) | Gap | Tests added |
|---|---|---|
| email defaults rfc_1034 / rfc_2782 -> True | default behaviour for trailing dot / underscore never checked | EM_M1, EM_M2 |
| `startswith("[") and endswith("]")` -> `or` | half-bracketed IP literal never tested | EM_M3, EM_M4 |
| `may_have_port=False` -> `True` | port in e-mail domain never tested | EM_M5 |
| `skip_ipv4_addr` -> None / removed | bare IPv4 domain with default flags never tested | EM_M7 |
| quoted-string regex mutants | quoted local part never tested positively | EM_M6, EM_M8 (and found defects D5, D6) |
| ipv4/ipv6 default `cidr=True` -> False | default CIDR acceptance never tested | IP_M1, IP_M2 |
| `count("/") != 1` -> `!= 2` | strict mode WITH a prefix never tested | IP_M3, IP_M4 |
| `IPv4Address(...) and _check_private_ip(...)` -> `or` | private filter only tested on the CIDR path | IP_M5 - IP_M7 |
| ipv6 `host_bit` default / `strict=not host_bit` | host bits in IPv6 never tested | IP_M8, IP_M9 |
| strings in `_check_private_ip` | 0.0.0.0 and 224-255 ranges never tested | IP_M10 - IP_M13 |

### Remaining 26 surviving mutants (equivalent or unobservable)

| Mutants | Why they cannot be killed |
|---|---|
| ipv4/ipv6 mutmut_11-14 (8) | Change the CIDR error message, but the message is swallowed by the function (defect V4_D1/V6_D1), so it is never observable. |
| email mutmut_74, 76, 77, 79, 80, 83 (6) | Change letter case in the regex (`ſ` vs `ſ`, `a-z` vs `A-Z`); the regex uses re.IGNORECASE. |
| email mutmut_6, 17, 18, 20 (4) | Change how `@` is split; the code already guarantees exactly one `@`, or the change ends in an unpacking error that @validator turns into the same invalid result. |
| email mutmut_25 (1) | Domain limit 253 -> 254; `hostname()` enforces its own 253 limit, so the check is redundant. |
| email mutmut_38, 39 (2) | `lstrip("[")` -> `lstrip("XX[XX")`: also strips the letter X, which never appears at the edge of an IP literal. |
| email mutmut_47, 49, 50, 56, 57 (5) | Replace `False` with `None` or drop an argument whose default is `False`; behaviour is identical. |
