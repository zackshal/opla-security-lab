"""One fixed HTTP health sample per second from the isolated client."""
import http.client
import json
import time, select, sys

def sample():
    start = time.monotonic()
    conn = http.client.HTTPConnection("192.168.249.1", 8080, timeout=0.8)
    row = dict(t=start, utc=time.time(), ok=False)
    try:
        conn.request("GET", "/")
        reply = conn.getresponse()
        row.update(status=reply.status, ok=reply.status == 200 and reply.read(64).strip() == b"OPLA_OK")
    except (OSError, http.client.HTTPException) as exc:
        row["error"] = type(exc).__name__
    finally:
        conn.close()
    row["elapsed"] = time.monotonic() - start
    return row

if __name__ == "__main__":
    for _ in range(360):
        result = sample()
        print(json.dumps(result), flush=True)
        if select.select([sys.stdin], [], [], max(0, 1 - result["elapsed"]))[0]: break
