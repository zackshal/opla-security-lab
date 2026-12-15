import unittest
import importlib.util
from unittest.mock import Mock
from pathlib import Path
spec=importlib.util.spec_from_file_location('notification_harness',Path(__file__).parents[1]/'bin/opla-zabbix-notifications-acceptance.py')
harness=importlib.util.module_from_spec(spec); spec.loader.exec_module(harness)
import json, shlex, tempfile, subprocess, sys
from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

class NotificationHarnessRegression(unittest.TestCase):
    def smtp_delivery(self, subject):
        """Exercise the actual receiver without binding a network listener."""
        import socket, smtplib, threading
        from email.message import EmailMessage
        spec=importlib.util.spec_from_file_location('receiver',harness.ROOT/'tools/synthetic-smtp-receiver.py')
        receiver=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(receiver)
        message=EmailMessage()
        message['From']='synthetic@opla.invalid'
        message['To']='receiver@opla.invalid'
        message['Subject']=subject
        message.set_content(subject)
        sink=Mock(receipts=[])
        client,server=socket.socketpair()
        with client,server,redirect_stdout(StringIO()) as logs:
            client.settimeout(3)
            thread=threading.Thread(target=receiver.Handler,args=(server,None,sink))
            thread.start()
            smtp=smtplib.SMTP(local_hostname='localhost')
            smtp.sock=client
            with smtp:
                self.assertEqual(smtp.getreply()[0],220)
                self.assertEqual(smtp.send_message(message),{})
            thread.join(3)
            self.assertFalse(thread.is_alive())
        lines=logs.getvalue().splitlines()
        self.assertIn('ACCEPTED',lines)
        self.assertNotIn('receiver@opla.invalid',logs.getvalue())
        row=json.loads(next(line for line in lines if line.startswith('{"smtp":')))['smtp']
        self.assertEqual(sink.receipts,[row])
        self.assertGreater(row['bytes'],0)
        return row

    def simulate(self, failure='', bad=False):
        self.created = {}
        self.removed = []
        self.messages = []
        self.sends = []
        self.commands = []
        ids = {'item':'itemid','trigger':'triggerid','usergroup':'usrgrpid',
               'mediatype':'mediatypeid','user':'userid','action':'actionid'}
        def rpc(req, **kw):
            body=json.loads(req.data)
            method,p=body['method'],body['params']
            kind,op=method.split('.')
            if method==failure:
                response={'error':{'code':-32602,'message':'Invalid params','data':'operator'}}
            else:
                result=[]
                if op=='create':
                    if kind=='trigger':
                        self.assertEqual(p['priority'],1)
                        self.assertEqual(p['event_name'],p['description'])
                        self.trigger_name=p['event_name']
                    ident=str(101+len(self.created))
                    self.created[kind]=ident
                    result={ids[kind]+'s':[ident]}
                    if kind=='item': self.item=p
                    if kind=='action': self.action=p
                elif op=='delete':
                    self.assertEqual(p,[self.created[kind]])
                    self.removed.append(kind)
                    result={ids[kind]+'s':p}
                elif method=='apiinfo.version': result='7.0.19'
                elif method=='user.login': result='fake-token'
                elif kind=='action' and 'selectFilter' in p:
                    result=[{'actionid':'7','filter':{'evaltype':'1','conditions':[
                        {'conditiontype':'0','operator':'0','value':'8'},
                        {'conditiontype':'4','operator':'5','value':'2'}]}},
                        {'actionid':'8','filter':{'evaltype':'0','conditions':[
                            {'conditiontype':'3','operator':'2','value':'previous fixture'}]}}]
                elif kind=='host': result=[{'hostid':'7'}]
                elif kind=='hostgroup': result=[{'groupid':'8'}]
                elif kind=='role': result=[{'roleid':'9','type':'1'}]
                elif kind=='user' and 'selectMedias' in p:
                    result=[{'userid':'1','username':'Admin','medias':[]}]
                elif kind=='item' and 'item' not in self.removed:
                    result=[{k:str(v) for k,v in self.item.items()}]
                elif kind=='event':
                    result=[{'eventid':str(12-p['value']),'clock':'123','value':str(p['value'])}]
                elif kind=='alert':
                    phase=self.sends[-1]
                    opkey='operations' if phase=='PROBLEM' else 'recovery_operations'
                    subject=self.action[opkey][0]['opmessage']['subject']
                    subject=subject.replace('{EVENT.ID}','11').replace('{EVENT.RECOVERY.ID}','12')
                    _,run,phase,eid=subject.split()
                    self.messages.append(self.smtp_delivery(subject.rsplit(' ',1)[0]+' 99' if bad else subject))
                    result=[dict(subject=subject,actionid=self.created['action'],userid=self.created['user'],
                                 mediatypeid=self.created['mediatype'],status='1',eventid=eid,alertid=eid,clock='123')]
                response={'result':result}
            mock=unittest.mock.MagicMock()
            mock.__enter__.return_value.read.return_value=json.dumps(response).encode()
            return mock

        def run(args,**kw):
            self.assertNotIn('fake-secret',' '.join(args))
            out=''
            if args[-1]=='-':
                if 'RECORD =' in kw['input']:
                    self.sends.append('PROBLEM' if 'PROBLEM' in kw['input'] else 'RECOVERY')
                    out=json.dumps(dict(response='success',info='processed: 1; failed: 0; total: 1'))
            elif args[-1]=='zabbix_sender':
                return subprocess.CompletedProcess(args,127,'','')
            else:
                cmd=shlex.split(args[-1])
                self.assertEqual(cmd[:5],['sudo','-S','-p','OPLA_SUDO_PROMPT','docker'])
                self.assertEqual(kw['input'],'fake-secret\n')
                self.commands.append(cmd[5])
                if cmd[5]==failure: return subprocess.CompletedProcess(args,1,'','')
                if cmd[5]=='image':
                    out={'--format={{.Id}}':harness.IMAGE_MANIFEST['image_id'],'--format={{.Size}}':'44658981'}[cmd[-1]]
                if cmd[5]=='ps': out='abc123'
                if cmd[5]=='create': out='def123'
                if cmd[5]=='logs': out='READY\n'+'\n'.join(json.dumps({'smtp':m}) for m in self.messages)
            return subprocess.CompletedProcess(args,0,out,'')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'result.json'
            with patch.object(harness,'api_channel',return_value=unittest.mock.MagicMock()), patch.object(sys,'argv',['test','--output',str(path)]), patch.object(
                    harness.setup.urllib.request.OpenerDirector,'open',side_effect=rpc), patch.object(
                    harness.getpass,'getpass',return_value='fake-secret'), patch.object(
                    harness.subprocess,'run',side_effect=run), redirect_stdout(StringIO()):
                rc=harness.main()
            self.assertNotIn('fake-secret',path.read_text())
            receipt=json.loads(path.read_text())
            self.assertEqual(rc==0,receipt['status']=='PASS')
            return receipt

    def test_delivery(self):
        r=self.simulate()
        self.assertEqual(r['status'],'PASS',r)
        self.assertEqual(r['event_name'],self.trigger_name)
        self.assertEqual(r['route_checks'][1]['excluded_by_conditiontype'],'3')
        self.assertNotIn('previous fixture',json.dumps(r))
        self.assertFalse(r['zabbix_sender_available'])
        self.assertEqual(self.action['filter']['conditions'],[dict(conditiontype=2,operator=0,value=self.created['trigger'])])
        for key in ('operations','recovery_operations'):
            op,=self.action[key]
            self.assertEqual(op['opmessage_usr'],[{'userid':self.created['user']}])
            self.assertEqual(op['opmessage']['mediatypeid'],self.created['mediatype'])
        self.assertEqual([m['eventid'] for m in r['smtp_receipts']],['11','12'])
        self.assertEqual(self.commands[-1],'rm')

    def test_forward_lifetime(self):
        api=harness.setup.API(harness.API_URL)
        with patch.object(subprocess,'Popen') as launch, patch.object(Path,'is_socket',return_value=True):
            process=launch.return_value
            process.poll.return_value=None
            with harness.api_channel(api):
                args=launch.call_args.args[0]
                self.assertIn('StrictHostKeyChecking=yes',args)
                self.assertEqual(args[args.index('-L')+1],api.opener.path+':127.0.0.1:8080')
                self.assertEqual(launch.call_args.kwargs['stdin'],subprocess.DEVNULL)
            process.terminate.assert_called_once()
            process.wait.assert_called_once()

    def test_private_api_transport(self):
        import socketserver, threading
        from http.server import BaseHTTPRequestHandler
        methods=[]
        class Handler(BaseHTTPRequestHandler):
            protocol_version='HTTP/1.1'
            def log_message(self,*args): pass
            def do_POST(self):
                body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                methods.append((self.path,body['method']))
                payload=b'{"jsonrpc":"2.0","id":1,"result":"7.0.19"}'
                self.send_response(200)
                self.send_header('Content-Length',str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
        with tempfile.TemporaryDirectory() as d:
            path=d+'/api.sock'
            with socketserver.UnixStreamServer(path,Handler) as server:
                server.timeout=2
                worker=threading.Thread(target=server.handle_request)
                worker.start()
                api=harness.setup.API(harness.API_URL)
                api.opener=harness.ForwardedAPI(path)
                self.assertEqual(api.call('apiinfo.version',{},timeout=2),'7.0.19')
                worker.join(3)
                self.assertEqual(methods,[('/api_jsonrpc.php','apiinfo.version')])

    def test_failed_forward_no_password(self):
        with tempfile.TemporaryDirectory() as d, patch.object(sys,'argv',['test','--output',d+'/r.json']), patch.object(
                subprocess,'run',return_value=subprocess.CompletedProcess([],0,'','')), patch.object(
                subprocess,'Popen') as launch, patch.object(harness.getpass,'getpass') as prompt, redirect_stdout(StringIO()):
            launch.return_value.poll.return_value=255
            self.assertEqual(harness.main(),2)
            prompt.assert_not_called()
            self.assertIn('SSH API forward failed',json.loads(Path(d+'/r.json').read_text())['error'])

    def test_wrong_event(self):
        self.assertEqual(self.simulate(bad=True)['action_delivery'],'BLOCKED')

    def test_failed_alerts_keep_safe_reasons(self):
        api=Mock()
        ids=dict(actionid='9',userid='5',mediatypeid='74')
        receipt=dict(run_id='69a7e83abde1',notification_objects=ids,receiver={'id':'fixture'})
        for phase,eid in [('PROBLEM','45'),('RECOVERY','46')]:
            receipt[phase.lower()+'_event']={'eventid':eid}
            api.call.return_value=[dict(ids,eventid=eid,status='2',retries='1',
                subject=f"OPLA 69a7e83abde1 {phase} {eid}",
                error='Connection refused for private@example.invalid')]
            self.assertFalse(harness.delivery(api,Mock(return_value='READY\n'),receipt,
                                              phase,harness.time.monotonic()+3))
            self.assertIn('error',api.call.call_args.args[1]['output'])
            self.assertIn('Connection refused',receipt['delivery_errors'][phase])
        self.assertNotIn('private@example',json.dumps(receipt))
        self.assertNotIn('abc',harness.safe_alert_error('password: abc'))
        self.assertEqual(receipt['smtp_receipts'],[])

    def test_event_name_overlap_and_unknown_filters_block(self):
        for op,value in [('2','check'),('2','SYNTHETIC'),('2',''),('2','{$FILTER}'),
                         ('2',None),('3','unrelated')]:
            with self.subTest(op=op,value=value):
                api=Mock()
                api.call.return_value=[{'actionid':'8','filter':{'evaltype':'0','conditions':[
                    {'conditiontype':'3','operator':'2','value':'other'},
                    {'conditiontype':'3','operator':op,'value':value}]}}]
                with self.assertRaisesRegex(RuntimeError,'action 8'):
                    harness.check_routes(api,'1','2',event_name='Synthetic check 123')

    def test_existing_broad_action_blocks_send(self):
        api=Mock()
        api.call.return_value=[{'actionid':'8','filter':{'evaltype':'0','conditions':[]}}]
        with self.assertRaisesRegex(RuntimeError,'action 8'):
            harness.check_routes(api,'1','2')

    def test_severity_cannot_exclude_matching_or_unknown_routes(self):
        for mode,threshold in [('1','1'),('1','0'),('2','2'),('3','2'),('1','invalid')]:
            with self.subTest(mode=mode,threshold=threshold):
                api=Mock()
                api.call.return_value=[{'actionid':'7','filter':{'evaltype':mode,'conditions':[
                    {'conditiontype':'0','operator':'0','value':'8'},
                    {'conditiontype':'4','operator':'5','value':threshold}]}}]
                with self.assertRaisesRegex(RuntimeError,'action 7'):
                    harness.check_routes(api,'1','2')

    def test_existing_action_for_another_trigger(self):
        api=Mock()
        api.call.return_value=[{'actionid':'8','filter':{'evaltype':'0','conditions':[
            {'conditiontype':'2','operator':'0','value':'3'}]}}]
        harness.check_routes(api,'1','2')

    def test_failures(self):
        for method in ('item.create','trigger.create','usergroup.create','user.create',
                       'mediatype.create','action.create','create','start','logs','alert.get'):
            with self.subTest(method=method):
                r=self.simulate(method)
                self.assertEqual(r['status'],'BLOCKED')
                self.assertEqual(set(self.removed),set(self.created))
                if method=='action.create': self.assertIn('-32602',r['error'])
                if method=='alert.get': self.assertEqual(self.sends,['PROBLEM','RECOVERY'])

    def test_cleanup_continues(self):
        for method in ('action.delete','user.delete','usergroup.delete','mediatype.delete',
                       'trigger.delete','item.delete','rm'):
            with self.subTest(method=method):
                r=self.simulate(method)
                self.assertEqual(r['status'],'BLOCKED')
                self.assertEqual(r['cleanup'],'BLOCKED')
                self.assertEqual(self.commands[-1],'rm')
                self.assertGreaterEqual(len(self.removed),5)

    def test_smtp_protocol_without_network(self):
        from io import BytesIO
        spec=importlib.util.spec_from_file_location('receiver',harness.ROOT/'tools/synthetic-smtp-receiver.py')
        receiver=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(receiver)
        handler=object.__new__(receiver.Handler)
        handler.server=Mock(receipts=[])
        handler.connection=Mock()
        handler.wfile=BytesIO()
        handler.rfile=BytesIO(b'EHLO local\r\nDATA\r\nSubject: OPLA abc123456789 PROBLEM 11\r\n\r\n.\r\n'
                              b'DATA\r\nSubject: OPLA abc123456789 RECOVERY 12\r\n\r\n.\r\nQUIT\r\n')
        with redirect_stdout(StringIO()):
            handler.handle()
        self.assertEqual([(r['phase'],r['eventid']) for r in handler.server.receipts],
                         [('PROBLEM','11'),('RECOVERY','12')])
        self.assertEqual(handler.wfile.getvalue().count(b'250 accepted'),2)
