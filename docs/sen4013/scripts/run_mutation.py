"""Run mutmut 2.5.1 module by module and summarise the results.

Why mutmut 2.5.1 and not 3.x: mutmut 3 skips every decorated function, and every
public validator in this library is wrapped in @validator, so mutmut 3 never mutates
card_number(), between(), length(), email(), ipv4() ... (see report, section 6.1).

Usage (from the repository root, in an environment that has mutmut 2.5.1):
    python docs/sen4013/scripts/run_mutation.py before   # project's own tests only
    python docs/sen4013/scripts/run_mutation.py after    # project tests + tests/sen4013
Results are written next to this script's folder, in ../results/<phase>/mutmut2/.
"""
import json, os, re, subprocess, sys
from pathlib import Path

PHASE = sys.argv[1]
ONLY = sys.argv[2:]  # optional subset of modules
OUT = Path(__file__).resolve().parent.parent / "results" / PHASE / "mutmut2"
OUT.mkdir(parents=True, exist_ok=True)
BIN = Path(sys.executable).parent

MODULES = {  # module -> the project's own test file(s)
    "iban": ["tests/test_iban.py"],
    "card": ["tests/test_card.py"],
    "cron": ["tests/test_cron.py"],
    "between": ["tests/test_between.py"],
    "length": ["tests/test_length.py"],
    "email": ["tests/test_email.py"],
    "ip_address": ["tests/test_ip_address.py"],
    "url": ["tests/test_url.py"],
    "uuid": ["tests/test_uuid.py"],
}

def mutmut(*args):
    return subprocess.run([str(BIN / "mutmut"), *args], capture_output=True, text=True)

rows = []
for module, tests in MODULES.items():
    if ONLY and module not in ONLY:
        continue
    if PHASE != "before":
        ours = f"tests/sen4013/test_{module}_ours.py"
        if os.path.exists(ours):
            tests = tests + [ours]
    if os.path.exists(".mutmut-cache"):
        os.remove(".mutmut-cache")
    runner = f"{BIN / 'python'} -m pytest -x -q -p no:cacheprovider -p no:randomly " + " ".join(tests)
    mutmut("run", "--paths-to-mutate", f"src/validators/{module}.py", "--runner", runner)
    ids = {}
    for status in ("killed", "survived", "timeout", "suspicious", "skipped"):
        res = mutmut("result-ids", status).stdout.split()
        ids[status] = [int(x) for x in res if x.isdigit()]
    total = sum(len(v) for v in ids.values())
    killed = len(ids["killed"]) + len(ids["timeout"])
    score = round(100 * killed / total, 1) if total else 0.0
    rows.append({"module": module, "tests": tests, "total": total, "killed": killed,
                 "survived": len(ids["survived"]), "suspicious": len(ids["suspicious"]), "score": score})
    with open(OUT / f"survivors_{module}.txt", "w") as fh:
        for i in ids["survived"]:
            fh.write(f"### mutant {i}\n{mutmut('show', str(i)).stdout}\n")
    print(f"{module:11} total {total:4}  killed {killed:4}  survived {len(ids['survived']):3}  score {score:5}%", flush=True)

summary_file = OUT / "summary.json"
old = json.loads(summary_file.read_text()) if summary_file.exists() and ONLY else []
merged = {r["module"]: r for r in old if r["module"] != "TOTAL"}
merged.update({r["module"]: r for r in rows})
rows = [merged[m] for m in MODULES if m in merged]
tot = {k: sum(r[k] for r in rows) for k in ("total", "killed", "survived")}
tot["score"] = round(100 * tot["killed"] / tot["total"], 1)
rows.append({"module": "TOTAL", **tot})
summary_file.write_text(json.dumps(rows, indent=2))
print("TOTAL", tot)
if os.path.exists(".mutmut-cache"):
    os.remove(".mutmut-cache")
