#!/usr/bin/env python3
"""Read-only local health summary; never starts services or changes state."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(*args):
    try:
        result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True,
                                timeout=5, check=False)
        return {"exit_code": result.returncode, "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip()}
    except (OSError, subprocess.SubprocessError) as exc:
        return {"exit_code": None, "stdout": "", "stderr": f"{type(exc).__name__}: {exc}"}


def latest_collector_event():
    candidates = [
        Path.home() / ".local/state/opla/monitoring/runtime",
        Path("/var/log/opla/events.jsonl"),
    ]
    files = []
    for candidate in candidates:
        if candidate.is_file():
            files.append(candidate)
        elif candidate.is_dir():
            files.extend(candidate.glob("*/events.jsonl"))
    if not files:
        return {"status": "NOT TESTED", "reason": "collector journal not found"}
    path = max(files, key=lambda p: p.stat().st_mtime_ns)
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        event = json.loads(lines[-1]) if lines else None
        age = time.time() - path.stat().st_mtime
        return {"status": "PASS" if event and age >= 0 else "FAIL",
                "path": str(path), "age_seconds": max(0, round(age, 3)),
                "event": event}
    except (OSError, ValueError, UnicodeError) as exc:
        return {"status": "FAIL", "path": str(path), "reason": str(exc)}


def health():
    git = command("git", "rev-parse", "HEAD")
    status = command("git", "status", "--porcelain")
    return {
        "schema_version": 1,
        "scope": "read-only local health; live services and ens1 are not modified",
        "repository": {"commit": git["stdout"], "dirty": bool(status["stdout"])},
        "components": {
            "collector": latest_collector_event(),
            "zabbix_http": {"status": "NOT TESTED", "url": "http://127.0.0.1:8080/"},
            "xdp": {"status": "reported by collector; no attach performed"},
            "suricata": {"status": "reported by collector; no service change performed"},
            "nginx": {"status": "reported by collector; no listener change performed"},
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--status", action="store_true", help="same read-only report")
    args = parser.parse_args()
    print(json.dumps(health(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
