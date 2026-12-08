#!/usr/bin/env bash
# SEN4013 - run our V&V work locally.
#   ./docs/sen4013/run_sen4013.sh                  -> our tests + coverage reports (opens them in the browser)
#   ./docs/sen4013/run_sen4013.sh mutation <name>  -> mutation testing, <name> = iban | card | cron | between_length | email_ip
set -e
cd "$(dirname "$0")/../.."
[ -f venv/bin/activate ] && source venv/bin/activate
SCOPE="--cov=validators.iban --cov=validators.card --cov=validators.cron --cov=validators.between --cov=validators.length --cov=validators.email --cov=validators.ip_address --cov=validators.url"

if [ "$1" != "mutation" ]; then
  echo "=== 1) Our tests (tests/sen4013) + branch coverage of the tested modules ==="
  pytest tests/sen4013 -q $SCOPE --cov-branch --cov-report=term --cov-report=html:htmlcov/ours
  echo
  echo "=== 2) Whole library: original tests + our tests ==="
  pytest -q --cov=validators --cov-branch --cov-report=term:skip-covered --cov-report=html:htmlcov/all | tail -4
  echo
  echo "HTML reports: htmlcov/ours/index.html and htmlcov/all/index.html"
  command -v open >/dev/null && open htmlcov/ours/index.html
  exit 0
fi

case "$2" in
  iban)           FILES="iban.py:iban";                                   TESTS="tests/sen4013/test_iban_ours.py" ;;
  card)           FILES="card.py:card_number,visa,mastercard,amex";       TESTS="tests/sen4013/test_card_ours.py" ;;
  cron)           FILES="cron.py:cron";                                   TESTS="tests/sen4013/test_cron_ours.py" ;;
  between_length) FILES="between.py:between length.py:length";            TESTS="tests/sen4013/test_between_length_ours.py" ;;
  email_ip)       FILES="email.py:email ip_address.py:ipv4,ipv6";          TESTS="tests/sen4013/test_email_ip_url_ours.py" ;;
  *) echo "usage: $0 mutation iban|card|cron|between_length|email_ip"; exit 1 ;;
esac

restore() { git checkout -q src/validators pyproject.toml; rm -rf mutants; }
trap restore EXIT

# 1) temporary PEP 318 rewrite so mutmut also mutates the decorated validator functions
python - "$FILES" "$TESTS" << 'PY'
import sys
files, tests = sys.argv[1].split(), sys.argv[2]
only = []
for spec in files:
    fname, names = spec.split(":")
    path = "src/validators/" + fname
    only.append(path)
    s = open(path).read()
    for n in names.split(","):
        s = s.replace("@validator\ndef %s(" % n, "def %s(" % n)
    s = s.rstrip("\n") + "\n\n\n" + "".join("%s = validator(%s)\n" % (n, n) for n in names.split(","))
    open(path, "w").write(s)
p = "pyproject.toml"; s = open(p).read()
s = s[: s.index("[tool.mutmut]")] if "[tool.mutmut]" in s else s
s = s.rstrip("\n") + '\n\n[tool.mutmut]\nsource_paths = ["src/validators/"]\nonly_mutate = %s\npytest_add_cli_args_test_selection = ["%s"]\n' % (str(only).replace("'", '"'), tests)
open(p, "w").write(s)
PY

# 2) run mutmut and list the surviving mutants
rm -rf mutants
mutmut run
echo
echo "=== Surviving mutants (empty = all killed) ==="
mutmut results
echo "(show one with: mutmut show <name>  - run it before this script exits is not needed; names are listed above)"
# 3) the trap restores the original source files and pyproject.toml
