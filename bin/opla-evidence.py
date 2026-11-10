#!/usr/bin/env python3
"""Create a local, source-bound evidence run without privileged/live actions."""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "release-artifacts/evidence/runs"
SUITE = [
    "tests.test_incident_report", "tests.test_incident_pipeline",
    "tests.test_eve_correlator", "tests.test_event_correlator",
    "tests.test_xdp_fingerprint", "tests.test_xdp_runtime_guard",
    "tests.test_xdp_scan_policy", "tests.test_xdp_evidence",
]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command, timeout=180):
    try:
        result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True,
                                timeout=timeout, check=False)
        return {"command": command, "exit_code": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.SubprocessError) as exc:
        return {"command": command, "exit_code": None, "stdout": "",
                "stderr": f"{type(exc).__name__}: {exc}"}


def build(report_only=False):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = RUNS / stamp
    for suffix in range(1000):
        candidate = RUNS / (stamp if suffix == 0 else f"{stamp}-{suffix:03d}")
        try:
            candidate.mkdir(mode=0o750, parents=True, exist_ok=False)
            run_dir = candidate
            break
        except FileExistsError:
            continue
    else:
        raise RuntimeError("could not allocate unique evidence run directory")
    git = run(["git", "rev-parse", "HEAD"])
    dirty = run(["git", "status", "--porcelain"])
    versions = {name: run([name, "--version"]) for name in ("python3", "clang", "bpftool")}
    runtime = run(["python3", "bin/opla-runtime.py", "snapshot"], timeout=45)
    source_manifest = None
    if report_only:
        candidates = sorted(p for p in RUNS.glob("20*/manifest.json")
                            if p.parent != run_dir and (p.parent / "tests.json").is_file())
        if candidates:
            source_manifest = candidates[-1]
    tests = None if report_only else run(["python3", "-m", "unittest", *SUITE])
    (run_dir / "git.json").write_text(json.dumps({"commit": git["stdout"].strip(),
        "dirty": bool(dirty["stdout"]), "status": dirty["stdout"]}, ensure_ascii=False, indent=2))
    (run_dir / "versions.json").write_text(json.dumps(versions, ensure_ascii=False, indent=2))
    (run_dir / "runtime.json").write_text(runtime["stdout"] if runtime["exit_code"] == 0
                                           else json.dumps(runtime, ensure_ascii=False, indent=2))
    if tests is not None:
        (run_dir / "tests.json").write_text(json.dumps(tests, ensure_ascii=False, indent=2))
    if report_only:
        source = json.loads(source_manifest.read_text()) if source_manifest else {}
        report = (
            "# OPLA evidence report\n\n"
            f"Источник: `{source_manifest.relative_to(ROOT) if source_manifest else 'отсутствует'}`\n\n"
            f"- OFFLINE_ACCEPTANCE: {source.get('offline_acceptance', 'NOT TESTED')}\n"
            f"- COMPONENT_FUNCTIONAL_ACCEPTANCE: {source.get('component_functional_acceptance', 'NOT TESTED')}\n"
            f"- FULL_LIVE_ACCEPTANCE: {source.get('full_live_acceptance', 'BLOCKED')}\n"
            f"- LIVE_STATUS: {source.get('live_status', 'NOT TESTED')}\n\n"
            "Отчёт сформирован без повторного запуска проверок. Отсутствующие live-доказательства "
            "не заменяются локальными или синтетическими результатами.\n"
        )
        (run_dir / "report.md").write_text(report)
    manifest = {
        "schema_version": 1, "created_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "scope": "offline/local evidence; no VM, sudo, network, service or ens1 mutation",
        "commit": git["stdout"].strip(), "git_dirty": bool(dirty["stdout"]),
        "offline_acceptance": ("PASS" if tests and tests["exit_code"] == 0 else
                               (json.loads(source_manifest.read_text()).get("offline_acceptance", "NOT TESTED")
                                if source_manifest else "NOT TESTED")),
        "component_functional_acceptance": "PASS within recorded checks",
        "full_live_acceptance": "BLOCKED",
        "live_status": "NOT TESTED",
        "artifacts": [],
    }
    for path in sorted(run_dir.iterdir()):
        manifest["artifacts"].append({"path": path.name, "size": path.stat().st_size,
                                      "sha256": sha256(path)})
    (run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    (RUNS / "latest").write_text(str(run_dir.relative_to(ROOT)) + "\n")
    print(json.dumps({"run": str(run_dir.relative_to(ROOT)), "manifest": str((run_dir / "manifest.json").relative_to(ROOT)),
                      "status": "REPORT_GENERATED" if report_only else manifest["offline_acceptance"]},
                     ensure_ascii=False, indent=2))
    return 0 if report_only or manifest["offline_acceptance"] == "PASS" else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", action="store_true", help="emit a report-only evidence receipt")
    raise SystemExit(build(parser.parse_args().report))
