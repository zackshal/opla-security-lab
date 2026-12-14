#!/usr/bin/env python3
"""Loopback-only SMTP fixture for synthetic PROBLEM/RECOVERY receipts."""
import argparse, json, socketserver, time
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.wfile.write(b'220 synthetic OPLA receiver\r\n'); data=b''
        while True:
            line=self.rfile.readline(4096)
            if not line: return
            cmd=line.upper()
            if cmd.startswith((b'EHLO',b'HELO')): self.wfile.write(b'250 synthetic\r\n')
            elif cmd.startswith(b'MAIL') or cmd.startswith(b'RCPT'): self.wfile.write(b'250 ok\r\n')
            elif cmd.startswith(b'DATA'):
                self.wfile.write(b'354 go\r\n')
                while True:
                    x=self.rfile.readline(1048576)
                    if x in (b'.\r\n',b'.\n',b''): break
                    data+=x
                self.server.receipts.append({'timestamp':time.time(),'synthetic_marker':b'OPLA' in data,'bytes':len(data)})
                self.wfile.write(b'250 accepted\r\n')
            elif cmd.startswith(b'QUIT'): self.wfile.write(b'221 bye\r\n'); return
            else: self.wfile.write(b'250 ok\r\n')
class Server(socketserver.TCPServer): allow_reuse_address=True
def main():
    p=argparse.ArgumentParser(); p.add_argument('--bind',default='127.0.0.1'); p.add_argument('--port',type=int,default=25251); p.add_argument('--count',type=int,default=2); p.add_argument('--output',required=True); a=p.parse_args()
    with Server((a.bind,a.port),Handler) as s:
        s.receipts=[]; s.timeout=1; deadline=time.time()+30
        while len(s.receipts)<a.count and time.time()<deadline: s.handle_request()
        with open(a.output,'w') as f: json.dump({'status':'PASS' if len(s.receipts)==a.count else 'BLOCKED','count':len(s.receipts),'expected':a.count,'receipts':s.receipts},f)
    return 0 if len(s.receipts)==a.count else 2
if __name__=='__main__': raise SystemExit(main())
