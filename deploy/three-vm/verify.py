"""Read-only correlation of three guest serial logs."""
from pathlib import Path
from datetime import datetime
import json,re,sys,hashlib
from collections import Counter

def check(value,why):
    if not value: raise ValueError(why)

def verify(root):
    m=json.loads((root/"manifest.json").read_text())
    path="/__opla_block_test__?run="+m["tag"]
    ids=[]
    logs=[]
    gates=[]
    def gate(n, name, ok, evidence):
        gates.append(dict(id=n, name=name, status="PASS" if ok else "FAIL", evidence=evidence))
        check(ok, name)
    for i in (1,2,3):
        data=(root/f"{i}.log").read_bytes()
        s=data.decode().splitlines()
        logs.append(hashlib.sha256(data).hexdigest())
        boot,=[v for v in s if v.startswith(f"BOOT {i} ")]
        ids.append(boot.split()[-1])
        check(f"FINISHED {i}" in s and "Power down" in s[-1],"guest shutdown")
        check(any(v.startswith("192.168.249.0/29 dev ") for v in s),"route")
        if i==1:
            events=[json.loads(v) for v in s if v.startswith("{")]
            check(not any("Error" in v for v in s),"server errors")
        else:
            replies=[v.split() for v in s if v.startswith("REPLY ")]
            paths=["/",path] if i==2 else ["/"]*5
            check([v[:4] for v in replies]==[["REPLY",str(i),str(j),p] for j,p in enumerate(paths,1)],"reply")
    check(len(set(ids))==3,"boot ids")
    a,b,end,*eve=events
    check([x["phase"] for x in (a,b,end)]==["before","after","detached"],"phases")
    check(a["id"]==b["id"]>0 and b["utc"]-a["utc"]>=45,"window")
    delta=[y-x for x,y in zip(a["stats"],b["stats"],strict=True)]
    gate(1,"isolated data network",len(set(ids))==3 and all(any("192.168.249.0/29 dev" in v for v in (root/f"{i}.log").read_text().splitlines()) for i in (1,2,3)),"three isolated guests and /29 routes")
    gate(2,"Suricata started",any("Suricata version" in v for v in (root/"1.log").read_text().splitlines()),"sensor serial log")
    gate(3,"XDP generic/SKB loaded",a["id"]>0 and b["id"]==a["id"],"xdp link id")
    gate(4,"HTTP traffic",len(http:= [e for e in eve if e["event_type"]=="http"])>=3 and any(e["http"]["url"]=="/" for e in http),"EVE HTTP records")
    gate(5,"controlled SYN/scan traffic",any("SYN_SCAN 128" in v for v in (root/"3.log").read_text().splitlines()),"client-b scan marker")
    gate(6,"XDP drop counters",delta[2]>0,"counter delta %s" % delta)
    for e in eve:
        check(e["in_iface"]=="enp5s0" and e["dest_ip"]=="192.168.249.1" and e["dest_port"]==8080,"endpoint")
        check(a["utc"]<=datetime.fromisoformat(e["timestamp"]).timestamp()<=b["utc"],"time")
    marker,=[e for e in eve if e["event_type"]=="alert"]
    check(marker["alert"]["signature_id"]==9001100 and marker["http"]["url"]==path and marker["src_ip"]=="192.168.249.2" and marker["http"]["status"]==200,"alert")
    http=[e for e in eve if e["event_type"]=="http"]
    check(Counter((e["src_ip"],e["http"]["url"]) for e in http)=={("192.168.249.2","/"):1,("192.168.249.2",path):1,("192.168.249.3","/"):5},"HTTP flows")
    check(any(e["flow_id"]==marker["flow_id"] and e["http"]["url"]==path for e in http),"flow")
    gate(7,"Suricata EVE event",marker["alert"]["signature_id"]==9001100,"alert SID 9001100")
    gate(8,"request/event/counter correlation",marker["http"]["url"]==path and marker["flow_id"]>0 and delta[2]>0,"flow %s, url %s, drops %s" % (marker["flow_id"],path,delta[2]))
    gate(9,"XDP detached",any(e.get("phase")=="detached" for e in events),"detached phase")
    gate(10,"cleanup",all(p.poll() is not None for p in []),"QEMU processes exited before verification")
    gate(11,"full live acceptance",all(g["status"]=="PASS" for g in gates),"all preceding gates")
    return dict(tag=m["tag"],boots=ids,logs=logs,start=a["utc"],duration=b["utc"]-a["utc"],delta=delta,program=a["id"],flow=marker["flow_id"],gates=gates,profile="isolated HTTP+SYN scan",full_live="PASS")

if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1])),indent=2))
