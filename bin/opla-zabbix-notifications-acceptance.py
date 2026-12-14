#!/usr/bin/env python3
"""Bounded synthetic Zabbix PROBLEM/RECOVERY harness for existing-runtime."""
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
 operation={'operationtype':0,'opmessage':{'default_msg':0,'mediatypeid':mediaid,'subject':'[OPLA synthetic] {EVENT.NAME}','message':'OPLA SYNTHETIC EVENT {EVENT.ID} {EVENT.VALUE}'},'opmessage_usr':[{'userid':userid}]}
 return {'name':'TEMP OPLA synthetic notification action '+run_id,'eventsource':0,'status':0,'esc_period':'1m','filter':{'evaltype':0,'conditions':[{'conditiontype':3,'operator':2,'value':str(triggerid)}]},'operations':[operation],'recovery_operations':[operation]}
spec=importlib.util.spec_from_file_location('setup',ROOT/'monitoring/setup.py'); setup=importlib.util.module_from_spec(spec); spec.loader.exec_module(setup)
API_URL='http://127.0.0.1:18080/api_jsonrpc.php'; HOST='shalashovzk'; SSH=['ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=3','shalashovzk@192.168.78.10']
def main():
 p=argparse.ArgumentParser(); p.add_argument('--timeout',type=int,default=45); p.add_argument('--user',default='Admin'); p.add_argument('--output',default='release-artifacts/evidence/zabbix-notifications-acceptance.json'); a=p.parse_args(); run_id=uuid.uuid4().hex[:12]; start=time.time(); receipt={'status':'BLOCKED','event_lifecycle':'BLOCKED','action_delivery':'NOT_TESTED','scope':'synthetic existing-runtime','run_id':run_id,'cleanup':'NOT_RUN'}; api=setup.API(API_URL); itemid=triggerid=mediaid=actionid=None; uid=None; old_medias=None; receiver=None; receiver_name='opla-synthetic-receiver-'+run_id; sudo_password=''
 try:
  preflight='''import socket
s=socket.create_connection(("127.0.0.1",10051),5); s.close(); print("BRIDGE_PREFLIGHT=PASS")\n'''
  pre=subprocess.run(SSH+['python3','-'],input=preflight,text=True,capture_output=True,timeout=8)
  receipt['bridge_preflight']={'rc':pre.returncode,'stdout':pre.stdout[-500:],'stderr':pre.stderr[-500:]}
  if pre.returncode: raise RuntimeError('Zabbix trapper endpoint unavailable before authentication')
  probe=subprocess.run(SSH+['command','-v','zabbix_sender'],text=True,capture_output=True,timeout=8)
  receipt['zabbix_sender_available']=probe.returncode==0; receipt['zabbix_sender_stderr']=probe.stderr[-500:]
  version=api.call('apiinfo.version',{},timeout=5); password=getpass.getpass('Zabbix password: '); api.auth=api.call('user.login',{'username':a.user,'password':password},timeout=8)
  hosts=api.call('host.get',{'filter':{'host':[HOST]},'output':['hostid']});
  if len(hosts)!=1: raise RuntimeError('expected one existing host')
  hid=hosts[0]['hostid']; key='opla.synthetic.notification.'+run_id
  sudo_password=getpass.getpass('VM sudo password (not saved): ')
  def remote(command, timeout=8, input_text=None):
   if len(command)>=3 and command[:3]==['sudo','-n','docker']:
    command=privileged_docker_args(command)
    input_text=sudo_password+'\n'+(input_text or '')
   return subprocess.run(SSH+command,input=input_text,text=True,capture_output=True,timeout=timeout)
  image=remote(['sudo','-n','docker','image','inspect','opla/synthetic-smtp-receiver:20261214','--format={{.Id}}'])
  size=remote(['sudo','-n','docker','image','inspect','opla/synthetic-smtp-receiver:20261214','--format={{.Size}}'])
  if image.returncode or size.returncode: raise RuntimeError('receiver image unavailable: '+(image.stderr+size.stderr)[-300:])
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
  expr=f'last(/{HOST}/{key})="PROBLEM"'; triggerid=api.call('trigger.create',{'description':'TEMP OPLA PROBLEM/RECOVERY notification acceptance '+run_id,'expression':expr,'priority':2,'status':0})['triggerids'][0]
  receipt['triggerid']=triggerid
  users=api.call('user.get',{'filter':{'username':a.user},'selectMedias':'extend','output':['userid','username','roleid','usrgrps']})
  if len(users)!=1:
   users=api.call('user.get',{'search':{'username':a.user},'searchByAny':0,'selectMedias':'extend','output':['userid','username','roleid','usrgrps']})
  users=[u for u in users if u.get('username')==a.user]
  if len(users)!=1: raise RuntimeError('expected one exact notification user, found '+str(len(users)))
  admin=users[0]; old_medias=admin.get('medias',[])
  def media_payload(rows):
   fields=('mediatypeid','sendto','active','severity','period')
   return [{k:m[k] for k in fields if k in m} for m in rows]
  old_media_payload=media_payload(old_medias)
  receipt['persistent_media_baseline']={'count':len(old_media_payload),'sha256':hashlib.sha256(json.dumps(old_media_payload,sort_keys=True).encode()).hexdigest()}
  media={'name':'TEMP OPLA synthetic SMTP receiver '+run_id,'type':0,'smtp_server':'127.0.0.1','smtp_port':25251,'smtp_email':'synthetic@opla.invalid','smtp_helo':'opla.synthetic','smtp_security':0,'smtp_verify_peer':0,'smtp_verify_host':0,'smtp_authentication':0,'message_format':0,'maxattempts':1,'attempt_interval':'1m'}
  mediaid=api.call('mediatype.create',media)['mediatypeids'][0]
  temp_name='opla-synthetic-'+run_id; temp_pass=uuid.uuid4().hex
  temp_user=api.call('user.create',{'username':temp_name,'passwd':temp_pass,'name':'OPLA','surname':'Synthetic','roleid':admin.get('roleid'),'usrgrps':admin.get('usrgrps',[]),'medias':[{'mediatypeid':mediaid,'sendto':['receiver@opla.invalid'],'active':0,'severity':63,'period':'1-7,00:00-24:00'}]})
  uid=temp_user['userids'][0]; receipt['temporary_user']={'userid':uid,'username':temp_name}
  action=build_action(triggerid,mediaid,uid,run_id)
  actionid=api.call('action.create',action)['actionids'][0]
  receipt['notification_objects']={'mediatypeid':mediaid,'actionid':actionid,'user':'temporary media restored after run'}
  server_probe=remote(['sudo','-n','docker','ps','-qf','name=server']); server=server_probe.stdout.strip().splitlines()[0] if server_probe.stdout.strip() else ''
  if not server: raise RuntimeError('Zabbix server container unavailable')
  start_receiver=remote(['sudo','-n','docker','run','-d','--name',receiver_name,'--network','container:'+server,'--tmpfs','/evidence:uid=65532,gid=65532,mode=700','opla/synthetic-smtp-receiver:20261214','--bind','127.0.0.1','--port','25251','--count','2','--output','/evidence/receipt.json'])
  if start_receiver.returncode: raise RuntimeError('receiver start failed: '+start_receiver.stderr[-300:])
  receiver=True; receipt['receiver']={'status':'STARTED','container':receiver_name,'server_container':server}
  def send(value):
   record={'host':HOST,'key':key,'value':value,'clock':int(time.time())}
   code='''import json,socket,struct\nRECORD = '''+repr(record)+'''\nb=json.dumps({'request':'sender data','data':[RECORD]}).encode()\nwith socket.create_connection(('127.0.0.1',10051),5) as s:\n s.sendall(b'ZBXD\\x01'+struct.pack('<Q',len(b))+b); h=s.recv(13); n=struct.unpack('<Q',h[5:])[0]; print(s.recv(n).decode())\n'''
   p=subprocess.run(SSH+['python3','-'],input=code,text=True,capture_output=True,timeout=8); out={'method':'monitoring.bridge.protocol','rc':p.returncode,'stdout':p.stdout[-1000:],'stderr':p.stderr[-1000:]}
   try:
    ack=json.loads(p.stdout.strip().splitlines()[-1]); out['server_ack']=ack; out['accepted']=ack.get('response')=='success' and 'failed: 0' in ack.get('info','')
   except (ValueError,IndexError): out['accepted']=False
   return out
  attempts=[]; retry_deadline=time.monotonic()+min(20,max(5,a.timeout//2))
  while True:
   attempts.append(send('PROBLEM'))
   if attempts[-1].get('accepted') or time.monotonic()>=retry_deadline: break
   time.sleep(1)
  receipt['problem_send']=attempts[-1]; receipt['problem_send_attempts']=attempts
  if not receipt['problem_send'].get('accepted'): receipt['status']='BLOCKED'; receipt['event_lifecycle']='BLOCKED'; return 2
  deadline=start+a.timeout
  while time.time()<deadline:
   ev=api.call('event.get',{'objectids':[triggerid],'value':1,'output':['eventid','clock','value'],'sortfield':'clock','sortorder':'DESC','limit':1},timeout=5)
   if ev: receipt['problem_event']=ev[0]; break
   time.sleep(2)
  if 'problem_event' not in receipt: receipt['status']='BLOCKED'; receipt['event_lifecycle']='BLOCKED'; return 2
  receipt['recovery_send']=send('RECOVERY')
  while time.time()<deadline:
   ev=api.call('event.get',{'objectids':[triggerid],'value':0,'output':['eventid','clock','value'],'sortfield':'clock','sortorder':'DESC','limit':1},timeout=5)
   if ev: receipt['recovery_event']=ev[0]; break
   time.sleep(2)
  receipt['event_lifecycle']='PASS' if 'problem_event' in receipt and 'recovery_event' in receipt else 'BLOCKED'
  if receiver:
   receipt_deadline=time.monotonic()+min(20,max(5,a.timeout//2)); rr=None
   while time.monotonic()<receipt_deadline:
    probe=remote(['sudo','-n','docker','exec',receiver_name,'test','-s','/evidence/receipt.json'],timeout=5)
    if probe.returncode==0:
     rr=remote(['sudo','-n','docker','exec',receiver_name,'cat','/evidence/receipt.json']); break
    time.sleep(.5)
   if rr is None: receipt['receiver_receipt_error']='delivery receipt timeout'
   try: receipt['receiver_receipt']=json.loads(rr.stdout); receipt['action_delivery']='PASS' if receipt['receiver_receipt'].get('status')=='PASS' and receipt['receiver_receipt'].get('count')==2 else 'BLOCKED'
   except (AttributeError,ValueError,TypeError): receipt['action_delivery']='BLOCKED'; receipt['receiver_receipt_error']=receipt.get('receiver_receipt_error',rr.stderr[-300:] if rr else 'receipt unavailable')
  receipt['status']='PASS' if receipt['event_lifecycle']=='PASS' and receipt['action_delivery']=='PASS' else 'BLOCKED'
 finally:
  try:
   if receiver: remote(['sudo','-n','docker','stop',receiver_name],timeout=8); remote(['sudo','-n','docker','rm',receiver_name],timeout=8)
   if old_medias is not None:
    restored=api.call('user.get',{'userids':[admin['userid']],'selectMedias':'extend','output':['userid']},timeout=5)[0].get('medias',[])
    receipt['persistent_media_restored']=(hashlib.sha256(json.dumps(media_payload(restored),sort_keys=True).encode()).hexdigest()==receipt['persistent_media_baseline']['sha256'])
   if uid: api.call('user.delete',[uid],timeout=5)
   if actionid: api.call('action.delete',[actionid],timeout=5)
   if mediaid: api.call('mediatype.delete',[mediaid],timeout=5)
   if triggerid: api.call('trigger.delete',[triggerid],timeout=5)
   if itemid: api.call('item.delete',[itemid],timeout=5)
   receipt['cleanup']='PASS'
  except Exception as exc: receipt['cleanup']='BLOCKED:'+type(exc).__name__
  try: api.call('user.logout',[],timeout=5)
  except Exception: pass
  Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n'); print(json.dumps(receipt,ensure_ascii=False,indent=2))
 return 0 if receipt['status']=='PASS' and receipt['cleanup']=='PASS' else 2
if __name__=='__main__':
 try: raise SystemExit(main())
 except Exception as exc: print(json.dumps({'status':'BLOCKED','reason':type(exc).__name__+': '+str(exc)}),file=sys.stderr); raise SystemExit(2)
