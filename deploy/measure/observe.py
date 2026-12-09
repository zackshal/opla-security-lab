"""Read-only paired observations for the dedicated guest NIC."""
import json
import re
from collections import Counter
import subprocess
import sys
import time
from pathlib import Path

NIC = "enp5s0"
MAC = "52:54:00:6f:70:01"
NS = "opla-measure"


def command(*args):
    return subprocess.check_output(args, text=True, timeout=8).strip()


def snapshot(run, phase):
    link, = json.loads(command("ip", "-n", NS, "-j", "-s", "-d", "link", "show", "dev", NIC))
    if (link["address"] != MAC or link["ifname"] != NIC or link.get("master")
            or link["operstate"] != "UP"):
        raise ValueError("Unexpected measurement adapter")
    for family in ("-4", "-6"):
        if command("ip", "-n", NS, family, "route", "show", "default"):
            raise ValueError("Unexpected default route")
    pid = command("systemctl", "show", "suricata", "-p", "MainPID", "--value")
    if int(pid) <= 0 or command("ip", "netns", "identify", pid) != NS:
        raise ValueError("Suricata namespace mismatch")
    stats = link["stats64"]
    net = json.loads(command("ip", "netns", "exec", NS, "bpftool", "-j", "net", "show", "dev", NIC))
    if isinstance(net, list):
        net, = net
    entries = net["xdp"]
    if not isinstance(entries, list):
        raise ValueError("Unrecognized XDP evidence")
    programs = []
    for item in entries:
        if item["ifindex"] != link["ifindex"]:
            raise ValueError("XDP interface mismatch")
        prog = json.loads(command("bpftool", "-j", "prog", "show", "id", str(int(item["id"]))))
        if isinstance(prog, list):
            prog, = prog
        if prog["type"] != "xdp" or prog["id"] != item["id"]:
            raise ValueError("Program mismatch")
        programs.append(dict(id=prog["id"], tag=prog["tag"], mode=item["mode"]))
    if bool(link.get("xdp")) != bool(programs):
        raise ValueError("ip and bpftool disagree")
    return dict(run=run, phase=phase, utc=time.time(), ifindex=link["ifindex"],
                nic=NIC, pid=int(pid), programs=programs,
                rx=stats["rx"]["packets"], tx=stats["tx"]["packets"])


def check_fdb(root, ev):
    tables = []
    ports = []
    for phase in ("before", "after"):
        header = (root / ("server." + phase)).read_text().splitlines()
        port = re.match(r"^(\d+): (vnet\d+): .* master virbr-opla-ms ", header[0])
        if not port or "link/ether fe:54:00:6f:70:01 " not in header[1]:
            raise ValueError("Unexpected server port")
        ports.append(port.groups())
        raw = (root / ("fdb." + phase)).read_bytes()
        if not raw.strip() or b"52:54:00:6f:70:02" in raw.lower() or b"oplahttptap" in raw:
            raise ValueError("Empty FDB or residual client entry")
        tables.append(raw)
    if ports[0] != ports[1] or ev["fdb_unchanged"] != (tables[0] == tables[1]):
        raise ValueError("Server port or raw FDB evidence mismatch")
    expected = f"{MAC} dev {ports[0][1]} master virbr-opla-ms"
    before, after = [Counter(line.strip() for line in raw.decode().splitlines()) for raw in tables]
    if before[expected] > 1 or after[expected] > 1:
        raise ValueError("Duplicate dynamic entry")
    learned = after[expected] - before[expected]
    del before[expected], after[expected]
    if not before or before != after:
        raise ValueError("Unexpected FDB change beyond server learning")
    return {"server_port": ports[0][1], "dynamic_server_delta": learned,
            "raw_unchanged": ev["fdb_unchanged"], "client_absent": True}


def compare(a, b, ev, root=None):
    fdb = check_fdb(root, ev) if root is not None else None
    if (a["phase"] != "before" or b["phase"] != "after" or a["utc"] >= b["utc"]
            or a["run"] != b["run"] or a["run"] != ev["run"]
            or a["nic"] != NIC or b["nic"] != NIC or ev["interface"] != NIC
            or a["ifindex"] != b["ifindex"] or a["pid"] != b["pid"]
            or ev["sid"] != 9001100 or ev["http_status"] != 200
            or not ev["macvtap_removed"] or (fdb is None and not ev["fdb_unchanged"])):
        raise ValueError("Inconsistent run, sensor, or cleanup evidence")
    delta = {key: b[key]-a[key] for key in ("rx","tx")}
    if min(delta.values()) <= 0:
        raise ValueError("Interface counters did not advance")
    state = "CHANGED" if a["programs"] != b["programs"] else (
        "PRESENT_BOTH" if a["programs"] else "ABSENT_BOTH")
    return dict(fdb=fdb, interface_packets=delta, xdp=state, full_live="BLOCKED")


if __name__ == "__main__":
    if sys.argv[1] == "compare":
        root = Path(sys.argv[2])
        result = compare(*(json.loads((root/(key+".json")).read_text())
                           for key in ("before","after","verified")), root=root)
        (root/"summary.json").write_text(json.dumps(result, indent=2)+"\n")
        print(result)
    else:
        print("OPLA_OBSERVATION "+json.dumps(snapshot(sys.argv[2], sys.argv[1])))
