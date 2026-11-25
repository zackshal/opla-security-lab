#!/usr/bin/env python3
"""Read-only XDP/Suricata status receipt for the existing runtime.

No BPF load/attach and no Suricata start/stop are performed here.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(args, timeout=3):
    try:
        p = subprocess.run(args, text=True, capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"status": "UNAVAILABLE", "command": args, "reason": type(exc).__name__}
    return {"status": "PASS" if p.returncode == 0 else "BLOCKED", "command": args,
            "rc": p.returncode, "stdout": p.stdout[-2000:], "stderr": p.stderr[-1000:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default="release-artifacts/evidence/defensive-status.json")
    args = ap.parse_args()
    receipt = {"timestamp": int(time.time()), "scope": "read-only component status",
               "network_changes": False, "ens1_touched": False}

    bpftool = shutil.which("bpftool")
    if bpftool:
        receipt["xdp"] = command([bpftool, "feature", "probe", "kernel"])
        receipt["xdp"]["attach_or_load"] = "NOT_PERFORMED"
    else:
        receipt["xdp"] = {"status": "UNAVAILABLE", "reason": "bpftool not installed",
                           "attach_or_load": "NOT_PERFORMED"}

    source = ROOT / "xdp/xdp_ddos_protect.c"
    receipt["xdp"]["source"] = str(source.relative_to(ROOT))
    receipt["xdp"]["source_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()

    rules = ROOT / "security/suricata/opla.rules"
    rules_text = rules.read_text()
    receipt["suricata"] = {
        "status": "PASS" if rules_text.strip() else "BLOCKED",
        "ruleset": str(rules.relative_to(ROOT)),
        "ruleset_sha256": hashlib.sha256(rules.read_bytes()).hexdigest(),
        "rule_count": sum(1 for line in rules_text.splitlines() if line.strip() and not line.lstrip().startswith("#")),
        "config_test": "NOT_PERFORMED",
        "service_mutation": "NOT_PERFORMED",
    }
    suricata = shutil.which("suricata")
    if suricata:
        receipt["suricata"]["binary"] = command([suricata, "--build-info"])
        config = Path("/etc/suricata/suricata.yaml")
        if config.is_file():
            with tempfile.TemporaryDirectory(prefix="opla-suricata-check-") as log_dir:
                receipt["suricata"]["config_test"] = command(
                    [suricata, "-T", "-c", str(config), "-S", str(rules),
                     "--set", f"default-log-dir={log_dir}"], timeout=15)
        else:
            receipt["suricata"]["config_test"] = {"status": "UNAVAILABLE", "reason": "config not found"}
    else:
        receipt["suricata"]["binary"] = {"status": "UNAVAILABLE", "reason": "suricata not installed"}

    out = ROOT / args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
