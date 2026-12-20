#!/usr/bin/env bash
set -euo pipefail

repo=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
cd "$repo"
test "$(id -u)" -ne 0
command -v python3 >/dev/null
command -v make >/dev/null

make check
make vm-check
python3 -m py_compile deploy/three-vm/run.py deploy/three-vm/verify.py deploy/vms.py

latest=$(find release-artifacts -mindepth 2 -maxdepth 2 -type f -name 'acceptance.json' -print 2>/dev/null | sort | tail -1)
test -n "$latest" && test -s "$latest"
python3 - "$latest" <<'PY'
import json, sys
p=json.load(open(sys.argv[1]))
assert p["full_live"] == "PASS"
assert len(p["gates"]) == 11
assert all(g["status"] == "PASS" for g in p["gates"])
print("SUBMISSION_EVIDENCE PASS", sys.argv[1])
PY

test -f README.md
test -f docs/GUIDE.md
test -f LICENSE
printf 'SUBMISSION_CHECK PASS\n'
