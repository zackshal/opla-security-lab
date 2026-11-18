#!/usr/bin/env python3
"""Loopback-only SMTP fixture for synthetic PROBLEM/RECOVERY receipts."""
import email, email.policy, re
import argparse, json, socketserver, time
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        print('CONNECTED',flush=True)
        self.wfile.write(b'220 synthetic OPLA receiver\r\n'); data=b''; self.connection.settimeout(5)
        while True:
            line=self.rfile.readline(4096)
            if not line: return
            cmd=line.upper()
            verb=cmd.split(None,1)[:1]
            if verb and verb[0] in (b'EHLO',b'HELO',b'MAIL',b'RCPT',b'DATA',b'QUIT'):
                print(verb[0].decode('ascii'),flush=True)
            if cmd.startswith((b'EHLO',b'HELO')): self.wfile.write(b'250 synthetic\r\n')
            elif cmd.startswith(b'MAIL') or cmd.startswith(b'RCPT'): self.wfile.write(b'250 ok\r\n')
            elif cmd.startswith(b'DATA'):
                self.wfile.write(b'354 go\r\n')
                data=b''
                while True:
                    x=self.rfile.readline(1048576)
                    if not x or len(data)+len(x)>65536: return
                    if x in (b'.\r\n',b'.\n'): break
                    data+=x
                msg=email.message_from_bytes(data,policy=email.policy.default)
                subject=str(msg.get('Subject',''))
                match=re.fullmatch(r'OPLA ([0-9a-f]{12}) (PROBLEM|RECOVERY) ([0-9]+)',subject)
                row={'timestamp':time.time(),'synthetic_marker':b'OPLA' in data,'bytes':len(data)}
                if match:
                    row.update(run_id=match[1],phase=match[2],eventid=match[3])
                self.server.receipts.append(row)
                print(json.dumps({'smtp':row}),flush=True)
                self.wfile.write(b'250 accepted\r\n')
                print('ACCEPTED',flush=True)
            elif cmd.startswith(b'QUIT'): self.wfile.write(b'221 bye\r\n'); return
            else: self.wfile.write(b'250 ok\r\n')
class Server(socketserver.TCPServer): allow_reuse_address=True
def main():
    p=argparse.ArgumentParser(); p.add_argument('--bind',default='127.0.0.1'); p.add_argument('--port',type=int,default=25251); p.add_argument('--count',type=int,default=2); p.add_argument('--output',required=True); a=p.parse_args()
    with Server((a.bind,a.port),Handler) as s:
        s.receipts=[]; s.timeout=1; deadline=time.time()+120
        print('READY',flush=True)
        while len(s.receipts)<a.count and time.time()<deadline: s.handle_request()
        result={'status':'PASS' if len(s.receipts)==a.count else 'BLOCKED','count':len(s.receipts),'expected':a.count,'receipts':s.receipts}
        if a.output=='-': print(json.dumps(result),flush=True)
        else:
            with open(a.output,'w') as f: json.dump(result,f)
    return 0 if len(s.receipts)==a.count else 2
if __name__=='__main__': raise SystemExit(main())
