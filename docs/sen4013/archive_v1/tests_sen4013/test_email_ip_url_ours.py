"""SEN4013 - Functional tests for validators.email, validators.ipv4/ipv6 and validators.url.

Techniques: Equivalence Partitioning (EP) + Boundary Value Analysis (BVA).
"""

import pytest

from validators import ValidationError, email, ipv4, ipv6, url


def is_valid(result):
    return result is True


def is_invalid(result):
    return isinstance(result, ValidationError)


def check(result, expected_valid):
    assert is_valid(result) if expected_valid else is_invalid(result)


LABEL63 = "a" * 63
DOMAIN_253 = ".".join([LABEL63, LABEL63, LABEL63, "a" * 57]) + ".com"  # 253 chars
DOMAIN_254 = ".".join([LABEL63, LABEL63, LABEL63, "a" * 58]) + ".com"  # 254 chars, every label valid

# ===========================================================================
# email
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        # EP - valid classes
        ("EM_V1_simple", "a@example.com", {}, True),
        ("EM_V2_dots_and_plus", "first.last+tag@example.com", {}, True),
        ("EM_V3_uppercase", "A@EXAMPLE.COM", {}, True),
        ("EM_V4_extended_latin", "çağrı@example.com", {}, True),
        ("EM_V5_ipv4_literal_flag_on", "a@[1.2.3.4]", {"ipv4_address": True}, True),
        ("EM_V6_ipv6_literal_flag_on", "a@[::1]", {"ipv6_address": True}, True),
        ("EM_V7_simple_host_flag_on", "a@localhost", {"simple_host": True}, True),
        # EP - invalid classes
        ("EM_I1_empty", "", {}, False),
        ("EM_I2_no_at", "a.example.com", {}, False),
        ("EM_I3_two_at", "a@@example.com", {}, False),
        ("EM_I4_no_tld", "a@b", {}, False),
        ("EM_I5_leading_dot", ".a@example.com", {}, False),
        ("EM_I6_trailing_dot", "a.@example.com", {}, False),
        ("EM_I7_double_dot", "a..b@example.com", {}, False),
        ("EM_I8_space", "a b@example.com", {}, False),
        ("EM_I9_ip_literal_flag_off", "a@[1.2.3.4]", {}, False),
        ("EM_I10_ipv4_without_brackets", "a@1.2.3.4", {"ipv4_address": True}, False),
        ("EM_I11_ipv6_with_ipv4_flag", "a@[::1]", {"ipv4_address": True}, False),
        ("EM_I12_simple_host_flag_off", "a@localhost", {}, False),
    ],
)
def test_email_equivalence_classes(test_id, value, kwargs, expected_valid):
    check(email(value, **kwargs), expected_valid)


# BVA - local part max 64, domain max 253 (code limits)
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("EM_B1_local_63", "a" * 63 + "@example.com", True),
        ("EM_B2_local_64_max", "a" * 64 + "@example.com", True),
        ("EM_B3_local_65_above_max", "a" * 65 + "@example.com", False),
        ("EM_B4_domain_253_max", "a@" + DOMAIN_253, True),
        ("EM_B5_domain_254_above_max", "a@" + DOMAIN_254, False),
    ],
)
def test_email_length_boundaries(test_id, value, expected_valid):
    check(email(value), expected_valid)


# Specification conformance - KNOWN DEFECTS
@pytest.mark.xfail(strict=True, reason="Known defect: no total length check; RFC 5321 limits an address to 254 chars")
def test_email_D1_total_length_over_254():
    value = "a" * 64 + "@" + DOMAIN_253  # 318 characters
    assert is_invalid(email(value))


@pytest.mark.xfail(strict=True, reason="Known defect: local-part regex range U+00A0-U+00FF includes NO-BREAK SPACE")
def test_email_D2_no_break_space_in_local_part():
    assert is_invalid(email("a b@example.com"))


@pytest.mark.xfail(strict=True, reason="Known defect: local-part regex range U+00A0-U+00FF includes the multiplication sign")
def test_email_D3_multiplication_sign_in_local_part():
    assert is_invalid(email("a×b@example.com"))


@pytest.mark.xfail(strict=True, reason="Known defect: lstrip('[')/rstrip(']') removes ALL brackets, so [[1.2.3.4]] is accepted")
def test_email_D4_double_brackets():
    assert is_invalid(email("a@[[1.2.3.4]]", ipv4_address=True))


# ===========================================================================
# ipv4
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        # EP
        ("V4_V1_typical", "192.168.0.1", {}, True),
        ("V4_I1_empty", "", {}, False),
        ("V4_I2_three_octets", "1.2.3", {}, False),
        ("V4_I3_five_octets", "1.2.3.4.5", {}, False),
        ("V4_I4_leading_zero", "01.2.3.4", {}, False),
        ("V4_I5_negative_octet", "1.2.3.-1", {}, False),
        ("V4_I6_letters", "a.b.c.d", {}, False),
        ("V4_I7_arabic_indic_digits", "١.٢.٣.٤", {}, False),
        # BVA - octet range 0-255
        ("V4_B1_all_zero_min", "0.0.0.0", {}, True),
        ("V4_B2_all_255_max", "255.255.255.255", {}, True),
        ("V4_B3_octet_256", "256.0.0.1", {}, False),
        ("V4_B4_last_octet_256", "1.2.3.256", {}, False),
        # BVA - CIDR prefix 0-32
        ("V4_B5_prefix_0", "1.2.3.4/0", {"cidr": True}, True),
        ("V4_B6_prefix_32", "1.2.3.4/32", {"cidr": True}, True),
        ("V4_B7_prefix_33", "1.2.3.4/33", {"cidr": True}, False),
        # EP - CIDR flags
        ("V4_V2_cidr_network", "1.2.3.0/24", {"cidr": True}, True),
        ("V4_I8_strict_cidr_without_prefix", "1.2.3.4", {"cidr": True, "strict": True}, False),
        ("V4_I9_host_bits_set_host_bit_false", "1.2.3.4/24", {"cidr": True, "host_bit": False}, False),
        ("V4_I10_cidr_disabled", "1.2.3.0/24", {"cidr": False}, False),
    ],
)
def test_ipv4(test_id, value, kwargs, expected_valid):
    check(ipv4(value, **kwargs), expected_valid)


# BVA - private range 172.16.0.0 - 172.31.255.255 and 192.168.x.x edges
@pytest.mark.parametrize(
    ("test_id", "value", "is_private"),
    [
        ("PR_B1_172_15_255_255", "172.15.255.255", False),
        ("PR_B2_172_16_0_0", "172.16.0.0", True),
        ("PR_B3_172_31_255_255", "172.31.255.255", True),
        ("PR_B4_172_32_0_0", "172.32.0.0", False),
        ("PR_B5_192_167_255_255", "192.167.255.255", False),
        ("PR_B6_192_168_0_0", "192.168.0.0", True),
        ("PR_B7_192_169_0_0", "192.169.0.0", False),
        ("PR_B8_9_255_255_255", "9.255.255.255", False),
        ("PR_B9_10_0_0_0", "10.0.0.0", True),
        ("PR_B10_11_0_0_0", "11.0.0.0", False),
        ("PR_V1_loopback", "127.0.0.1", True),
        ("PR_V2_link_local", "169.254.1.1", True),
    ],
)
def test_ipv4_private_boundaries(test_id, value, is_private):
    check(ipv4(value, private=True), is_private)
    check(ipv4(value, private=False), not is_private)


@pytest.mark.xfail(strict=True, reason="Known defect: the CIDR error message is raised and then swallowed by the function's own except block")
def test_ipv4_D1_strict_error_reason_lost():
    result = ipv4("1.2.3.4", cidr=True, strict=True)
    assert is_invalid(result)
    assert result.reason == "IPv4 address was expected in CIDR notation"


# ===========================================================================
# ipv6
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        ("V6_V1_loopback", "::1", {}, True),
        ("V6_V2_documentation", "2001:db8::1", {}, True),
        ("V6_V3_ipv4_mapped", "::ffff:1.2.3.4", {}, True),
        ("V6_V4_zone_id", "fe80::1%eth0", {}, True),
        ("V6_I1_empty", "", {}, False),
        ("V6_I2_invalid_hex", "2001:db8::g", {}, False),
        ("V6_B1_8_groups_max", "1:2:3:4:5:6:7:8", {}, True),
        ("V6_B2_9_groups", "1:2:3:4:5:6:7:8:9", {}, False),
        ("V6_B3_prefix_128", "2001:db8::/128", {"cidr": True}, True),
        ("V6_B4_prefix_129", "2001:db8::/129", {"cidr": True}, False),
        ("V6_I3_strict_without_prefix", "2001:db8::1", {"cidr": True, "strict": True}, False),
    ],
)
def test_ipv6(test_id, value, kwargs, expected_valid):
    check(ipv6(value, **kwargs), expected_valid)


@pytest.mark.xfail(strict=True, reason="Known defect: the CIDR error message is raised and then swallowed by the function's own except block")
def test_ipv6_D1_strict_error_reason_lost():
    result = ipv6("2001:db8::1", cidr=True, strict=True)
    assert is_invalid(result)
    assert result.reason == "IPv6 address was expected in CIDR notation"


# ===========================================================================
# url (EP only - the module is large; focus on main input classes and port BVA)
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "expected_valid"),
    [
        ("UR_V1_https", "https://example.com", True),
        ("UR_V2_path_query_fragment", "http://example.com/path?q=1#frag", True),
        ("UR_V3_ftp", "ftp://example.com", True),
        ("UR_V4_auth", "https://user:pass@example.com", True),
        ("UR_V5_ipv4_host", "https://192.168.0.1", True),
        ("UR_V6_ipv6_host_with_port", "https://[::1]:80", True),
        ("UR_V7_punycode", "https://xn--80ak6aa92e.com", True),
        ("UR_V8_unicode_host", "https://ünicode.com", True),
        ("UR_V9_empty_userinfo", "https://@example.com", True),  # RFC 3986: userinfo may be empty
        ("UR_I1_empty", "", False),
        ("UR_I2_no_scheme", "example.com", False),
        ("UR_I3_no_host", "https://", False),
        ("UR_I4_space_in_host", "https://exa mple.com", False),
        ("UR_I5_javascript_scheme", "javascript:alert(1)", False),
        ("UR_I6_simple_host_default", "https://localhost", False),
        # BVA - port 0-65535
        ("UR_B1_port_1", "https://example.com:1", True),
        ("UR_B2_port_65535", "https://example.com:65535", True),
        ("UR_B3_port_65536", "https://example.com:65536", False),
    ],
)
def test_url(test_id, value, expected_valid):
    check(url(value), expected_valid)


# ===========================================================================
# ITERATION 2 - tests added after mutation analysis (surviving mutants)
# ===========================================================================
@pytest.mark.parametrize(
    ("test_id", "value", "kwargs", "expected_valid"),
    [
        # default flags must stay False (killed: rfc_1034/rfc_2782 default -> True)
        ("EM_M1_trailing_dot_domain_default", "a@example.com.", {}, False),
        ("EM_M2_underscore_label_default", "a@_srv.example.com", {}, False),
        # both brackets are required (killed: startswith(...) and -> or)
        ("EM_M3_missing_closing_bracket", "a@[1.2.3.4", {"ipv4_address": True}, False),
        ("EM_M4_missing_opening_bracket", "a@1.2.3.4]", {"ipv4_address": True}, False),
        # a port is not allowed in an e-mail domain (killed: may_have_port False -> True)
        ("EM_M5_port_in_domain", "a@example.com:25", {}, False),
        # quoted-string local part (killed: mutants in the quoted-string regex)
        ("EM_M6_quoted_local_part", '"a.b"@example.com', {}, True),
        # IPv4 domain without brackets must be rejected by default (killed: skip_ipv4_addr -> None / removed)
        ("EM_M7_bare_ipv4_domain_default", "a@1.2.3.4", {}, False),
        # quoted-pair accepted by the current regex (backslash + dot)
        ("EM_M8_quoted_pair_dot", '"a\\.b"@example.com', {}, True),
    ],
)
def test_email_iteration2(test_id, value, kwargs, expected_valid):
    check(email(value, **kwargs), expected_valid)


@pytest.mark.parametrize(
    ("test_id", "func", "value", "kwargs", "expected_valid"),
    [
        # default cidr=True must accept CIDR notation (killed: default cidr -> False)
        ("IP_M1_ipv4_cidr_by_default", ipv4, "1.2.3.0/24", {}, True),
        ("IP_M2_ipv6_cidr_by_default", ipv6, "2001:db8::/32", {}, True),
        # strict mode WITH a prefix must pass (killed: count("/") != 1 -> != 2, count(None))
        ("IP_M3_ipv4_strict_with_prefix", ipv4, "1.2.3.0/24", {"cidr": True, "strict": True}, True),
        ("IP_M4_ipv6_strict_with_prefix", ipv6, "2001:db8::/32", {"cidr": True, "strict": True}, True),
        # private filter on the NON-CIDR path (killed: `and` -> `or`, argument -> None)
        ("IP_M5_public_cidr_off_private_true", ipv4, "8.8.8.8", {"cidr": False, "private": True}, False),
        ("IP_M6_private_cidr_off_private_true", ipv4, "10.0.0.1", {"cidr": False, "private": True}, True),
        ("IP_M7_private_cidr_off_private_false", ipv4, "10.0.0.1", {"cidr": False, "private": False}, False),
        # host bits (killed: host_bit default -> False, strict argument removed/inverted)
        ("IP_M8_ipv6_host_bits_default", ipv6, "2001:db8::1/64", {}, True),
        ("IP_M9_ipv6_host_bits_host_bit_false", ipv6, "2001:db8::1/64", {"host_bit": False}, False),
        # special ranges treated as "private" by the library (killed: string mutants in _check_private_ip)
        ("IP_M10_0_0_0_0", ipv4, "0.0.0.0", {"private": True}, True),
        ("IP_M11_223_255_255_255", ipv4, "223.255.255.255", {"private": True}, False),
        ("IP_M12_224_0_0_0", ipv4, "224.0.0.0", {"private": True}, True),
        ("IP_M13_255_255_255_255", ipv4, "255.255.255.255", {"private": True}, True),
    ],
)
def test_ip_iteration2(test_id, func, value, kwargs, expected_valid):
    check(func(value, **kwargs), expected_valid)


# Specification conformance (RFC 5322 quoted-string) - KNOWN DEFECTS found in iteration 2
@pytest.mark.xfail(strict=True, reason="Known defect: regex \\\\[\\011.] treats '.' as a literal dot, so quoted-pair only allows \\. and backslash-TAB")
def test_email_D5_quoted_pair_escaped_quote():
    assert is_valid(email('"a\\"b"@example.com'))


@pytest.mark.xfail(strict=True, reason="Known defect: space (allowed WSP in RFC 5322 quoted-string) is rejected")
def test_email_D6_space_in_quoted_string():
    assert is_valid(email('"a b"@example.com'))
