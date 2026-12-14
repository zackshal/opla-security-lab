#!/usr/bin/env python3
"""Deliver the bounded runtime deployment bundle; never invoke sudo remotely."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HOST = os.environ.get("OPLA_RUNTIME_HOST", "shalashovzk@192.168.78.10")
FILES = [
    "deploy/runtime/opla-telemetry.service", "deploy/runtime/opla-nginx-8081.conf",
    "deploy/runtime/index.html", "deploy/runtime/deploy-runtime.sh",
    "monitoring/local-bridge.py", "monitoring/bridge.py",
    "monitoring/catalog.py", "xdp/collect.py",
]


def main():
    with tempfile.TemporaryDirectory(prefix="opla-runtime-stage-") as temp:
        stage = Path(temp) / "opla-runtime-deploy"
        for item in FILES:
            source = ROOT / item
            target = stage / item.removeprefix("deploy/runtime/") if item.startswith("deploy/runtime/") else stage / item
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes())
        subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", HOST,
                        "rm -rf /tmp/opla-runtime-deploy && mkdir -p /tmp/opla-runtime-deploy/monitoring /tmp/opla-runtime-deploy/xdp"], check=True)
        for source in stage.rglob("*"):
            if source.is_file():
                relative = source.relative_to(stage)
                remote = f"{HOST}:/tmp/opla-runtime-deploy/{relative}"
                subprocess.run(["scp", str(source), remote], check=True)
    print("RUNTIME_BUNDLE_DELIVERED=/tmp/opla-runtime-deploy")
    print("OPERATOR_COMMAND=ssh -t %s 'sudo bash /tmp/opla-runtime-deploy/deploy-runtime.sh /tmp/opla-runtime-deploy'" % HOST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
