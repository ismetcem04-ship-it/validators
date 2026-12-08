"""SEN4013 - Share C - ipv4() / ipv6()  (src/validators/ip_address.py)

Specification used as test oracle (library docstrings + Python `ipaddress` semantics)
    ipv4/ipv6(value, cidr=True, strict=False, host_bit=True[, private=None])
    * cidr=True  -> '/prefix' notation is accepted;  cidr=False -> plain address only.
    * strict=True -> the '/prefix' part is mandatory.
    * host_bit=False -> an address with host bits set (e.g. 192.168.1.1/24) is rejected.
    * ipv4 private=True  -> only private / local / loopback / broadcast addresses pass;
      private=False -> only public addresses pass (ranges listed in _check_private_ip:
      10/8, 172.16/12, 192.168/16, 169.254/16, 127/8, 0.0.0.0, 224-255.x as "broadcast").

Equivalence classes
    ipv4  valid: dotted quad, CIDR network, CIDR with host bits
          invalid: octet > 255, 3 or 5 octets, leading zero, letters, empty, '/' without prefix
    ipv6  valid: compressed, full, loopback, IPv4-mapped, CIDR
          invalid: ':::', two '::', non-hex, empty

Boundary values
    octet 255 | 256, IPv4 prefix /32 | /33, IPv6 prefix /128 | /129,
    private block 172.16.0.0/12: 172.15.x | 172.16.x ... 172.31.x | 172.32.x,
    "broadcast" block: 223.x | 224.x.
"""

import pytest

from validators import ValidationError, ipv4, ipv6

from .helpers import Case, Incident, check, incident_params, params

IPV4_EP = [
    Case("TC-IP4-EP-01", "EP", "dotted quad", "192.168.0.1", True),
    Case("TC-IP4-EP-02", "EP", "CIDR network (kills cidr default mutant #14)", "1.2.3.0/24", True),
    Case("TC-IP4-EP-03", "EP", "CIDR with host bits, default host_bit=True (kills #16)", "192.168.1.1/24", True),
    Case("TC-IP4-EP-04", "EP", "octet above 255", "192.168.0.256", False),
    Case("TC-IP4-EP-05", "EP", "only three octets", "192.168.0", False),
    Case("TC-IP4-EP-06", "EP", "five octets", "1.2.3.4.5", False),
    Case("TC-IP4-EP-07", "EP", "leading zero (ambiguous octal)", "010.1.1.1", False),
    Case("TC-IP4-EP-08", "EP", "letters", "a.b.c.d", False),
    Case("TC-IP4-EP-09", "EP", "'/' without prefix", "1.2.3.4/", False),
    Case("TC-IP4-EP-10", "EP", "IPv6 given to ipv4()", "::1", False),
]

IPV4_BVA = [
    Case("TC-IP4-BVA-01", "BVA", "octet 255 (max)", "255.255.255.255", True),
    Case("TC-IP4-BVA-02", "BVA", "octet 0 (min)", "0.0.0.0", True),
    Case("TC-IP4-BVA-03", "BVA", "prefix /0 (min)", "0.0.0.0/0", True),
    Case("TC-IP4-BVA-04", "BVA", "prefix /32 (max)", "1.2.3.4/32", True),
    Case("TC-IP4-BVA-05", "BVA", "prefix /33 (max+1)", "1.2.3.4/33", False),
    Case("TC-IP4-BVA-06", "BVA", "172.15.255.255 is public", "172.15.255.255", False, {"private": True}),
    Case("TC-IP4-BVA-07", "BVA", "172.16.0.0 first private (kills regex mutant #8)", "172.16.0.0", True, {"private": True}),
    Case("TC-IP4-BVA-08", "BVA", "172.31.255.255 last private", "172.31.255.255", True, {"private": True}),
    Case("TC-IP4-BVA-09", "BVA", "172.32.0.0 is public", "172.32.0.0", False, {"private": True}),
    Case("TC-IP4-BVA-10", "BVA", "223.255.255.255 is public", "223.255.255.255", False, {"private": True}),
    Case("TC-IP4-BVA-11", "BVA", "224.0.0.1 first 'broadcast' (kills #9)", "224.0.0.1", True, {"private": True}),
]

# Options: cidr / strict / host_bit / private (branch-targeted: ip_address.py:86, :90)
IPV4_OPTIONS = [
    Case("TC-IP4-BR-01", "BR", "empty string (ip_address.py:86, kills #18)", "", False),
    Case("TC-IP4-BR-02", "BR", "strict=True without '/' (ip_address.py:90)", "1.2.3.4", False, {"strict": True}),
    Case("TC-IP4-BR-03", "BR", "strict=True with prefix", "1.2.3.0/24", True, {"strict": True}),
    Case("TC-IP4-BR-04", "BR", "cidr=False rejects prefix", "1.2.3.0/24", False, {"cidr": False}),
    Case("TC-IP4-BR-05", "BR", "cidr=False plain address", "1.2.3.4", True, {"cidr": False}),
    Case("TC-IP4-BR-06", "BR", "host_bit=False, host bits set", "192.168.1.1/24", False, {"host_bit": False}),
    Case("TC-IP4-BR-07", "BR", "host_bit=False, network address", "192.168.1.0/24", True, {"host_bit": False}),
    Case("TC-IP4-BR-08", "BR", "private=True, 10.x", "10.0.0.1", True, {"private": True}),
    Case("TC-IP4-BR-09", "BR", "private=False, public 8.8.8.8", "8.8.8.8", True, {"private": False}),
    Case("TC-IP4-BR-10", "BR", "private=False, private 10.x", "10.0.0.1", False, {"private": False}),
    Case("TC-IP4-BR-11", "BR", "cidr=False, private=True, public addr (kills `and`->`or` #26)", "8.8.8.8", False,
         {"cidr": False, "private": True}),
]

IPV6_CASES = [
    Case("TC-IP6-EP-01", "EP", "compressed", "2001:db8::1", True),
    Case("TC-IP6-EP-02", "EP", "full form", "2001:0db8:0000:0000:0000:0000:0000:0001", True),
    Case("TC-IP6-EP-03", "EP", "loopback", "::1", True),
    Case("TC-IP6-EP-04", "EP", "IPv4-mapped", "::ffff:192.0.2.1", True),
    Case("TC-IP6-EP-05", "EP", "network, default cidr=True (kills #30)", "2001:db8::/32", True),
    Case("TC-IP6-EP-06", "EP", "host bits set, default host_bit=True (kills #32)", "2001:db8::1/64", True),
    Case("TC-IP6-EP-07", "EP", "':::'", ":::", False),
    Case("TC-IP6-EP-08", "EP", "two '::'", "1::2::3", False),
    Case("TC-IP6-EP-09", "EP", "non-hex group", "2001:db8::g", False),
    Case("TC-IP6-EP-10", "EP", "IPv4 given to ipv6()", "192.168.0.1", False),
    Case("TC-IP6-BVA-01", "BVA", "prefix /128 (max)", "::1/128", True),
    Case("TC-IP6-BVA-02", "BVA", "prefix /129 (max+1)", "::1/129", False),
    Case("TC-IP6-BR-01", "BR", "empty string (ip_address.py:131, kills #34)", "", False),
    Case("TC-IP6-BR-02", "BR", "strict=True without '/' (ip_address.py:135)", "2001:db8::1", False, {"strict": True}),
    Case("TC-IP6-BR-03", "BR", "cidr=False rejects prefix", "2001:db8::/32", False, {"cidr": False}),
    Case("TC-IP6-BR-04", "BR", "host_bit=False, host bits set", "2001:db8::1/64", False, {"host_bit": False}),
]


@params(IPV4_EP + IPV4_BVA + IPV4_OPTIONS)
def test_ipv4(case):
    check(ipv4, case)


@params(IPV6_CASES)
def test_ipv6(case):
    check(ipv6, case)


@pytest.mark.parametrize("func,value", [(ipv4, "1.2.3.4"), (ipv6, "2001:db8::1")], ids=["TC-IP4-MUT-01", "TC-IP6-MUT-01"])
def test_strict_reason_is_swallowed(func, value):
    """Documents why mutants #23 and #39 are EQUIVALENT (cannot be killed).

    In strict mode the code raises ValueError("IPv4 address was expected in CIDR notation"),
    but the raise sits inside `try: ... except (ValueError, ...): return False` of the same
    function, so the message never leaves ipv4()/ipv6(): the caller gets no reason at all.
    Changing the message text therefore cannot change any observable behaviour.
    """
    with pytest.raises(ValidationError) as exc:
        func(value, strict=True, r_ve=True)
    assert not hasattr(exc.value, "reason")


INCIDENTS = [
    Incident(
        "INC-12",
        Case("TC-IP4-INC-12", "ROB", "integer address with private=True", 3232235521, False, {"private": True}),
        oracle="validator contract (utils.validator): return True or ValidationError, never raise",
        actual="raises AttributeError: 'int' object has no attribute 'startswith' "
        "(without `private`, ipv4(3232235521) even returns True)",
    ),
]


@incident_params(INCIDENTS)
def test_ip_incidents(incident):
    check(ipv4, incident.case)
