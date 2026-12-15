#!/usr/bin/env python3
"""Bounded synthetic Zabbix PROBLEM/RECOVERY harness for existing-runtime."""
import shlex, re
import http.client
from io import BytesIO
import socket
import tempfile
import urllib.error
from contextlib import contextmanager, ExitStack
import argparse, getpass, hashlib, importlib.util, json, subprocess, sys, time, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
IMAGE_MANIFEST=json.loads((ROOT/'deploy/notifications/image-manifest.json').read_text())
def privileged_docker_args(command):
 """Convert the internal sudo -n docker form to stdin-authenticated sudo."""
 if command[:3] != ['sudo','-n','docker']:
  raise ValueError('unexpected privileged command')
 return ['sudo','-S','-p','OPLA_SUDO_PROMPT','docker'] + command[3:]
def build_action(triggerid, mediaid, userid, run_id):
    def operation(phase, macro):
        subject = f'OPLA {run_id} {phase} {macro}'
        return {'operationtype': 0, 'opmessage_usr': [{'userid': userid}],
                'opmessage': {'default_msg': 0, 'mediatypeid': mediaid,
                              'subject': subject, 'message': subject}}
    # Zabbix 7.0: condition 2 is Trigger, 3 is Event name.
    return {'name': 'TEMP OPLA synthetic notification action '+run_id,
            'eventsource': 0, 'status': 0, 'esc_period': '1m',
            'filter': {'evaltype': 0, 'conditions': [
                {'conditiontype': 2, 'operator': 0, 'value': str(triggerid)}]},
            'operations': [operation('PROBLEM', '{EVENT.ID}')],
            'recovery_operations': [operation('RECOVERY', '{EVENT.RECOVERY.ID}')]}

SYNTHETIC_PRIORITY = 1  # Information. Production mail starts at Warning (2).

def check_routes(api, hostid, triggerid, evidence=None, *, event_name=None):
    """Only proceed when existing trigger actions provably exclude our event."""
    actions = api.call('action.get', {'filter': {'eventsource': 0, 'status': 0},
                       'output': ['actionid'], 'selectFilter': 'extend'}, timeout=5)
    for action in actions:
        rule = action['filter']
        mode = str(rule['evaltype'])
        if evidence is not None:
            evidence.append({'actionid':action['actionid'], 'evaltype':mode,
                'conditions':[{k:str(c.get(k,'')) for k in ('conditiontype','operator')}
                              for c in rule['conditions']]})
        for kind, target in [('2', triggerid), ('1', hostid), ('4', SYNTHETIC_PRIORITY),
                             ('3', event_name)]:
            conditions = [c for c in rule['conditions'] if str(c['conditiontype']) == kind]
            excluded = []
            for c in conditions:
                op, value = str(c['operator']), str(c['value'])
                if kind == '3':
                    # Event name contains a literal. Treat macros and ambiguous matches as possible routes.
                    literal = isinstance(c['value'], str) and value.strip() and not set('{}') & set(value)
                    excluded.append(bool(target and literal and op == '2'
                                         and value.strip().casefold() not in target.casefold()))
                elif kind == '4':
                    # Severity >= threshold (5). Unknown comparisons cannot prove exclusion.
                    excluded.append(op == '5' and value in '012345' and len(value)==1
                                    and target < int(value))
                else:
                    excluded.append(op == '0' and value.isdecimal() and int(value) != int(target))
            if (mode == '1' and any(excluded)) or (mode == '0' and excluded and all(excluded)):
                if evidence is not None:
                    evidence[-1]['excluded_by_conditiontype'] = kind
                break
        else:
            raise RuntimeError('Cannot exclude existing notification action '+action['actionid'])

def safe_alert_error(raw):
    if not raw:
        return ''
    if re.search(r'(?i)password|passwd|authorization|token|secret|credential|bearer|auth\s+(plain|login)', raw):
        return 'Authentication detail withheld'
    raw = re.sub(r'\S+@\S+|https?://\S+|[A-Za-z0-9+/=_-]{24,}', '[redacted]', raw)
    return ' '.join(raw.split())[:300]

def delivery(api, docker, receipt, phase, deadline):
    event = receipt[phase.lower()+'_event']
    ids = receipt['notification_objects']
    subject = f"OPLA {receipt['run_id']} {phase} {event['eventid']}"
    while time.monotonic() < deadline:
        alerts = api.call('alert.get', {'actionids':[ids['actionid']],
            'output':['alertid','actionid','eventid','userid','mediatypeid','clock','status','subject','error','retries']}, timeout=5)
        rows = [dict(r,error=safe_alert_error(r.get('error'))) for r in alerts if r['subject']==subject and
                all(r[k]==ids[k] for k in ('actionid','userid','mediatypeid'))]
        receipt.setdefault('alerts',{})[phase] = rows
        logs = docker('logs', receipt['receiver']['id'])
        receipt['receiver']['stages'] = [s for s in logs.splitlines() if s in
            ('READY','CONNECTED','HELO','EHLO','MAIL','RCPT','DATA','QUIT','ACCEPTED')][-40:]
        messages = [json.loads(line)['smtp'] for line in logs.splitlines()
                    if line.startswith('{"smtp":')]
        receipt['smtp_receipts'] = messages
        if len(rows)>1 or any(str(r['status'])=='2' for r in rows):
            receipt.setdefault('delivery_errors',{})[phase] = (
                'duplicate alerts' if len(rows)>1 else rows[0]['error'] or 'Zabbix status 2 without detail')
            return False
        expected = ['PROBLEM'] if phase=='PROBLEM' else ['PROBLEM','RECOVERY']
        if rows and str(rows[0]['status'])=='1' and len(messages)==len(expected):
            return all(m.get('run_id')==receipt['run_id'] and m.get('phase')==p
                       and m.get('eventid')==receipt[p.lower()+'_event']['eventid']
                       for p,m in zip(expected,messages))
        time.sleep(1)
    receipt.setdefault('delivery_errors',{})[phase]='timeout waiting for matching alert and SMTP receipt'
    return False

def persist(receipt):
    path = Path(receipt['output'])
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(receipt, ensure_ascii=False, indent=2)+'\n').encode()
    temporary = path.with_suffix('.'+receipt['run_id']+'.tmp')
    temporary.write_bytes(data)
    temporary.replace(path)
    Path(str(path)+'.sha256').write_text(hashlib.sha256(data).hexdigest()+'  '+path.name+'\n')

def cleanup(api, docker, receipt, objects, receiver, check_media):
    errors = []
    try:
        persist(receipt)
    except OSError:
        errors.append('receipt')
    for kind, field, ident in objects:
        if not ident:
            continue
        try:
            result = api.call(kind+'.delete',[ident],timeout=5)
            if result[field+'s'] != [ident] or api.call(kind+'.get',{field+'s':[ident],'output':[field]},timeout=5):
                errors.append(kind)
        except Exception:
            errors.append(kind)
    if receiver:
        try:
            docker('rm','-f',receiver)
        except Exception:
            errors.append('receiver')
    if check_media:
        try:
            receipt['persistent_media_unchanged'] = check_media()
            if not receipt['persistent_media_unchanged']:
                errors.append('media baseline')
        except Exception:
            errors.append('media baseline')
    receipt['cleanup_errors'] = errors
    receipt['cleanup'] = 'BLOCKED' if errors else 'PASS'
    receipt['status'] = 'PASS' if all(receipt[k]=='PASS' for k in
        ('cleanup','event_lifecycle','action_delivery')) else 'BLOCKED'

spec=importlib.util.spec_from_file_location('setup',ROOT/'monitoring/setup.py'); setup=importlib.util.module_from_spec(spec); spec.loader.exec_module(setup)
API_URL='http://127.0.0.1:18080/api_jsonrpc.php'; HOST='shalashovzk'; SSH=['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=3','shalashovzk@192.168.78.10']
class ForwardedAPI:
    """Keep JSON-RPC on the private SSH socket, including login and logout."""
    def __init__(self, path):
        self.path = path

    def open(self, request, timeout):
        conn = http.client.HTTPConnection('127.0.0.1', 8080, timeout=timeout)
        try:
            conn.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            conn.sock.settimeout(timeout)
            conn.sock.connect(self.path)
            conn.request('POST', '/api_jsonrpc.php', request.data, dict(request.header_items()))
            response = conn.getresponse()
            if response.status != 200:
                response.close()
                raise RuntimeError(f'Zabbix API HTTP {response.status}')
            with response:
                return BytesIO(response.read(setup.MAX_API_RESPONSE + 1))
        except (OSError, http.client.HTTPException) as exc:
            raise urllib.error.URLError('VM Zabbix API unavailable') from exc
        finally:
            conn.close()

@contextmanager
def api_channel(api):
    with tempfile.TemporaryDirectory(prefix='opla-api-') as directory:
        path = str(Path(directory)/'api.sock')
        cmd = SSH[:-1]+['-NT','-S','none','-o','ExitOnForwardFailure=yes',
                        '-L',path+':127.0.0.1:8080',SSH[-1]]
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        try:
            deadline = time.monotonic()+8
            while proc.poll() is None and not Path(path).is_socket():
                if time.monotonic() >= deadline:
                    raise RuntimeError('SSH API forward timeout')
                time.sleep(.1)
            if proc.poll() is not None:
                raise RuntimeError(f'SSH API forward failed rc={proc.returncode}')
            api.opener = ForwardedAPI(path)
            yield
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

def main():
 with ExitStack() as channel:
  return run_acceptance(channel)

def run_acceptance(channel):
 p=argparse.ArgumentParser(); p.add_argument('--timeout',type=int,default=45); p.add_argument('--user',default='Admin'); p.add_argument('--output',default=None); a=p.parse_args(); run_id=uuid.uuid4().hex[:12]; a.output=a.output or f'release-artifacts/evidence/zabbix-action-{run_id}.json'; groupid=check_media=docker=None; receipt={'status':'BLOCKED','event_lifecycle':'BLOCKED','action_delivery':'NOT_TESTED','scope':'synthetic existing-runtime','run_id':run_id,'cleanup':'NOT_RUN'}; api=setup.API(API_URL); itemid=triggerid=mediaid=actionid=None; uid=None; old_medias=None; receiver=None; receiver_name='opla-synthetic-receiver-'+run_id; sudo_password=''
 try:
  preflight='''import socket
s=socket.create_connection(("127.0.0.1",10051),5); s.close(); print("BRIDGE_PREFLIGHT=PASS")\n'''
  pre=subprocess.run(SSH+['python3','-'],input=preflight,text=True,capture_output=True,timeout=8)
  receipt['bridge_preflight']={'rc':pre.returncode,'stdout':pre.stdout[-500:],'stderr':pre.stderr[-500:]}
  if pre.returncode: raise RuntimeError('Zabbix trapper endpoint unavailable before authentication')
  probe=subprocess.run(SSH+['command','-v','zabbix_sender'],text=True,capture_output=True,timeout=8)
  receipt['zabbix_sender_available']=probe.returncode==0; receipt['zabbix_sender_stderr']=probe.stderr[-500:]
  receipt['api_channel']='private SSH socket -> VM 127.0.0.1:8080'
  try:
   channel.enter_context(api_channel(api))
   version=api.call('apiinfo.version',{},timeout=5)
  except setup.APIUnavailable as exc:
   raise RuntimeError('Zabbix API недоступен через SSH на VM 127.0.0.1:8080') from exc
  if not str(version).startswith('7.0.'): raise RuntimeError('Expected Zabbix 7.0 API')
  receipt['zabbix_version']=version
  password=getpass.getpass('Zabbix password: '); api.auth=api.call('user.login',{'username':a.user,'password':password},timeout=8)
  hosts=api.call('host.get',{'filter':{'host':[HOST]},'output':['hostid']});
  if len(hosts)!=1: raise RuntimeError('expected one existing host')
  hid=hosts[0]['hostid']; key='opla.synthetic.notification.'+run_id
  sudo_password=getpass.getpass('VM sudo password (not saved): ')
  def remote(command, timeout=8, input_text=None):
   if len(command)>=3 and command[:3]==['sudo','-n','docker']:
    command=privileged_docker_args(command)
    input_text=sudo_password+'\n'+(input_text or '')
   return subprocess.run(SSH+[shlex.join(command)],input=input_text,text=True,capture_output=True,timeout=timeout)
  def docker(*args):
   result=remote(['sudo','-n','docker',*args])
   if result.returncode: raise RuntimeError('docker '+args[0]+' failed rc='+str(result.returncode))
   return result.stdout.strip()
  image=remote(['sudo','-n','docker','image','inspect',IMAGE_MANIFEST['image'],'--format={{.Id}}'])
  size=remote(['sudo','-n','docker','image','inspect',IMAGE_MANIFEST['image'],'--format={{.Size}}'])
  if image.returncode or size.returncode: raise RuntimeError('receiver image inspection failed')
  identity=image.stdout.strip(); image_size=size.stdout.strip()
  if identity != IMAGE_MANIFEST['image_id']:
   raise RuntimeError('receiver image ID does not match deploy/notifications/image-manifest.json')
  if int(image_size) != 44658981: raise RuntimeError('receiver image size differs from verified manifest')
  receipt['receiver_image']={'inspect_rc':image.returncode,'identity':identity,'size':int(image_size),'manifest_sha256':IMAGE_MANIFEST['tar_sha256']}
  item_params={'hostid':hid,'name':'TEMP OPLA notification acceptance '+run_id,'key_':key,'type':2,'value_type':4,'delay':'0','history':'1d','status':0,'trapper_hosts':''}
  itemid=api.call('item.create',item_params)['itemids'][0]
  receipt.update({'zabbix_version':version,'host':HOST,'hostid':hid,'itemid':itemid,'key':key,'item_spec':{'type':2,'value_type':4,'status':0,'trapper_hosts':''}})
  # Zabbix API commits immediately, but the server poller may observe a new
  # trapper item only after its configuration-cache refresh.  Confirm the
  # exact item identity before sending and bound the wait.
  ready_deadline=time.monotonic()+min(20,max(5,a.timeout//2)); ready=None
  while time.monotonic()<ready_deadline:
   rows=api.call('item.get',{'itemids':[itemid],'output':['itemid','hostid','key_','type','value_type','status','trapper_hosts']},timeout=5)
   if rows and rows[0].get('hostid')==hid and rows[0].get('key_')==key and rows[0].get('type')=='2' and rows[0].get('value_type')=='4' and rows[0].get('status')=='0':
    ready=rows[0]; break
   time.sleep(1)
  receipt['item_ready']=bool(ready); receipt['item_ready_observed']=ready
  if not ready: raise RuntimeError('temporary trapper item did not become ready before timeout')
  receipt['synthetic_priority']=SYNTHETIC_PRIORITY
  event_name='Synthetic check '+run_id
  receipt['event_name']=event_name
  expr=f'last(/{HOST}/{key})="PROBLEM"'
  triggerid=api.call('trigger.create',{'description':event_name,'event_name':event_name,
      'expression':expr,'priority':SYNTHETIC_PRIORITY,'status':0})['triggerids'][0]
  receipt['triggerid']=triggerid
  receipt['route_checks']=[]
  check_routes(api,hid,triggerid,receipt['route_checks'],event_name=event_name)
  users=api.call('user.get',{'filter':{'username':a.user},'selectMedias':'extend','output':['userid','username']})
  if len(users)!=1:
   users=api.call('user.get',{'search':{'username':a.user},'searchByAny':0,'selectMedias':'extend','output':['userid','username']})
  users=[u for u in users if u.get('username')==a.user]
  if len(users)!=1: raise RuntimeError('expected one exact notification user, found '+str(len(users)))
  admin=users[0]; old_medias=admin.get('medias',[])
  def media_payload(rows):
   fields=('mediatypeid','sendto','active','severity','period')
   return [{k:m[k] for k in fields if k in m} for m in rows]
  old_media_payload=media_payload(old_medias)
  receipt['persistent_media_baseline']={'count':len(old_media_payload),'sha256':hashlib.sha256(json.dumps(old_media_payload,sort_keys=True).encode()).hexdigest()}
  def check_media():
   current=api.call('user.get',{'userids':[admin['userid']],'selectMedias':'extend','output':['userid']},timeout=5)
   return media_payload(current[0]['medias'])==old_media_payload
  groups=api.call('hostgroup.get',{'hostids':[hid],'output':['groupid']})
  roles=api.call('role.get',{'filter':{'type':1},'output':['roleid','type']})
  role=next(r for r in roles if int(r['type'])==1)
  groupid=api.call('usergroup.create',{'name':'TEMP OPLA '+run_id,
      'hostgroup_rights':[{'id':groups[0]['groupid'],'permission':2}]})['usrgrpids'][0]
  receipt['groupid']=groupid
  media={'name':'TEMP OPLA synthetic SMTP receiver '+run_id,'type':0,'smtp_server':'127.0.0.1','smtp_port':25251,'smtp_email':'synthetic@opla.invalid','smtp_helo':'opla.synthetic','smtp_security':0,'smtp_verify_peer':0,'smtp_verify_host':0,'smtp_authentication':0,'message_format':0,'maxattempts':1,'attempt_interval':'1m'}
  media['status']=0
  mediaid=api.call('mediatype.create',media)['mediatypeids'][0]
  temp_name='opla-synthetic-'+run_id; receipt['mediaid']=mediaid; temp_pass='Aa1!'+uuid.uuid4().hex
  temp_user=api.call('user.create',{'username':temp_name,'passwd':temp_pass,'name':'OPLA','surname':'Synthetic','roleid':role['roleid'],'usrgrps':[{'usrgrpid':groupid}],'medias':[{'mediatypeid':mediaid,'sendto':['receiver@opla.invalid'],'active':0,'severity':63,'period':'1-7,00:00-24:00'}]})
  uid=temp_user['userids'][0]; receipt['temporary_user']={'userid':uid,'username':temp_name}
  action=build_action(triggerid,mediaid,uid,run_id)
  actionid=api.call('action.create',action)['actionids'][0]
  receipt['notification_objects']={'mediatypeid':mediaid,'actionid':actionid,'userid':uid}
  servers=docker('ps','-q','--filter','label=com.docker.compose.service=server',
                 '--filter','ancestor=zabbix/zabbix-server-pgsql:alpine-7.0.19').splitlines()
  if len(servers)!=1: raise RuntimeError('expected one Zabbix Server container')
  server=servers[0]
  script=(ROOT/'tools/synthetic-smtp-receiver.py').read_text()
  receipt['receiver_source_sha256']=hashlib.sha256(script.encode()).hexdigest()
  receiver=docker('create','--name',receiver_name,'--network','container:'+server,
      '--read-only','--cap-drop=ALL','--security-opt=no-new-privileges','--user','65532:65532',
      '--entrypoint','python3',identity,'-I','-B','-c',script,'--bind','127.0.0.1',
      '--port','25251','--count','2','--output','-')
  receipt['receiver']={'id':receiver,'server_container':server}
  docker('start',receiver)
  for _ in range(5):
   if 'READY' in docker('logs',receiver).splitlines(): break
   time.sleep(1)
  else: raise RuntimeError('receiver readiness timeout')
  deadline=time.monotonic()+min(90,max(30,a.timeout))
  def send(value):
   record={'host':HOST,'key':key,'value':value,'clock':int(time.time())}
   code='''import json,socket,struct\nRECORD = '''+repr(record)+'''\nb=json.dumps({'request':'sender data','data':[RECORD]}).encode()\nwith socket.create_connection(('127.0.0.1',10051),5) as s:\n s.sendall(b'ZBXD\\x01'+struct.pack('<Q',len(b))+b); h=s.recv(13); n=struct.unpack('<Q',h[5:])[0]; print(s.recv(n).decode())\n'''
   p=subprocess.run(SSH+['python3','-'],input=code,text=True,capture_output=True,timeout=8); out={'method':'monitoring.bridge.protocol','rc':p.returncode,'stdout':p.stdout[-1000:],'stderr':p.stderr[-1000:]}
   try:
    ack=json.loads(p.stdout.strip().splitlines()[-1]); out['server_ack']=ack; out['accepted']=p.returncode==0 and ack.get('response')=='success' and bool(re.match(r'^processed: 1; failed: 0; total: 1(?:;|$)',ack.get('info','')))
   except (ValueError,IndexError): out['accepted']=False
   return out
  attempts=[]; retry_deadline=deadline-15
  while True:
   attempts.append(send('PROBLEM'))
   if attempts[-1].get('accepted') or time.monotonic()>=retry_deadline: break
   if not re.match(r'^processed: 0; failed: 1; total: 1(?:;|$)',attempts[-1].get('server_ack',{}).get('info','')): break
   time.sleep(1)
  receipt['problem_send']=attempts[-1]; receipt['problem_send_attempts']=attempts
  if not receipt['problem_send'].get('accepted'): receipt['status']='BLOCKED'; receipt['event_lifecycle']='BLOCKED'; return 2
  while time.monotonic()<deadline:
   ev=api.call('event.get',{'objectids':[triggerid],'value':1,'output':['eventid','clock','value'],'sortfield':'clock','sortorder':'DESC','limit':1},timeout=5)
   if ev: receipt['problem_event']=ev[0]; break
   time.sleep(2)
  if 'problem_event' not in receipt: receipt['status']='BLOCKED'; receipt['event_lifecycle']='BLOCKED'; return 2
  receipt['action_delivery']='BLOCKED'
  problem_ok=False
  try:
   problem_ok=delivery(api,docker,receipt,'PROBLEM',min(deadline-10,time.monotonic()+15))
  finally:
   receipt['recovery_send']=send('RECOVERY')
  if not receipt['recovery_send']['accepted']: return 2
  deadline=max(deadline,time.monotonic()+6)
  while time.monotonic()<deadline:
   ev=api.call('event.get',{'objectids':[triggerid],'value':0,'output':['eventid','clock','value'],'sortfield':'clock','sortorder':'DESC','limit':1},timeout=5)
   if ev: receipt['recovery_event']=ev[0]; break
   time.sleep(2)
  receipt['event_lifecycle']='PASS' if 'problem_event' in receipt and 'recovery_event' in receipt else 'BLOCKED'
  if receipt['event_lifecycle']=='PASS':
   recovery_ok=delivery(api,docker,receipt,'RECOVERY',deadline)
   if problem_ok and recovery_ok: receipt['action_delivery']='PASS'
 except (RuntimeError, OSError, subprocess.SubprocessError, ValueError, LookupError, StopIteration) as exc:
  if not isinstance(exc,RuntimeError): exc=RuntimeError(type(exc).__name__)
  receipt['error']=str(exc).replace(sudo_password,'[redacted]') if sudo_password else str(exc)
 finally:
  receipt['output']=str(a.output)
  cleanup(api,docker,receipt,[
   ('action','actionid',actionid),('user','userid',uid),('usergroup','usrgrpid',groupid),
   ('mediatype','mediatypeid',mediaid),('trigger','triggerid',triggerid),('item','itemid',itemid)
  ],receiver,check_media)
  try:
   if api.auth: api.call('user.logout',[],timeout=5)
  except Exception: pass
  channel.close()
  persist(receipt)
  print(json.dumps(receipt,ensure_ascii=False,indent=2))
 return 0 if receipt['status']=='PASS' and receipt['cleanup']=='PASS' else 2
if __name__=='__main__':
 try: raise SystemExit(main())
 except Exception as exc: print(json.dumps({'status':'BLOCKED','reason':type(exc).__name__+': '+str(exc)}),file=sys.stderr); raise SystemExit(2)
