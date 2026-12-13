#!/usr/bin/env bash
# Добавляем или убираем только наш файл, с проверкой nginx и откатом при ошибке.
set -euo pipefail
cd "$(dirname "$0")/.."
source xdp/lib.sh
victim_ip="$(get_victim_ip)"
action="${1:-apply}"
case "$action" in apply|remove) ;; *) echo 'bash bin/security-http.sh apply|remove' >&2; exit 2 ;; esac
scp_vm "$victim_ip" /tmp/opla-l7.conf security/nginx/opla-l7.conf
ssh_vm "$victim_ip" "sudo bash -s -- $action" <<'REMOTE'
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
action="$1"
file=/etc/nginx/conf.d/opla-l7.conf
backup="$(mktemp /tmp/opla-nginx-XXXXXXXX)"
had_file=0
if [ -e "$file" ]; then cp -p "$file" "$backup"; had_file=1; fi
restore() {
    if [ "$had_file" = 1 ]; then cp -p "$backup" "$file"; else rm -f "$file"; fi
}
trap 'restore; rm -f "$backup"' ERR
if [ "$action" = apply ]; then
    # Open and validate the staging inode as root, then copy from that held
    # descriptor.  This closes the check-to-install pathname race.
    python3 - "$file" <<'PY'
import os, stat, sys, tempfile
source = '/tmp/opla-l7.conf'
target = sys.argv[1]
fd = os.open(source, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
try:
    info = os.fstat(fd)
    if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1
            or info.st_uid != os.getuid() or info.st_mode & 0o022):
        raise SystemExit('BLOCKED: unsafe HTTP policy staging file')
    data = b''
    while True:
        chunk = os.read(fd, 1024 * 1024)
        if not chunk:
            break
        data += chunk
finally:
    os.close(fd)
directory = os.path.dirname(target) or '.'
temporary_fd, temporary = tempfile.mkstemp(prefix='.opla-nginx-', dir=directory)
try:
    os.fchmod(temporary_fd, 0o644)
    view = memoryview(data)
    while view:
        written = os.write(temporary_fd, view)
        if written <= 0:
            raise OSError('short HTTP policy staging write')
        view = view[written:]
    os.fsync(temporary_fd)
    os.close(temporary_fd)
    os.replace(temporary, target)
    directory_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)
except BaseException:
    try:
        os.close(temporary_fd)
    except OSError:
        pass
    try:
        os.unlink(temporary)
    except FileNotFoundError:
        pass
    raise
PY
else
    rm -f "$file"
fi
nginx -t
systemctl reload nginx
trap - ERR
rm -f "$backup" /tmp/opla-l7.conf
printf 'HTTP policy: %s\n' "$action"
REMOTE
