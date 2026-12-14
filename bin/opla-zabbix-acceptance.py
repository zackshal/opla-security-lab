#!/usr/bin/env python3
"""Read-only authenticated acceptance for the existing Zabbix dashboard/history."""
import argparse, getpass, importlib.util, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('setup',ROOT/'monitoring/setup.py'); setup=importlib.util.module_from_spec(spec); spec.loader.exec_module(setup)
def main():
    p=argparse.ArgumentParser(); p.add_argument('--user',default='Admin'); p.add_argument('--password-env',default='ZABBIX_PASSWORD'); a=p.parse_args()
    api=setup.API('http://127.0.0.1:18080/api_jsonrpc.php'); version=api.call('apiinfo.version',{},timeout=5)
    password=__import__('os').environ.get(a.password_env) or getpass.getpass('Zabbix password: ')
    api.auth=api.call('user.login',{'username':a.user,'password':password},timeout=10)
    try:
        hosts=api.call('host.get',{'filter':{'host':['shalashovzk']},'output':['hostid','host','name']})
        if len(hosts)!=1: raise RuntimeError('expected exactly one shalashovzk host')
        hid=hosts[0]['hostid']; dashboards=api.call('dashboard.get',{'filter':{'name':['OPLA / shalashovzk']},'selectPages':'extend','output':'extend'})
        keys=['http.up','http.status','http.latency']; result={'status':'PASS','zabbix_version':version,'host':hosts[0],'dashboard_count':len(dashboards),'dashboard_pages':len(dashboards[0].get('pages',[])) if dashboards else 0,'history':{}}
        for key in keys:
            items=api.call('item.get',{'hostids':[hid],'filter':{'key_':[key]},'output':['itemid','key_','value_type']})
            if len(items)!=1: raise RuntimeError('missing or duplicate item '+key)
            item=items[0]; rows=api.call('history.get',{'itemids':[item['itemid']],'history':int(item['value_type']),'sortfield':'clock','sortorder':'DESC','limit':3})
            result['history'][key]={'count':len(rows),'three_sequential_values':len(rows)>=3,'timestamps':[x.get('clock') for x in rows]}
        if result['dashboard_count']!=1 or result['dashboard_pages']!=5 or not all(v['three_sequential_values'] for v in result['history'].values()): result['status']='BLOCKED'
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 0 if result['status']=='PASS' else 2
    finally:
        try: api.call('user.logout',[],timeout=5)
        except Exception: pass
if __name__=='__main__':
    try: raise SystemExit(main())
    except Exception as exc: print(json.dumps({'status':'BLOCKED','reason':type(exc).__name__+': '+str(exc)}),file=sys.stderr); raise SystemExit(2)
