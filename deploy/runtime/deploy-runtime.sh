#!/usr/bin/env bash
set -Eeuo pipefail

STAGE=${1:-/tmp/opla-runtime-deploy}
ROOT=/opt/opla
test "$(id -u)" -eq 0 || { echo 'run as root via sudo' >&2; exit 2; }
test -f "$STAGE/opla-telemetry.service"
test -f "$STAGE/opla-nginx-8081.conf"
test -f "$STAGE/index.html"
test -f "$STAGE/monitoring/local-bridge.py"
test -f "$STAGE/monitoring/bridge.py"
test -f "$STAGE/monitoring/catalog.py"
test -f "$STAGE/xdp/collect.py"
command -v python3 >/dev/null
command -v nginx >/dev/null
command -v suricata >/dev/null

install -d -m 0755 "$ROOT/monitoring" "$ROOT/xdp" /var/www/opla
install -m 0755 "$STAGE/monitoring/local-bridge.py" "$ROOT/monitoring/local-bridge.py"
install -m 0644 "$STAGE/monitoring/bridge.py" "$ROOT/monitoring/bridge.py"
install -m 0644 "$STAGE/monitoring/catalog.py" "$ROOT/monitoring/catalog.py"
install -m 0755 "$STAGE/xdp/collect.py" "$ROOT/xdp/collect.py"
install -m 0644 "$STAGE/opla-telemetry.service" /etc/systemd/system/opla-telemetry.service
install -m 0644 "$STAGE/index.html" /var/www/opla/index.html
install -m 0644 "$STAGE/opla-nginx-8081.conf" /etc/nginx/sites-available/opla-local-8081
ln -sfn /etc/nginx/sites-available/opla-local-8081 /etc/nginx/sites-enabled/opla-local-8081
install -d -m 0755 /var/lib/opla-telemetry /var/log/opla
chmod 0755 /var/lib/opla-telemetry /var/log/opla

python3 -m py_compile "$ROOT/monitoring/local-bridge.py" "$ROOT/monitoring/bridge.py" "$ROOT/xdp/collect.py"
systemctl daemon-reload
nginx -t
systemctl reload nginx
systemctl enable opla-telemetry.service
systemctl restart opla-telemetry.service
systemctl is-active --quiet opla-telemetry.service
python3 - <<'PY'
import json, urllib.request
req=urllib.request.Request('http://127.0.0.1:8080/api_jsonrpc.php', data=b'{"jsonrpc":"2.0","method":"apiinfo.version","params":{},"id":1}', headers={'Content-Type':'application/json-rpc'})
with urllib.request.urlopen(req, timeout=5) as r:
    assert str(json.loads(r.read())['result']).startswith('7.')
with urllib.request.urlopen('http://127.0.0.1:8081/', timeout=5) as r:
    assert 'OPLA_NGINX_HEALTH=1' in r.read().decode()
print('RUNTIME_DEPLOY=PASS')
PY
echo 'OPLA_TELEMETRY_SERVICE=ACTIVE'
echo 'NGINX_IDENTITY=PASS'
