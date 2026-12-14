#!/usr/bin/env python3
"""Export the latest real runtime observation without inventing missing metrics."""
import csv, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "release-artifacts/evidence/runs"
OUT = ROOT / "reports/runtime-measurements"


def main():
    runs = sorted(p for p in RUNS.glob("20*") if (p / "runtime.json").is_file())
    if not runs:
        raise SystemExit("no completed runtime evidence run")
    source = runs[-1]
    data = json.loads((source / "runtime.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    payload = {"source_run": str(source.relative_to(ROOT)), "data": data,
               "network_metrics": "NOT_AVAILABLE: ens3 does not exist in VM"}
    (OUT / "measurements.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
    rows = []
    for name, value in data.get("http", {}).items():
        rows.append({"source_run": str(source.relative_to(ROOT)), "measurement": name,
                     "status": value.get("status"), "http_code": value.get("code"),
                     "latency_ms": value.get("latency_ms"), "metric_status": "REAL"})
    rows.append({"source_run": str(source.relative_to(ROOT)), "measurement": "ens3",
                 "status": "NOT_AVAILABLE", "http_code": "", "latency_ms": "",
                 "metric_status": "NOT_AVAILABLE"})
    with (OUT / "measurements.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    latencies = [r["latency_ms"] for r in rows if isinstance(r["latency_ms"], (int, float))]
    bars = "".join(f'<rect x="{80+i*180}" y="{220-min(180,int(v))}" width="80" height="{min(180,int(v))}"/><text x="{80+i*180}" y="245">{name}</text>' for i,(name,v) in enumerate([(k,v.get("latency_ms",0)) for k,v in data.get("http",{}).items()]))
    (OUT / "http-latency.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="500" height="280"><text x="20" y="20">Real HTTP latency (ms); ens3 unavailable</text>{bars}</svg>\n')
    print(json.dumps({"source": str(source.relative_to(ROOT)), "outputs": [str(p.relative_to(ROOT)) for p in OUT.iterdir()]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
