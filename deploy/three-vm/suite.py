"""Isolated four-profile acceptance. Recompute the receipt from serial logs."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from verify import verify, check

HERE = Path(__file__).resolve().parent
PROFILES = {
    "http": ([], "isolated HTTP", ["http responses", "IDS flow correlation", "XDP attachment and detach"]),
    "limit": (["--http-limit"], "HTTP rate limit", ["XDP drop", "source recovery", "control client"]),
    "ips": (["--layer", "ips"], "ips", ["NFQUEUE marker drop", "IPS availability"]),
    "nginx": (["--layer", "nginx"], "nginx", ["HTTP 429", "HTTP 413", "nginx recovery"]),
}


def sources():
    files = [p for p in HERE.iterdir() if p.is_file() and p.name not in {"purge.sh", "dependencies.sh"}] + list(map(Path, (
        "deploy/measure/xdp-window.c", "xdp/xdp_ddos_protect.c", "security/suricata/ips.rules",
        "security/suricata/opla.rules", "security/nginx/opla-l7.conf")))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}


def aggregate(root):
    context = json.loads((root/"context.json").read_text())
    check(context["sources"] == sources(), "different suite sources")
    records, gates, boots, tags = {}, [], set(), set()
    for name, (_, expected, checks) in PROFILES.items():
        folder = root/name
        record = verify(folder)
        check(record["profile"] == expected, "profile mismatch")
        check(json.loads((folder/"verification.json").read_text()) == json.loads(json.dumps(record)),
              "receipt mismatch")
        boots.update(record["boots"])
        tags.add(record["tag"])
        record.pop("full_live")
        records[name] = record
        gates.extend(dict(profile=name, name=item, status="PASS") for item in checks)
    check(len(boots) == 12 and len(tags) == 4, "reused run")
    return dict(schema_version=2, scenario="isolated HTTP, XDP limit, IPS marker, nginx",
                context=context, profiles=records, gates=gates, full_live="PASS")


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--verify", type=Path)
    args = parser.parse_args()
    if args.run:
        base = Path("release-artifacts")
        base.mkdir(exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="full-", dir=base))
        print(root, flush=True)
        context = dict(started=datetime.now(timezone.utc).isoformat(), sources=sources(),
                       revision=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
                       dirty=bool(subprocess.check_output(["git","status","--porcelain"])))
        (root/"context.json").write_text(json.dumps(context, indent=2))
        for options, _, _ in PROFILES.values():
            subprocess.run([sys.executable, HERE/"run.py", "--suite", root, *options], check=True)
        result = aggregate(root)
        with (root/"acceptance.json").open("x") as f:
            json.dump(result, f, indent=2)
            f.write("\n")
    else:
        root = args.verify
        result = aggregate(root)
        check(json.loads((root/"acceptance.json").read_text()) == json.loads(json.dumps(result)),
              "aggregate mismatch")
    print("full_live PASS", len(result["gates"]), root/"acceptance.json")


if __name__ == "__main__":
    main()
