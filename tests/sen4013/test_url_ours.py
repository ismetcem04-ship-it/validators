"""SEN4013 - Share C - url()  (src/validators/url.py)

Specification used as test oracle
    * Library docstring: scheme must be one of file, ftp, ftps, git, http, https, irc,
      rtmp, rtmps, rtsp, sftp, ssh, telnet; no whitespace / control characters;
      netloc = [userinfo@]host[:port]; host may be a domain, IPv4 or [IPv6];
      simple_host / rfc_1034 / rfc_2782 / skip_ipv4_addr / skip_ipv6_addr /
      may_have_port / strict_query / private change what the host may be.
    * RFC 3986 (generic URI syntax): userinfo may be empty; fragment characters;
      RFC 8089: file URLs may have an empty authority or 'localhost'.

Equivalence classes
    Valid    V1 domain  V2 path+query+fragment  V3 port  V4 userinfo  V5 IPv4 host
             V6 [IPv6] host  V7 [IPv6]:port  V8 file URL  V9 every supported scheme
    Invalid  I1 empty  I2 whitespace  I3 no scheme  I4 unsupported scheme
             I5 empty scheme  I6 two '@'  I7 illegal path / fragment character
             I8 non-'key=value' query in strict mode  I9 bad port  I10 bad host

Boundary values: port 65535 | 65536 and 0.

Infeasible elements (justified, see report section 5.3)
    * url.py:153-154  `except TypeError` fallback runs only on Python < 3.9.2.
    * url.py:85-87    the password check for '/', '?', '#', '@' can never fail:
      urlsplit() already ends the netloc at '/', '?' and '#', and a second '@' is
      rejected earlier (url.py:102). Mutants there (#47-#50) are equivalent.
"""

import pytest

from validators import url

from .helpers import Case, Incident, check, incident_params, params

SCHEMES = ["file", "ftp", "ftps", "git", "http", "https", "irc", "rtmp", "rtmps", "rtsp", "sftp", "ssh", "telnet"]

EP_CASES = [
    Case("TC-URL-EP-01", "EP", "V1 https + domain", "https://example.com", True),
    Case("TC-URL-EP-02", "EP", "V2 path, query and fragment", "https://example.com/path?q=1&r=2#top", True),
    Case("TC-URL-EP-03", "EP", "V3 port", "http://example.com:8080", True),
    Case("TC-URL-EP-04", "EP", "V4 user and password", "http://user:pass@example.com", True),
    Case("TC-URL-EP-05", "EP", "V5 IPv4 host", "http://192.168.0.1/", True),
    Case("TC-URL-EP-06", "EP", "V6 [IPv6] host", "http://[2001:db8::1]/", True),
    Case("TC-URL-EP-07", "EP", "V7 [IPv6] host with port (kills #71-#73)", "http://[2001:db8::1]:8080/", True),
    Case("TC-URL-EP-08", "EP", "V8 file URL, empty authority", "file:///etc/hosts", True),
    Case("TC-URL-EP-09", "EP", "upper-case scheme and host", "HTTP://EXAMPLE.COM", True),
    Case("TC-URL-EP-10", "EP", "I1 empty", "", False),
    Case("TC-URL-EP-11", "EP", "I2 space inside", "http://exa mple.com", False),
    Case("TC-URL-EP-12", "EP", "I3 no scheme", "example.com", False),
    Case("TC-URL-EP-13", "EP", "I4 unsupported scheme", "javascript:alert(1)", False),
    Case("TC-URL-EP-14", "EP", "I5 scheme-relative URL (kills `else False` mutant #29)", "//example.com", False),
    Case("TC-URL-EP-15", "EP", "I6 two @ in netloc (kills #53-#56)", "http://a@b@example.com", False),
    Case("TC-URL-EP-16", "EP", "I7 '<' in path", "http://example.com/a<b", False),
    Case("TC-URL-EP-17", "EP", "I7 '<' in fragment (kills `|=` mutant #94)", "http://example.com/#a<b", False),
    Case("TC-URL-EP-18", "EP", "I8 query 'a' without '=' (strict)", "http://example.com/?a", False),
    Case("TC-URL-EP-19", "EP", "I10 host without TLD", "http://example", False),
    Case("TC-URL-EP-20", "EP", "I10 host label starts with '-'", "http://-example.com", False),
    Case("TC-URL-EP-21", "EP", "I10 underscore in host", "http://exa_mple.com", False),
    Case("TC-URL-EP-22", "EP", "I10 IPv4 with octets > 255", "http://256.256.256.256/", False),
    Case("TC-URL-EP-23", "EP", "I9 non-numeric port", "http://example.com:abc", False),
    Case("TC-URL-EP-24", "EP", "not a string", 123, False),
]

BVA_CASES = [
    Case("TC-URL-BVA-01", "BVA", "port 0 (min-1)", "http://example.com:0", False),
    Case("TC-URL-BVA-02", "BVA", "port 65535 (max)", "http://example.com:65535", True),
    Case("TC-URL-BVA-03", "BVA", "port 65536 (max+1)", "http://example.com:65536", False),
]

OPTION_CASES = [
    Case("TC-URL-OPT-01", "BR", "single-label host, default", "http://localhost/", False),
    Case("TC-URL-OPT-02", "BR", "single-label host, simple_host=True (kills #101)", "http://localhost/", True, {"simple_host": True}),
    Case("TC-URL-OPT-03", "BR", "SRV labels, default", "http://_sip._tcp.example.com", False),
    Case("TC-URL-OPT-04", "BR", "SRV labels, rfc_2782=True (kills #105)", "http://_sip._tcp.example.com", True, {"rfc_2782": True}),
    Case("TC-URL-OPT-05", "BR", "trailing dot, default", "http://example.com.", False),
    Case("TC-URL-OPT-06", "BR", "trailing dot, rfc_1034=True", "http://example.com.", True, {"rfc_1034": True}),
    Case("TC-URL-OPT-07", "BR", "bad query, strict_query=False", "http://example.com/?a", True, {"strict_query": False}),
    Case("TC-URL-OPT-08", "BR", "private IPv4, private=True", "http://192.168.0.1/", True, {"private": True}),
    Case("TC-URL-OPT-09", "BR", "private IPv4, private=False", "http://192.168.0.1/", False, {"private": False}),
    Case("TC-URL-OPT-10", "BR", "IPv6 host, skip_ipv6_addr=True", "http://[2001:db8::1]/", False, {"skip_ipv6_addr": True}),
    Case("TC-URL-OPT-11", "BR", "IPv4 host, skip_ipv4_addr=True", "http://192.168.0.1/", False, {"skip_ipv4_addr": True}),
    Case("TC-URL-OPT-12", "BR", "port, may_have_port=False", "http://example.com:8080", False, {"may_have_port": False}),
]

# url.py:77 (`if not value: return True` for an empty userinfo) was never executed, and the
# colon-counting branches of _validate_auth_segment had surviving mutants (#36-#42, #51).
AUTH_CASES = [
    Case("TC-URL-BR-01", "BR", "empty userinfo 'http://@host' (url.py:77)", "http://@example.com", True),
    Case("TC-URL-BR-02", "BR", "userinfo without ':' (url.py:83)", "http://user@example.com", True),
    Case("TC-URL-BR-03", "BR", "userinfo with two ':' (url.py:81)", "http://user:pa:ss@example.com", True),
    Case("TC-URL-BR-04", "BR", "invalid user name, valid password (kills `and`->`or` #51)", 'http://us"er:pw@example.com', False),
    Case("TC-URL-BR-05", "BR", "userinfo + [IPv6] host (kills #74-#77)", "http://user@[2001:db8::1]/", True),
    Case("TC-URL-BR-06", "BR", "userinfo + [IPv6]:port", "http://user@[2001:db8::1]:8080/", True),
]

# Remaining mutation-driven cases.
MUTATION_CASES = [
    Case("TC-URL-MUT-01", "MUT", "illegal path + valid query (kills `&=`->`=` #86 #87)", "http://example.com/a<b?x=1", False),
    Case("TC-URL-MUT-02", "MUT", "illegal path + valid fragment (kills #93)", "http://example.com/a<b#frag", False),
    Case("TC-URL-MUT-03", "MUT", "emoticon in path U+1F600", "http://example.com/\U0001F600", True),
    Case("TC-URL-MUT-04", "MUT", "pictograph in path U+1F300", "http://example.com/\U0001F300", True),
    # Second iteration (after re-running mutmut with the cases above):
    Case("TC-URL-MUT-05", "MUT", "extra ']' after IPv6 host (#67 stays equivalent: urlsplit rejects it first)", "http://[2001:db8::1]]/", False),
    Case("TC-URL-MUT-06", "MUT", "userinfo + extra ']' (#77 equivalent for the same reason)", "http://user@[2001:db8::1]]/", False),
    Case("TC-URL-MUT-07", "MUT", "userinfo + [IPv6]:65535, port is no hex group (kills #71 #73)",
         "http://user@[2001:db8::1]:65535/", True),
]


@params(EP_CASES + BVA_CASES + OPTION_CASES + AUTH_CASES + MUTATION_CASES)
def test_url(case):
    check(url, case)


SCHEME_CASES = [
    Case(f"TC-URL-SCH-{i:02d}", "EP", f"V9 supported scheme '{s}'", f"{s}://example.com", True)
    for i, s in enumerate(SCHEMES, start=1)
]


@params(SCHEME_CASES)
def test_url_schemes(case):
    """Kills the 9 surviving mutants that misspell an entry of the scheme set (#18-#28)."""
    check(url, case)


# Found by mutation analysis: mutants #38-#42 return False for a password containing '"',
# and #40 returns True for a percent-encoded user name - in both cases the MUTANT agrees
# with RFC 3986 and the original code does not.
INCIDENTS = [
    Incident(
        "INC-13",
        Case("TC-URL-INC-13", "EP", "'\"' in password (forbidden in userinfo)", 'http://user:p"w@example.com', False),
        oracle="RFC 3986 3.2.1: userinfo = *( unreserved / pct-encoded / sub-delims / ':' ); '\"', '{', '<' are not allowed",
        actual="returns True - the user-name regex accepts almost every ASCII character",
    ),
    Incident(
        "INC-14",
        Case("TC-URL-INC-14", "EP", "percent-encoded user name with two ':'", "http://us%22er:a:b@example.com", True),
        oracle="RFC 3986 2.1: pct-encoded octets are allowed in userinfo; the same user name with one ':' is accepted",
        actual="returns ValidationError - with two ':' the value is percent-decoded before the regex check",
    ),
]


@incident_params(INCIDENTS)
def test_url_incidents(incident):
    check(url, incident.case)
