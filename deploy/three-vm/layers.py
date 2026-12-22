"""Read-only checks on isolated application-layer runs."""
from collections import Counter


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_layer(layer, tag, lines, events):
    server, client, control = lines
    require(layer in ("ips", "nginx"), "unknown layer")
    for marker in ("READY-"+layer, "CLEAN-"+layer):
        require(server.count(marker) == 1, marker)
    for role, log, steps in [(2, client, ["before", "after"]),
                             (3, control, ["before", "control", "after"])]:
        require([v for v in log if v.startswith("OK ")] ==
                [f"OK {role} {step}" for step in steps], "availability")
    if layer == "ips":
        require("DENIED-ips" in client and any("timed out" in s for s in client), "IPS client")
        alerts = [e for e in events if e.get("event_type") == "alert"]
        marker, = alerts
        require(marker["alert"]["signature_id"] == 9001200 and
                marker["alert"]["action"] == "blocked" and
                marker["src_ip"] == "192.168.249.2" and
                marker["dest_ip"] == "192.168.249.1" and marker["dest_port"] == 8080 and
                marker["http"]["url"] == "/__opla_block_test__?run="+tag, "blocked marker")
        return {"sid": 9001200, "flow": marker["flow_id"]}
    for host in ("192.168.249.2", "192.168.249.3"):
        own = [e for e in events if e["src"] == host]
        require(all(e["status"] == 200 and e["uri"] == "/"+tag
                    for e in (own[0], own[-1])), "tagged availability")
    statuses = Counter(e["status"] for e in events if e["src"] == "192.168.249.2")
    require("DENIED-429" in client and "DENIED-413" in client, "client statuses")
    require(statuses[413] == 1 and statuses[200] >= 2 and
            any(e["status"] == 429 and e["limit_req"] == "REJECTED" and
                e["src"] == "192.168.249.2" for e in events), "nginx limits")
    require(sum(e["src"] == "192.168.249.3" and e["status"] == 200 for e in events) == 3,
            "nginx control")
    return {"statuses": dict(statuses)}
