#!/usr/bin/env python3
"""Restricted loopback SMTP relay, compatible with Python 3.13."""
import hashlib, json, logging, os, smtplib, socketserver, time
CONFIG=os.environ.get('OPLA_RELAY_CONFIG',os.path.join(os.environ.get('CREDENTIALS_DIRECTORY','/run/credentials'),'relay.json'))
STATE=os.environ.get('OPLA_RELAY_STATE','/var/lib/opla-smtp-relay/dedup.json')
LOG=os.environ.get('OPLA_RELAY_LOG','/var/log/opla-smtp-relay/relay.log')
def load():
    with open(CONFIG,encoding='utf-8') as f: c=json.load(f)
    for k in ('sender','recipient','gmail_user','gmail_app_password'):
        if not c.get(k): raise ValueError('incomplete relay configuration')
        if any(x in str(c[k]) for x in ('\r','\n')): raise ValueError('newline in relay configuration')
    if c.get('listen_host')!='127.0.0.1' or int(c.get('listen_port',2525))!=2525: raise ValueError('relay must bind 127.0.0.1:2525')
    return c
def read_state():
    try:
        with open(STATE,encoding='utf-8') as f: return json.load(f)
    except (OSError,ValueError): return {}
def write_state(data):
    os.makedirs(os.path.dirname(STATE),exist_ok=True); tmp=STATE+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f: json.dump(data,f); f.flush(); os.fsync(f.fileno())
    os.chmod(tmp,0o600); os.replace(tmp,STATE)
def mailbox(argument):
    """Parse an SMTP path while ignoring legal ESMTP parameters."""
    return argument.strip().split()[0].strip('<>')
class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(30); self.wfile.write(b'220 OPLA restricted relay\r\n'); sender=None; recipient=None
        while True:
            line=self.rfile.readline(4096)
            if not line: return
            cmd=line.decode('ascii','replace').strip(); upper=cmd.upper()
            if upper.startswith('EHLO') or upper.startswith('HELO'): self.wfile.write(b'250-OPLA\r\n250 SIZE 1048576\r\n')
            elif upper=='NOOP': self.wfile.write(b'250 ok\r\n')
            elif upper=='RSET': sender=None; recipient=None; self.wfile.write(b'250 reset\r\n')
            elif upper=='QUIT': self.wfile.write(b'221 bye\r\n'); return
            elif upper.startswith('MAIL FROM:'): sender=mailbox(cmd.split(':',1)[1]); self.wfile.write(b'250 sender ok\r\n')
            elif upper.startswith('RCPT TO:'): recipient=mailbox(cmd.split(':',1)[1]); self.wfile.write(b'250 recipient ok\r\n')
            elif upper=='DATA':
                if not sender or not recipient: self.wfile.write(b'503 sender/recipient required\r\n'); continue
                self.wfile.write(b'354 end with <CRLF>.<CRLF>\r\n'); chunks=[]
                while True:
                    part=self.rfile.readline(1048576)
                    if part in (b'.\r\n',b'.\n',b''): break
                    chunks.append(part[1:] if part.startswith(b'..') else part)
                ok=deliver(self.server.config,sender,recipient,b''.join(chunks),self.server.seen)
                self.wfile.write((b'250 accepted\r\n' if ok else b'451 upstream delivery failed\r\n')); sender=None; recipient=None
            else: self.wfile.write(b'502 command not implemented\r\n')
def deliver(c,sender,recipient,data,seen):
    if sender.lower()!=c['sender'].lower() or recipient.lower()!=c['recipient'].lower(): logging.warning('reject sender_or_recipient_not_allowed'); return False
    now=int(time.time()); seen.update({k:v for k,v in seen.items() if now-v<int(c.get('dedup_ttl',3600))}); digest=hashlib.sha256(data).hexdigest()
    if digest in seen: logging.info('duplicate_suppressed digest=%s',digest[:12]); write_state(seen); return True
    started=time.monotonic()
    try:
        with smtplib.SMTP('smtp.gmail.com',587,timeout=20) as smtp:
            smtp.ehlo(); smtp.starttls(); smtp.ehlo(); smtp.login(c['gmail_user'],c['gmail_app_password']); smtp.sendmail(c['sender'],[c['recipient']],data)
        seen[digest]=now; write_state(seen); logging.info('delivery_accepted digest=%s latency_ms=%d',digest[:12],int((time.monotonic()-started)*1000)); return True
    except Exception as exc:
        code=getattr(exc,'smtp_code',None)
        logging.error('delivery_failed type=%s smtp_code=%s',type(exc).__name__,code if isinstance(code,int) else 'none')
        return False
def main():
    c=load(); os.makedirs(os.path.dirname(LOG),exist_ok=True); logging.basicConfig(filename=LOG,level=logging.INFO,format='%(asctime)s %(levelname)s %(message)s')
    class Server(socketserver.ThreadingTCPServer): allow_reuse_address=True
    server=Server((c['listen_host'],int(c['listen_port'])),Handler); server.config=c; server.seen=read_state(); logging.info('relay_started listen=127.0.0.1:2525'); server.serve_forever()
if __name__=='__main__': main()
