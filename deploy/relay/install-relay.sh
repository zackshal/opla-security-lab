#!/bin/sh
set -eu
test "$(id -u)" = 0 || { echo 'run as root'; exit 2; }
install -d -o root -g root -m 0755 /usr/local/lib/opla /etc/opla-smtp-relay /var/lib/opla-smtp-relay /var/log/opla-smtp-relay
install -o root -g root -m 0755 opla-smtp-relay.py /usr/local/lib/opla/opla-smtp-relay.py
install -o root -g root -m 0644 opla-smtp-relay.service /etc/systemd/system/opla-smtp-relay.service
id -u opla-relay >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin opla-relay
chown opla-relay:opla-relay /var/lib/opla-smtp-relay /var/log/opla-smtp-relay
chmod 0750 /var/lib/opla-smtp-relay /var/log/opla-smtp-relay
if test ! -f /etc/opla-smtp-relay/config.json; then
  printf 'Allowed sender: '; read -r SENDER
  printf 'Allowed recipient: '; read -r RECIPIENT
  printf 'Gmail username: '; read -r GUSER
  printf 'Gmail app password: '; stty -echo; read -r GPASS; stty echo; printf '\n'
  SENDER="$SENDER" RECIPIENT="$RECIPIENT" GUSER="$GUSER" GPASS="$GPASS" python3 - <<'PY'
import json, os, re
c={'listen_host':'127.0.0.1','listen_port':2525,'sender':os.environ['SENDER'],'recipient':os.environ['RECIPIENT'],'gmail_user':os.environ['GUSER'],'gmail_app_password':os.environ['GPASS'],'dedup_ttl':3600}
if any(not c[k] for k in ('sender','recipient','gmail_user','gmail_app_password')): raise SystemExit('empty relay field')
if any('\n' in c[k] or '\r' in c[k] for k in ('sender','recipient','gmail_user','gmail_app_password')): raise SystemExit('newline in relay field')
with open('/etc/opla-smtp-relay/config.json','w') as f: json.dump(c,f); f.write('\n')
os.chmod('/etc/opla-smtp-relay/config.json',0o600)
PY
fi
systemctl daemon-reload
systemctl enable opla-smtp-relay.service
systemctl restart opla-smtp-relay.service
sleep 1
systemctl is-active --quiet opla-smtp-relay.service
ss -Hln 'sport = :2525' | grep -q '127.0.0.1:2525'
echo 'RELAY_INSTALL=PASS'
