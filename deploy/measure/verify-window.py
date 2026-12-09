"""Validate the temporary XDP link and client receipts from one directory."""
from datetime import datetime
import json
import sys
from pathlib import Path


def validate(rows, event):
    before, after, end = rows
    if [r["phase"] for r in rows] != ["before","after","detached"]:
        raise ValueError("Incomplete XDP lifecycle")
    if not (before["id"] == after["id"] > 0):
        raise ValueError("Program changed")
    for key in ("http","alert"):
        stamp = datetime.fromisoformat(event["timestamps"][key])
        if stamp.tzinfo is None or not before["utc"] <= stamp.timestamp() <= after["utc"]:
            raise ValueError("EVE event outside XDP window")
    for row in (before,after):
        if len(row["stats"]) != 7 or any(type(v) is not int or v < 0 for v in row["stats"]):
            raise ValueError("Invalid counters")
    diff = [y-x for x,y in zip(before["stats"],after["stats"])]
    if min(diff)<0 or min(diff[:2])<2 or any(diff[2:]):
        raise ValueError("Unexpected counter changes: "+str(diff))
    if (event["interface"]!="enp5s0" or event["sid"]!=9001100 or event["http_status"]!=200
        or event["client_replies"]!=2 or event["qemu_exit"]!=0 or not event["macvtap_removed"]):
        raise ValueError("Client verification incomplete")
    return dict(program_id=before["id"], stats_delta=diff, detached=True,
                profile="KVM HTTP + Suricata + XDP generic", full_live="BLOCKED")


if __name__=="__main__":
    from observe import check_fdb
    path = Path(sys.argv[1])
    event = json.loads((path/"verified.json").read_text())
    if event["run"] != (path/"root/runid").read_text().strip():
        raise ValueError("Wrong run")
    lines = (path/"window.jsonl").read_text().splitlines()
    result = validate([json.loads(line) for line in lines if line.startswith("{")], event)
    result["fdb"] = check_fdb(path,event)
    result["run"] = event["run"]
    (path/"summary.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)
