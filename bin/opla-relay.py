#!/usr/bin/env python3
"""Non-destructive relay status/test helpers; installation remains operator-privileged."""
import argparse, json, os, socket, smtplib, subprocess, tempfile, time
from pathlib import Path
CONFIG=Path('/etc/opla-smtp-relay/config.json')
ATTEMPT=Path(os.environ.get('XDG_CONFIG_HOME',str(Path.home()/'.config')))/'opla/notifications-last-attempt.json'
def record(result, reason):
    ATTEMPT.parent.mkdir(mode=0o700,parents=True,exist_ok=True); os.chmod(ATTEMPT.parent,0o700)
    fd,tmp=tempfile.mkstemp(prefix='.relay-attempt-',dir=str(ATTEMPT.parent),text=True)
    try:
        os.fchmod(fd,0o600)
        with os.fdopen(fd,'w') as f: json.dump({'timestamp':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'transport':'loopback-relay','result':result,'reason':reason},f); f.write('\n')
        os.replace(tmp,ATTEMPT)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def status():
    result={'service':'opla-smtp-relay.service','listen':'127.0.0.1:2525','open_relay':'NOT_TESTED'}
    try:
        q=subprocess.run(['systemctl','is-active','opla-smtp-relay.service'],capture_output=True,text=True,timeout=3)
        result['systemd']=q.stdout.strip() or 'UNKNOWN'; result['systemd_rc']=q.returncode
        if q.returncode: result['failure_reason']='service is not active; operator: sudo journalctl -u opla-smtp-relay.service -n 80 --no-pager'
    except (OSError,subprocess.TimeoutExpired) as exc: result['systemd']='UNAVAILABLE'; result['failure_reason']=type(exc).__name__
    try:
        s=socket.create_connection(('127.0.0.1',2525),3); s.close(); result['listener']='OPEN'
    except OSError as exc: result['listener']='CLOSED'; result['reason']=type(exc).__name__
    if CONFIG.exists():
        st=CONFIG.stat(); result['config_mode']=oct(st.st_mode&0o777); result['credentials_not_printed']=True
    print(json.dumps(result)); return 0
def test(sender, recipient):
    if not sender or not recipient: print(json.dumps({'status':'BLOCKED','reason':'sender and recipient are required test parameters'})); return 2
    started=time.monotonic()
    try:
        with smtplib.SMTP('127.0.0.1',2525,timeout=8) as s:
            s.sendmail(sender,[recipient], 'Subject: OPLA relay test\n\nOPLA synthetic relay delivery test.\n')
        record('PASS','relay accepted message')
        print(json.dumps({'status':'PASS','transport':'loopback-relay','latency_ms':int((time.monotonic()-started)*1000),'secrets_not_printed':True})); return 0
    except Exception as exc:
        record('BLOCKED',type(exc).__name__)
        print(json.dumps({'status':'BLOCKED','reason':type(exc).__name__})); return 2
def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['status','test']); p.add_argument('--sender',default=os.environ.get('OPLA_RELAY_TEST_SENDER')); p.add_argument('--recipient',default=os.environ.get('OPLA_RELAY_TEST_RECIPIENT')); a=p.parse_args(); return status() if a.action=='status' else test(a.sender,a.recipient)
if __name__=='__main__': raise SystemExit(main())
