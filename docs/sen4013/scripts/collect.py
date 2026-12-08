"""Collect test cases, incidents and measured results for the report generator."""

import importlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = ROOT / "validators"
RES = ROOT / "results"
sys.path.insert(0, str(REPO / "tests"))
sys.path.insert(0, str(REPO / "src"))

from sen4013.helpers import Case, Incident  # noqa: E402

MODULES = [
    # (share, module file stem, display name)
    ("A", "iban", "iban"),
    ("A", "card", "card"),
    ("A", "uuid", "uuid"),
    ("B", "cron", "cron"),
    ("B", "between", "between"),
    ("B", "length", "length"),
    ("C", "email", "email"),
    ("C", "ip_address", "ip_address"),
    ("C", "url", "url"),
]


def load_cases():
    """Return {module: {"cases": [Case], "incidents": [Incident]}} from tests/sen4013."""
    out = {}
    for _, mod, _ in MODULES:
        m = importlib.import_module(f"sen4013.test_{mod}_ours")
        cases, incidents, seen = [], [], set()
        for name, value in vars(m).items():
            if not isinstance(value, list) or name.startswith("_"):
                continue
            for item in value:
                c = None
                if isinstance(item, Case):
                    c = item
                elif isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], Case):
                    c = item[1]
                elif isinstance(item, Incident):
                    incidents.append(item)
                if c is not None and c.id not in seen:
                    seen.add(c.id)
                    cases.append(c)
        out[mod] = {"cases": cases, "incidents": incidents}
    return out


def junit_results(path):
    """Map test-case id -> 'passed' | 'xfailed' | 'failed' from a pytest JUnit XML file."""
    res = {}
    for tc in ET.parse(path).getroot().iter("testcase"):
        name = tc.get("name", "")
        cid = name[name.find("[") + 1 : -1] if "[" in name else name
        if tc.find("failure") is not None or tc.find("error") is not None:
            res[cid] = "failed"
        elif tc.find("skipped") is not None:
            res[cid] = "xfailed"
        else:
            res[cid] = "passed"
    return res


def summaries():
    cov = json.loads((RES / "coverage_summary.json").read_text())
    mut_before = json.loads((RES / "before" / "mutmut2" / "summary.json").read_text())
    mut_after = json.loads((RES / "after" / "mutmut2" / "summary.json").read_text())
    mm3 = json.loads((RES / "before" / "mutmut3" / "mutation_summary.json").read_text())
    return cov, mut_before, mut_after, mm3


def junit_totals(path):
    root = ET.parse(path).getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    return {k: int(suite.get(k, 0)) for k in ("tests", "failures", "errors", "skipped")}
