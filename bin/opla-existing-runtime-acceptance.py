#!/usr/bin/env python3
"""Bounded acceptance for the retained opla-runtime profile."""
import json, subprocess, sys
def run(action):
    p=subprocess.run([sys.executable,'bin/opla-runtime.py',action],text=True,capture_output=True,timeout=20)
    try: data=json.loads(p.stdout)
    except ValueError: data={'status':'BLOCKED','reason':p.stderr.strip() or p.stdout.strip()}
    return p.returncode,data
def snapshot_checks(rc, data):
    services = data.get("services")
    valid = (rc == 0 and data.get("status") != "BLOCKED"
             and isinstance(services, dict) and bool(services)
             and isinstance(data.get("observed_at"), (int, float)))
    state = services.get("suricata") if valid else None
    status = {"active": "PASS", "failed": "FAIL", "inactive": "FAIL"}.get(state, "BLOCKED")
    return [
        {"name": "runtime_snapshot", "status": "PASS" if valid else "BLOCKED", "result": data},
        {"name": "suricata_service", "status": status, "state": state or "UNAVAILABLE"},
    ]


def main():
    checks=[]
    rc,d=run('dashboard'); checks.append({'name':'application_identity','status':'PASS' if rc==0 else 'BLOCKED','result':d})
    checks.extend(snapshot_checks(*run('health')))
    app=checks[0]['result'].get('application_identity',{})
    z=app.get('zabbix',{}); n=app.get('nginx',{})
    checks.append({'name':'zabbix_api','status':'PASS' if z.get('status')=='PASS' else 'BLOCKED','version':z.get('api_version')})
    checks.append({'name':'nginx_identity','status':'PASS' if n.get('status')=='PASS' else 'BLOCKED','marker_found':n.get('marker_found')})
    checks += [
      {'name':'telemetry_history_three_samples','status':'BLOCKED','detail':'Requires authenticated Zabbix Latest data verification; no credentials persisted'},
      {'name':'synthetic_problem_recovery','status':'BLOCKED','detail':'Requires authenticated Zabbix API and approved local receiver'},
      {'name':'gmail_external_delivery','status':'BLOCKED','detail':'STARTTLS route rejected on ports 465 and 587'},
    ]
    status='PASS' if all(x['status']=='PASS' for x in checks) else 'PARTIAL/BLOCKED'
    if any(c['status']=='FAIL' for c in checks):
        status='FAIL'
    print(json.dumps({'profile':'existing-runtime','status':status,'checks':checks},ensure_ascii=False,indent=2))
    if status=='FAIL':
        return 1
    return 0 if status=='PASS' else 2
if __name__=='__main__': raise SystemExit(main())
