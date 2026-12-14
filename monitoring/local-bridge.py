#!/usr/bin/env python3
"""Guest-local telemetry collector used by the Ansible systemd unit.

Unlike :mod:`monitoring.bridge`, this process reads local XDP state and writes
the guest event log before delivering records.  The two collectors are
alternative deployment contexts and must not run together for one lab.
"""
import argparse
import datetime
import importlib.util
import json
from pathlib import Path
import sys
import time
from bridge import send, append_log
from catalog import METRICS, item_key

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('local_collect', ROOT/'xdp/collect.py')
collect = importlib.util.module_from_spec(spec)
spec.loader.exec_module(collect)


def write_status(path, **values):
    """Atomically publish freshness/error state for health and Zabbix."""
    # Status is intentionally non-sensitive and must be readable by the
    # unprivileged operator health/evidence commands.
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    current = {}
    if path.exists():
        try:
            current = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            current = {}
    current.update(values)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(current, ensure_ascii=False), encoding='utf-8')
    temporary.replace(path)
    path.chmod(0o644)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--host', required=True)
    p.add_argument('--interval', type=float, default=5)
    p.add_argument('--once', action='store_true')
    a = p.parse_args()
    if a.interval < 1:
        p.error('interval >= 1')
    log = Path('/var/log/opla/events.jsonl')
    status_path = Path('/var/lib/opla-telemetry/status.json')
    log.parent.mkdir(mode=0o750, parents=True, exist_ok=True)
    previous = None
    while True:
        begin = time.monotonic()
        try:
            now = int(time.time())
            data = collect.full_snapshot()
            unavailable = {'rx_packets', 'rx_bytes'}
            if any((type(data.get(k)) is not int or data[k] < 0) and
                   not (k in unavailable and data.get(k) == 'UNAVAILABLE') for k in METRICS):
                raise ValueError('Invalid snapshot')
            event = {'time': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                     'event': 'snapshot', 'host': a.host, 'metrics': data}
            append_log(log, event)
            records = [{'host': a.host, 'key': item_key(k), 'value': str(data[k]), 'clock': now}
                       for k in METRICS if data[k] != 'UNAVAILABLE']
            records += [{'host': a.host, 'key': 'xdp.mode', 'value': data['mode'], 'clock': now},
                        {'host': a.host, 'key': 'scan.details', 'value': data['scan_details'], 'clock': now}]
            watched = ['loaded', 'mode', 'ids_up', 'ids_alerts', 'ids_blocked', 'drop', 'http_limited', 'scan_up', 'scan_active', 'scan_alerts', 'xdp_scan_mode', 'xdp_scan_events', 'xdp_scan_drop']
            if previous is None or any(data[k] != previous[k] for k in watched):
                records += [{'host': a.host, 'key': 'xdp.events', 'value': json.dumps(event), 'clock': now}]
            send(records)
            previous = data
            write_status(status_path, status='PASS', last_success=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                         consecutive_failures=0, last_error=None)
        except Exception as error:
            failures = 1
            try:
                old = json.loads(status_path.read_text(encoding='utf-8'))
                failures = int(old.get('consecutive_failures', 0)) + 1
            except (OSError, ValueError, TypeError):
                pass
            write_status(status_path, status='FAIL', last_error=type(error).__name__ + ': ' + str(error)[:300],
                         last_error_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                         consecutive_failures=failures)
            print(type(error).__name__ + ': collection or delivery failed', file=sys.stderr, flush=True)
            if a.once:
                return 1
        if a.once:
            return 0
        time.sleep(max(0, a.interval-(time.monotonic()-begin)))

if __name__ == '__main__':
    sys.exit(main())
