#!/usr/bin/env python3
"""OPLA scenario execution adapter: simulation only."""

import argparse
import importlib.util
import json
import os
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "bin/opla-scenario.py"

spec = importlib.util.spec_from_file_location("opla_scenario", ENGINE)
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)

ALLOWED_KINDS = frozenset({
    "xdp-observe",
    "syn-scan",
    "http-probe",
})


def execute_plan(plan, handler):
    """Dispatch validated stages; stop on the first failure."""
    if plan.get("execution_enabled") is not False:
        raise ValueError("unexpected execution state")

    results = []
    for stage in plan["experiments"]:
        kind = stage["kind"]

        if kind not in ALLOWED_KINDS:
            raise ValueError(f"unsupported stage: {kind}")

        try:
            details = handler(stage)
            results.append({
                "id": stage["id"],
                "kind": kind,
                "status": "simulated",
                "details": details,
            })
        except Exception as exc:
            results.append({
                "id": stage["id"],
                "kind": kind,
                "status": "failed",
                "error": str(exc),
            })
            break

    return {
        "schema_version": 1,
        "run_id": uuid.uuid4().hex,
        "scenario": plan["scenario"],
        "mode": "simulation",
        "actual_execution": False,
        "telemetry_collected": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": (
            "simulation_completed"
            if len(results) == len(plan["experiments"])
            and all(r["status"] == "simulated" for r in results)
            else "simulation_failed"
        ),
        "steps": results,
    }


def simulate_stage(stage):
    return {
        "dispatch_validated": True,
        "target": stage.get("target"),
        "source": stage.get("source"),
        "note": "No VM, traffic, eBPF or Suricata action performed",
    }


def save_report(report, directory):
    directory = Path(directory)
    if directory.is_symlink():
        raise ValueError("report directory symlink forbidden")
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not directory.is_dir() or directory.is_symlink():
        raise ValueError("report directory must be a regular directory")
    directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    temporary = None
    try:
        os.fchmod(directory_fd, 0o700)
        target_name = f"{report['run_id']}.json"
        try:
            os.stat(target_name, dir_fd=directory_fd)
        except FileNotFoundError:
            pass
        else:
            raise FileExistsError("report identifier collision")

        temporary = f".report-{uuid.uuid4().hex}.tmp"
        descriptor = os.open(
            temporary,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=directory_fd,
        )
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())

        os.replace(temporary, target_name,
                   src_dir_fd=directory_fd, dst_dir_fd=directory_fd)
    finally:
        if temporary is not None:
            try:
                os.unlink(temporary, dir_fd=directory_fd)
            except FileNotFoundError:
                pass
        os.close(directory_fd)

    return directory / target_name


def report_directory():
    """Return the durable report directory, with an explicit CI override."""
    configured = os.environ.get("OPLA_SCENARIO_REPORT_DIR")
    if configured:
        return Path(configured).expanduser()
    return Path.home() / ".local/state/opla-scenarios"


def scenario_identifier(value):
    """Normalize an identifier or the repository's exact scenario YAML path.

    The scenario engine intentionally accepts identifiers only.  The runner's
    documented positional argument is also commonly supplied as the checked-in
    ``scenarios/<id>.yaml`` path, so accept that one trusted form without
    weakening the engine's path and identifier checks.
    """
    if re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value):
        return value
    candidate = Path(value).expanduser()
    scenarios = ENGINE.parent.parent / "scenarios"
    if candidate.is_symlink():
        raise ValueError("scenario symlink forbidden")
    absolute = candidate.absolute()
    scenarios_root = scenarios.resolve()
    try:
        relative = absolute.relative_to(scenarios_root)
    except ValueError as exc:
        raise ValueError("scenario path outside trusted directory") from exc
    current = scenarios_root
    for component in relative.parts:
        current /= component
        if current.is_symlink():
            raise ValueError("scenario path component symlink forbidden")
    try:
        resolved = absolute.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise ValueError("scenario path is unavailable") from exc
    if (resolved.parent != scenarios.resolve()
            or resolved.suffix != ".yaml"
            or re.fullmatch(r"[a-z][a-z0-9-]{0,63}", resolved.stem) is None):
        raise ValueError("invalid scenario identifier or trusted scenario path")
    return resolved.stem


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["simulate"])
    parser.add_argument("scenario")
    args = parser.parse_args()

    try:
        identifier = scenario_identifier(args.scenario)
        scenario = engine.load_scenario(identifier)
        plan = engine.validate(scenario)

        if plan["scenario"] != identifier:
            raise ValueError("scenario identifier mismatch")

        report = execute_plan(plan, simulate_stage)

        directory = report_directory()
        path = save_report(report, directory)

        print(json.dumps(report, indent=2, ensure_ascii=False))
        print(f"Report: {path}", file=sys.stderr)

        return 0 if report["status"] == "simulation_completed" else 1

    except (OSError, ValueError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
