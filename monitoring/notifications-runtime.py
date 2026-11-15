#!/usr/bin/env python3
"""Безопасное управление уведомлениями existing-runtime."""
import argparse, getpass, importlib.util, json, os, smtplib, subprocess, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CONFIG=Path(os.environ.get('XDG_CONFIG_HOME', str(Path.home()/'.config')))/'opla/notifications-runtime.json'
ATTEMPT=CONFIG.with_name('notifications-last-attempt.json')
from runtime_config import ZABBIX_API_URL

def _setup():
    spec=importlib.util.spec_from_file_location('opla_setup', ROOT/'monitoring/setup.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def _preflight():
    api=_setup().API(ZABBIX_API_URL); version=api.call('apiinfo.version', {}, timeout=5)
    if not str(version).startswith('7.0.'): raise RuntimeError('неподдерживаемая версия Zabbix: '+str(version))
    return version
def _write(values):
    CONFIG.parent.mkdir(mode=0o700, parents=True, exist_ok=True); os.chmod(CONFIG.parent,0o700)
    fd,tmp=tempfile.mkstemp(prefix='.notifications-', dir=str(CONFIG.parent), text=True)
    try:
        os.fchmod(fd,0o600)
        with os.fdopen(fd,'w') as f: json.dump(values,f); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,CONFIG); os.chmod(CONFIG,0o600)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def _record(result, reason, transport='smtp.gmail.com:587'):
    data={'timestamp':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'transport':transport,'result':result,'reason':reason}
    fd,tmp=tempfile.mkstemp(prefix='.attempt-',dir=str(CONFIG.parent),text=True)
    try:
        os.fchmod(fd,0o600)
        with os.fdopen(fd,'w') as f: json.dump(data,f); f.write('\n'); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,ATTEMPT); os.chmod(ATTEMPT,0o600)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def configure():
    try: version=_preflight()
    except Exception as exc:
        print(json.dumps({'status':'BLOCKED','reason':'Zabbix API unavailable before SMTP prompt','detail':str(exc)},ensure_ascii=False)); return 2
    old={}
    if CONFIG.exists():
        try: old=json.loads(CONFIG.read_text())
        except (OSError,ValueError): old={}
    try:
        values={'server':input(f"SMTP server [{old.get('server','')}]: ").strip() or old.get('server',''),
          'port':int(input(f"SMTP port [{old.get('port',587)}]: ") or old.get('port',587)), 'security':'starttls',
          'sender':input('Sender: ').strip() or old.get('sender',''), 'recipient':input('Recipient: ').strip() or old.get('recipient',''),
          'username':input('SMTP username: ').strip() or old.get('username',''),
          'password':getpass.getpass('SMTP password (empty=reuse saved): ') or old.get('password',''),
          'zabbix_user':input(f"Zabbix user [{old.get('zabbix_user','Admin')}]: ").strip() or old.get('zabbix_user','Admin')}
        mail=importlib.util.spec_from_file_location('configure_mail',ROOT/'monitoring/configure-mail.py'); mod=importlib.util.module_from_spec(mail); mail.loader.exec_module(mod)
        mod.validate(values); _write(values)
        rc=subprocess.run(['python3',str(ROOT/'monitoring/configure-mail.py'),'--config',str(CONFIG),'--apply','--api-url',ZABBIX_API_URL,'--zabbix-user',values['zabbix_user']]).returncode
        print(json.dumps({'status':'CONFIGURED' if rc==0 else 'BLOCKED','zabbix_version':version,'config':str(CONFIG),'secrets_not_printed':True}))
        return rc
    except (ValueError,TypeError,EOFError,KeyboardInterrupt) as exc:
        print(json.dumps({'status':'BLOCKED','reason':str(exc)},ensure_ascii=False)); return 2
def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['configure','test','status']); p.add_argument('--local-smtp', metavar='HOST:PORT'); p.add_argument('--gmail', action='store_true', help=argparse.SUPPRESS); p.add_argument('--no-tls', action='store_true'); a=p.parse_args()
    if a.action=='configure': return configure()
    if not CONFIG.exists(): print(json.dumps({'status':'NOT_CONFIGURED','config':str(CONFIG)})); return 0
    if a.action=='status':
        st=CONFIG.stat(); out={'status':'CONFIGURED','config':str(CONFIG),'mode':oct(st.st_mode&0o777),'secrets_not_printed':True}
        if ATTEMPT.exists():
            try: out['last_attempt']=json.loads(ATTEMPT.read_text())
            except (OSError,ValueError): out['last_attempt']={'result':'UNAVAILABLE','reason':'invalid status record'}
        else: out['last_attempt']={'result':'NOT_RUN'}
        print(json.dumps(out)); return 0
    if a.action=='test' and a.gmail:
        print(json.dumps({'status':'BLOCKED','reason':'direct Gmail delivery disabled; use the approved loopback relay'})); return 2
    if a.action=='test' and a.local_smtp:
        try:
            host,port=a.local_smtp.rsplit(':',1); port=int(port); data=json.loads(CONFIG.read_text())
            with smtplib.SMTP(host,port,timeout=5) as smtp:
                if not a.no_tls: smtp.starttls()
                if data.get('username') and data.get('password'): smtp.login(data['username'],data['password'])
                smtp.sendmail(data['sender'],[data['recipient']], 'Subject: OPLA local notification test\n\nSYNTHETIC local receiver test\n')
            print(json.dumps({'status':'PASS','transport':'local-smtp','config':str(CONFIG),'secrets_not_printed':True})); return 0
        except Exception as exc:
            print(json.dumps({'status':'BLOCKED','reason':'local SMTP receiver unavailable','detail':str(exc)})); return 2
    print(json.dumps({'status':'BLOCKED','reason':'SMTP delivery requires an explicitly authorized local receiver or operator-approved route','config':str(CONFIG)})); return 2
if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception as exc: print('BLOCKED: '+str(exc),file=__import__('sys').stderr); raise SystemExit(2)
