#!/usr/bin/env python3
"""Collect a bounded series of real VM HTTP/resource observations."""
import csv, datetime, json, os, subprocess, time
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports/runtime-measurements"
HOST = os.environ.get("OPLA_RUNTIME_HOST", "shalashovzk@192.168.78.10")
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", HOST]

def sample():
    started = time.monotonic()
    req = urllib.request.Request("http://127.0.0.1:18080/api_jsonrpc.php", data=b'{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}', headers={"Content-Type":"application/json-rpc"})
    with urllib.request.urlopen(req, timeout=5) as r:
        zabbix = json.loads(r.read())
    z_started = time.monotonic()
    with urllib.request.urlopen("http://127.0.0.1:18081/", timeout=5) as r:
        body = r.read(65536).decode("utf-8", "replace")
    remote = subprocess.run(SSH + ["python3 -c \"import json,os,time; print(json.dumps({'time':time.time(),'loadavg':os.getloadavg(),'meminfo':open('/proc/meminfo').read().splitlines()[:3]}))\""], text=True, capture_output=True, check=True, timeout=10)
    return {"timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "zabbix_version": zabbix.get("result"), "zabbix_latency_ms": round((time.monotonic()-started)*1000, 3), "nginx_marker": "OPLA_NGINX_HEALTH=1" in body, "nginx_latency_ms": round((time.monotonic()-z_started)*1000, 3), "vm": json.loads(remote.stdout)}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows=[]
    for i in range(3):
        rows.append(sample())
        if i < 2: time.sleep(5)
    payload={"source":"existing VM opla-runtime via pinned SSH and local forwards", "samples":rows, "network_metrics":"NOT_AVAILABLE: ens3 absent; ens1 excluded"}
    (OUT/"series.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n")
    with (OUT/"series.csv").open("w",newline="") as f:
        fields=["timestamp","zabbix_version","zabbix_latency_ms","nginx_marker","nginx_latency_ms"]; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows({k:r[k] for k in fields} for r in rows)
    points=' '.join(f'{80+i*160},{220-int(r["zabbix_latency_ms"])}' for i,r in enumerate(rows))
    (OUT/"series.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="280"><text x="20" y="20">Real Zabbix API latency (ms), UTC timestamps in series.json</text><polyline fill="none" stroke="blue" points="{points}"/></svg>\n')
    subprocess.run(["convert", "-size", "600x280", "xc:white", "-fill", "black", "-pointsize", "14", "-draw", "text 20,30 Real_HTTP_measurements", str(OUT/"series.png")], check=True)
    print(json.dumps({"samples":3,"outputs":[str(p.relative_to(ROOT)) for p in OUT.glob("series.*")]},ensure_ascii=False,indent=2))

if __name__ == "__main__": main()
