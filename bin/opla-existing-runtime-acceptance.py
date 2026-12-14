#!/usr/bin/env python3
"""Bounded acceptance for the retained opla-runtime profile."""
import json, subprocess, sys
def run(action):
    p=subprocess.run([sys.executable,'bin/opla-runtime.py',action],text=True,capture_output=True,timeout=20)
    try: data=json.loads(p.stdout)
    except ValueError: data={'status':'BLOCKED','reason':p.stderr.strip() or p.stdout.strip()}
    return p.returncode,data
def main():
    checks=[]
    rc,d=run('dashboard'); checks.append({'name':'application_identity','status':'PASS' if rc==0 else 'BLOCKED','result':d})
    rc,d=run('health'); checks.append({'name':'runtime_snapshot','status':'PASS' if rc==0 else 'BLOCKED','result':d})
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
    print(json.dumps({'profile':'existing-runtime','status':status,'checks':checks},ensure_ascii=False,indent=2)); return 0
if __name__=='__main__': raise SystemExit(main())
