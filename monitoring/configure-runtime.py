#!/usr/bin/env python3
"""Configure the existing Zabbix host through the existing loopback tunnel."""
import getpass, importlib.util, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('setup', ROOT/'monitoring/setup.py')
setup=importlib.util.module_from_spec(spec); spec.loader.exec_module(setup)

def main():
    api=setup.API('http://127.0.0.1:18080/api_jsonrpc.php')
    version=api.wait_ready(timeout=15)
    if not isinstance(version,str) or not version.startswith('7.0.'):
        raise RuntimeError(f'Ожидался Zabbix 7.0.x, получен {version}')
    username=input('Zabbix user [Admin]: ').strip() or 'Admin'
    password=getpass.getpass('Zabbix password: ')
    api.auth=api.call('user.login',{'username':username,'password':password})
    try:
        hosts=api.call('host.get',{'filter':{'host':['shalashovzk']},'output':['hostid','host','name','status']})
        if len(hosts)!=1:
            raise RuntimeError(f'Ожидался ровно один host shalashovzk, найдено {len(hosts)}')
        result=setup.provision(api,'shalashovzk')
        print(json.dumps({'zabbix_version':version,'host':result['host'],'items':len(result['items'])+len(result['rates']),'dashboard_pages':len(result['dashboard']['pages']),'status':'PASS'},ensure_ascii=False,indent=2))
    finally:
        try: api.call('user.logout',[])
        except Exception: pass

if __name__=='__main__':
    try: main()
    except (OSError,ValueError,RuntimeError,EOFError,KeyboardInterrupt) as exc: print(f'BLOCKED: credentials or Zabbix API unavailable: {exc}',file=sys.stderr); raise SystemExit(2)
