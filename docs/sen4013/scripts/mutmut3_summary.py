"""Summarise `mutmut results --all true` per module and dump surviving mutant diffs.

Usage (from the validators/ repo root, venv active):
    python ../scripts/mutation_summary.py ../results/<phase>
"""
import collections, json, subprocess, sys
from pathlib import Path

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
lines = subprocess.run(["mutmut", "results", "--all", "true"], capture_output=True, text=True).stdout.splitlines()
stats = collections.defaultdict(collections.Counter)
survivors = []
for line in lines:
    name, _, status = line.strip().rpartition(": ")
    if not name:
        continue
    module = name.split(".")[1]
    stats[module][status] += 1
    if status == "survived":
        survivors.append(name)

rows = []
for module in sorted(stats):
    c = stats[module]
    total = sum(c.values())
    killed = c["killed"] + c["timeout"]
    rows.append({"module": module, "total": total, "killed": killed, "survived": c["survived"],
                 "score": round(100 * killed / total, 1)})
tot = {k: sum(r[k] for r in rows) for k in ("total", "killed", "survived")}
tot["score"] = round(100 * tot["killed"] / tot["total"], 1)
rows.append({"module": "TOTAL", **tot})
(out / "mutation_summary.json").write_text(json.dumps(rows, indent=2))
with open(out / "survivors.txt", "w") as fh:
    for name in survivors:
        diff = subprocess.run(["mutmut", "show", name], capture_output=True, text=True).stdout
        fh.write(f"### {name}\n{diff}\n")
print(f"{'module':12} {'total':>6} {'killed':>7} {'survived':>9} {'score':>7}")
for r in rows:
    print(f"{r['module']:12} {r['total']:>6} {r['killed']:>7} {r['survived']:>9} {r['score']:>6}%")
