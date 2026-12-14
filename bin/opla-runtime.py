#!/usr/bin/env python3
"""Bounded operator access to the retained libvirt VM ``opla-runtime``."""
import argparse
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import time
import urllib.request

HOST = os.environ.get("OPLA_RUNTIME_HOST", "shalashovzk@192.168.78.10")
DOMAIN = "opla-runtime"
PIDFILE = Path.home() / ".local/state/opla/opla-runtime-tunnel.pid"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=3", "-o", "ServerAliveInterval=2", "-o", "ServerAliveCountMax=1"]


def run(args, timeout=20):
    return subprocess.run(args, text=True, capture_output=True, timeout=timeout, check=False)


def ssh(command, timeout=20):
    return run(SSH + [HOST, "bash", "-lc", command], timeout)


def runtime_state():
    result = run(["virsh", "-c", "qemu:///system", "domstate", DOMAIN])
    return result.stdout.strip() if result.returncode == 0 else "UNKNOWN: " + result.stderr.strip()


def tunnel_alive():
    if PIDFILE.is_file():
        try:
            pid = int(PIDFILE.read_text().strip())
            os.kill(pid, 0)
            return True
        except (ValueError, OSError):
            pass
    # A tunnel may have been started before this profile was introduced.
    # Adopt it only when both expected local listeners are already present;
    # never kill an unrelated process or rebind a port.
    return all(_port_open(port) for port in (18080, 18081))


def _port_open(port):
    sock = socket.socket()
    sock.settimeout(0.2)
    try:
        sock.connect(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def ensure_tunnel():
    PIDFILE.parent.mkdir(parents=True, exist_ok=True)
    if tunnel_alive():
        return "existing"
    PIDFILE.unlink(missing_ok=True)
    if all(_port_open(port) for port in (18080, 18081)):
        return "existing"
    command = SSH + ["-N", "-T", "-o", "ExitOnForwardFailure=yes",
                     "-L", "127.0.0.1:18080:127.0.0.1:8080",
                     "-L", "127.0.0.1:18081:127.0.0.1:8081", HOST]
    process = subprocess.Popen(command, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               start_new_session=True, text=True)
    time.sleep(0.5)
    if process.poll() is not None:
        error = process.stderr.read().strip() if process.stderr else "ssh tunnel exited"
        raise RuntimeError(error or "ssh tunnel failed")
    PIDFILE.write_text(str(process.pid) + "\n")
    return "started"


def local_app_identity():
    result = {}
    request = urllib.request.Request("http://127.0.0.1:18080/api_jsonrpc.php",
                                     data=b'{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}',
                                     headers={"Content-Type": "application/json-rpc"})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            payload = json.loads(response.read().decode())
        version = payload.get("result")
        result["zabbix"] = {"status": "PASS" if isinstance(version, str) and version.startswith("7.") else "FAIL",
                             "api_version": version}
    except Exception as exc:
        result["zabbix"] = {"status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}
    try:
        with urllib.request.urlopen("http://127.0.0.1:18081/", timeout=5) as response:
            body = response.read(65536).decode("utf-8", "replace")
        marker = "OPLA_NGINX_HEALTH=1"
        result["nginx"] = {"status": "PASS" if marker in body else "FAIL",
                            "marker": marker, "marker_found": marker in body,
                            "body_sha256": __import__("hashlib").sha256(body.encode()).hexdigest()}
    except Exception as exc:
        result["nginx"] = {"status": "FAIL", "error": f"{type(exc).__name__}: {exc}"}
    return result


def stop_tunnel():
    if not PIDFILE.is_file():
        return "absent"
    try:
        pid = int(PIDFILE.read_text().strip())
        os.killpg(pid, signal.SIGTERM)
    except (ValueError, OSError):
        pass
    PIDFILE.unlink(missing_ok=True)
    return "stopped"


def remote_snapshot():
    script = r'''python3 - <<'PY'
import json, subprocess, time, urllib.request
def cmd(*a):
    p=subprocess.run(a,text=True,capture_output=True,check=False)
    return {"exit_code":p.returncode,"stdout":p.stdout.strip(),"stderr":p.stderr.strip()}
def http(url):
    started=time.monotonic()
    try:
        with urllib.request.urlopen(url,timeout=5) as r:
            body=r.read(4096)
            return {"status":"PASS","code":r.status,"bytes":len(body),"latency_ms":round((time.monotonic()-started)*1000,3)}
    except Exception as e:
        return {"status":"FAIL","error":f"{type(e).__name__}: {e}","latency_ms":round((time.monotonic()-started)*1000,3)}
print(json.dumps({
 "observed_at":time.time(),
 "services":{x:cmd("systemctl","is-active",x)["stdout"] for x in ("apache2","postgresql","ssh","nginx","suricata")},
 "listeners":cmd("ss","-Hln"),
 "http":{"zabbix":http("http://127.0.0.1:8080/"),"nginx":http("http://127.0.0.1:8081/")},
 "suricata_status":cmd("systemctl","status","--no-pager","--full","suricata"),
 "suricata_log_tail":cmd("bash","-lc","tail -80 /var/log/suricata/suricata.log 2>/dev/null || true"),
 "telemetry_status":cmd("test","-r","/var/lib/opla-telemetry/status.json"),
 "telemetry_unit":cmd("systemctl","status","--no-pager","--full","opla-telemetry.service"),
 "telemetry_observation":cmd("stat","-c","%Y %s %a", "/var/lib/opla-telemetry/status.json"),
 "interfaces":cmd("ip","-br","link","show"),
 "ens3":cmd("ip","-br","link","show","ens3"),
},ensure_ascii=False))
PY'''
    result = ssh(script, timeout=8)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("start", "stop", "status", "health", "dashboard", "snapshot"))
    args = parser.parse_args()
    if args.action == "start":
        state = runtime_state()
        if state.lower() == "shut off":
            result = run(["virsh", "-c", "qemu:///system", "start", DOMAIN], timeout=30)
            if result.returncode:
                raise RuntimeError(result.stderr.strip())
            state = runtime_state()
        print(json.dumps({"domain": DOMAIN, "state": state, "profile": "existing-runtime"}))
    elif args.action == "stop":
        result = run(["virsh", "-c", "qemu:///system", "shutdown", DOMAIN], timeout=30)
        if result.returncode and "shut off" not in result.stderr.lower():
            raise RuntimeError(result.stderr.strip())
        print(json.dumps({"domain": DOMAIN, "state": runtime_state(), "profile": "existing-runtime"}))
    elif args.action == "dashboard":
        tunnel = ensure_tunnel()
        apps = local_app_identity()
        if any(value.get("status") != "PASS" for value in apps.values()):
            raise RuntimeError(json.dumps({"tunnel": tunnel, "application_identity": apps}, ensure_ascii=False))
        print(json.dumps({"tunnel": tunnel, "zabbix": "http://127.0.0.1:18080/",
                          "nginx": "http://127.0.0.1:18081/", "application_identity": apps,
                          "domain": DOMAIN}))
    elif args.action == "status":
        print(json.dumps({"domain": DOMAIN, "state": runtime_state(), "tunnel": tunnel_alive(),
                          "profile": "existing-runtime"}))
    else:
        try:
            payload = remote_snapshot()
            payload["application_identity"] = local_app_identity()
            if args.action == "health": payload["domain"] = DOMAIN
        except (OSError, RuntimeError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
            payload = {"domain": DOMAIN, "status": "BLOCKED", "reason": str(exc), "checks": "independent remote probe unavailable"}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=__import__('sys').stderr)
        raise SystemExit(2)
