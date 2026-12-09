import json
import sys
from pathlib import Path

def report(rows, start, end):
    selected = [r for r in rows if start - 3 <= r["utc"] <= end + 4]
    if len(selected) < 5 or selected[0]["utc"] > start - 1 or selected[-1]["utc"] < end + 2:
        raise ValueError("Incomplete observation window")
    gaps = [b["t"] - a["t"] for a,b in zip(selected,selected[1:])]
    if min(gaps) <= 0 or max(gaps) > 1.5 or end <= start:
        raise ValueError("Invalid sample interval")
    failed = [i for i,r in enumerate(selected) if not r["ok"]]
    result = dict(samples=len(selected), missed=len(failed), max_gap=max(gaps),
                  continuity="FAIL" if failed else "PASS")
    if failed and failed[0] and failed[-1] < len(selected)-1:
        result["success_bracket_seconds"] = selected[failed[-1]+1]["t"]-selected[failed[0]-1]["t"]
    return result

if __name__ == "__main__":
    d = Path(sys.argv[1])
    rows = [json.loads(line) for line in (d/"samples.jsonl").read_text().splitlines()]
    for phase in ("restart", "reboot"):
        times = [float((d/(phase+"."+suffix)).read_text()) for suffix in ("start","end")]
        print(phase, json.dumps(report(rows,*times)))
