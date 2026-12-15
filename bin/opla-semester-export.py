#!/usr/bin/env python3
"""Build the reproducible semester-work archive without secrets or heavy images."""
from __future__ import annotations

import hashlib
import json
import os
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "release-artifacts/opla-semester-work-materials.tar.gz"

INCLUDE = (
    ".gitlab-ci.yml",
    "ci/package.sh",
    "ci/live/verify-evidence.py",
    "docs/ci-cd-release-practices.md",
    "docs/practical-work-registry.md",
    "docs/evidence/live-observed-manifest-20261213.json",
    "assets/demo/observed-results.json",
    "bin/opla-zabbix-notifications-acceptance.py",
    "docs/semester-work",
    "docs/LAB_ASSIGNMENT.md",
    "docs/IMPLEMENTATION_AND_ACCEPTANCE.md",
    "docs/fos.md",
    "docs/teacher-guide.md",
    "docs/methodology.md",
    "docs/requirements-traceability.md",
    "docs/report-template.md",
    "docs/software.md",
    "docs/versions.md",
    "docs/thesis",
    "docs/figures",
    "docs/MODULE_ACCEPTANCE_MATRIX.md",
    "docs/LIVE_ACCEPTANCE_REPORT.md",
    "docs/DEMONSTRATION_RUNBOOK.md",
    "monitoring/dashboard-opla-security-lab.json",
    "xdp/xdp_ddos_protect.c",
    "xdp/Makefile",
    "security/suricata/opla.rules",
    "security/suricata/ips.rules",
    "tools/synthetic-smtp-receiver.py",
    "tests/test_xdp_scan_policy.py",
    "tests/test_defensive_status.py",
    "tests/test_existing_runtime.py",
    "tests/test_zabbix_notifications_acceptance.py",
    "reports/runtime-measurements",
    "reports/versions-host.txt",
    "release-artifacts/evidence",
)

EXCLUDED_PARTS = {
    ".env",
    "credentials",
    "password",
    "token",
    "private",
    "secret",
    "notifications-runtime.json",
}
EXCLUDED_SUFFIXES = {".pyc", ".deb", ".qcow2", ".img", ".iso", ".tar", ".tar.gz"}


def safe(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix().lower()
    if any(part in rel.split("/") for part in EXCLUDED_PARTS):
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    if not path.is_file() or path.is_symlink():
        return False
    return True


def collect() -> list[Path]:
    result: set[Path] = set()
    for entry in INCLUDE:
        path = ROOT / entry
        if path.is_dir():
            result.update(p for p in path.rglob("*") if safe(p))
        elif path.is_file() and safe(path):
            result.add(path)
    return sorted(result)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_archive(path, manifest):
    """Verify packaged bytes before replacing the previous archive."""
    records = manifest["files"]
    expected = {r["path"] for r in records} | {"MANIFEST.json", "SHA256SUMS"}
    with tarfile.open(path, "r:gz") as archive:
        names = archive.getnames()
        if len(names) != len(expected) or set(names) != expected:
            raise ValueError("unexpected archive inventory")
        if not all(m.isfile() for m in archive.getmembers()):
            raise ValueError("non-regular archive entry")
        if json.load(archive.extractfile("MANIFEST.json")) != manifest:
            raise ValueError("manifest mismatch")
        sums = "".join(f"{r['sha256']}  {r['path']}\n" for r in records)
        if archive.extractfile("SHA256SUMS").read() != sums.encode():
            raise ValueError("checksum list mismatch")
        for row in records:
            data = archive.extractfile(row["path"]).read()
            if len(data) != row["size"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
                raise ValueError("content mismatch: " + row["path"])


def main() -> int:
    files = collect()
    if not files:
        raise SystemExit("no safe semester-work files selected")
    records = [
        {"path": p.relative_to(ROOT).as_posix(), "sha256": digest(p), "size": p.stat().st_size}
        for p in files
    ]
    manifest = {
        "schema_version": 1,
        "scope": "semester-work",
        "source_commit": os.environ.get("OPLA_SOURCE_COMMIT", "working-tree"),
        "files": records,
        "secret_paths_excluded": True,
        "heavy_images_excluded": True,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="opla-semester-export-") as temp:
        temp_path = Path(temp)
        manifest_path = temp_path / "MANIFEST.json"
        sums_path = temp_path / "SHA256SUMS"
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        sums_path.write_text("".join(f"{row['sha256']}  {row['path']}\n" for row in records), encoding="utf-8")
        tmp_archive = OUT.with_suffix(".tmp.tar.gz")
        try:
            with tarfile.open(tmp_archive, "w:gz") as archive:
                for path in files:
                    archive.add(path, arcname=path.relative_to(ROOT))
                archive.add(manifest_path, arcname="MANIFEST.json")
                archive.add(sums_path, arcname="SHA256SUMS")
            verify_archive(tmp_archive, manifest)
            os.replace(tmp_archive, OUT)
        finally:
            if tmp_archive.exists():
                tmp_archive.unlink()
    print(json.dumps({"archive": str(OUT.relative_to(ROOT)), "files": len(files), "sha256": digest(OUT), **{k: manifest[k] for k in ("secret_paths_excluded", "heavy_images_excluded")}}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
