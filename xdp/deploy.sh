#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/lib.sh"
VICTIM_IP="${1:-$(get_victim_ip)}"
ssh_vm "$VICTIM_IP" "test -d '$XDP_BUILD_DIR' || mkdir -m 700 '$XDP_BUILD_DIR'; test ! -L '$XDP_BUILD_DIR'; owner=\$(stat -c '%u' '$XDP_BUILD_DIR'); mode=\$(stat -c '%a' '$XDP_BUILD_DIR'); test \"\$owner\" = \"\$(id -u)\" && test \"\$mode\" = 700"
scp_vm "$VICTIM_IP" "$XDP_BUILD_DIR/" "$PROJECT_DIR/xdp/xdp_ddos_protect.c" "$PROJECT_DIR/xdp/Makefile" "$PROJECT_DIR/xdp/collect.py" "$PROJECT_DIR/xdp/runtime-guard.py" "$PROJECT_DIR/xdp/fingerprint.py" "$PROJECT_DIR/xdp/scan-policy.py" "$PROJECT_DIR/bin/source-map.py" "$PROJECT_DIR/security/scan/install.py" "$PROJECT_DIR/security/scan/detector.py" "$PROJECT_DIR/security/evidence/export.py" "$PROJECT_DIR/security/suricata/manage.py" "$PROJECT_DIR/security/suricata/nft_policy.py" "$PROJECT_DIR/security/suricata/runtime.py"
ssh_vm "$VICTIM_IP" "sudo python3 - '$XDP_BUILD_DIR'" <<'REMOTE'
import os
import ctypes
import ctypes.util
import shutil
import stat
import sys
import tempfile

source_root = sys.argv[1]
try:
    source_fd = os.open(source_root, os.O_RDONLY | os.O_DIRECTORY |
                        os.O_NOFOLLOW | os.O_CLOEXEC)
except OSError as error:
    raise SystemExit(f'BLOCKED: unsafe XDP staging directory: {error}')
source_info = os.fstat(source_fd)
if (not stat.S_ISDIR(source_info.st_mode)
        or source_info.st_mode & 0o077 != 0
        or source_info.st_uid == 0):
    os.close(source_fd)
    raise SystemExit('BLOCKED: unsafe XDP staging directory')
files = {
    'xdp_ddos_protect.o': '/usr/local/lib/opla/xdp_ddos_protect.o',
    'xdp_ddos_protect.c': '/usr/local/lib/opla/xdp_ddos_protect.c',
    'build-manifest.json': '/usr/local/lib/opla/build-manifest.json',
    'runtime-guard.py': '/usr/local/lib/opla/runtime-guard.py',
    'fingerprint.py': '/usr/local/lib/opla/fingerprint.py',
    'collect.py': '/usr/local/lib/opla/collect.py',
    'scan-policy.py': '/usr/local/lib/opla/scan-policy.py',
    'source-map.py': '/usr/local/lib/opla/source-map.py',
    'install.py': '/usr/local/lib/opla/scan/install.py',
    'detector.py': '/usr/local/lib/opla/scan/detector.py',
    'export.py': '/usr/local/lib/opla/evidence/export.py',
    'manage.py': '/usr/local/lib/opla/suricata/manage.py',
    'nft_policy.py': '/usr/local/lib/opla/suricata/nft_policy.py',
    'runtime.py': '/usr/local/lib/opla/suricata/runtime.py',
}
payloads = {}
for name in files:
    # Resolve each payload relative to the already validated directory FD.
    # This prevents replacing the staging directory pathname after validation.
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC,
                 dir_fd=source_fd)
    try:
        before = os.fstat(fd)
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                or before.st_mode & 0o022 or before.st_uid == 0):
            raise SystemExit('BLOCKED: unsafe XDP staging source: ' + name)
        data = b''
        while True:
            chunk = os.read(fd, 1024 * 1024)
            if not chunk:
                break
            data += chunk
        after = os.fstat(fd)
        identity = (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns,
                    before.st_nlink)
        if identity != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns,
                        after.st_nlink) or len(data) != before.st_size:
            raise SystemExit('BLOCKED: XDP staging source changed during read: ' + name)
        payloads[name] = data
    finally:
        os.close(fd)
os.close(source_fd)

for directory in ('/usr/local/lib/opla', '/usr/local/lib/opla/suricata',
                  '/usr/local/lib/opla/scan', '/usr/local/lib/opla/evidence'):
    os.makedirs(directory, mode=0o755, exist_ok=True)
    info = os.lstat(directory)
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != 0
            or info.st_mode & 0o022):
        raise SystemExit('BLOCKED: unsafe trusted destination directory: ' + directory)
base_dir = '/usr/local/lib/opla'
# Build a complete replacement tree outside the active directory. The final
# publication is one atomic directory exchange; a series of destination
# replacements would expose a mixed helper set to concurrent readers.
stage = tempfile.mkdtemp(prefix='.opla-stage-', dir='/usr/local/lib')
try:
    # Construct only the declared trusted tree. Do not inherit unknown files,
    # symlinks or stale helpers from the previous publication.
    for directory in (stage, os.path.join(stage, 'suricata'),
                      os.path.join(stage, 'scan'), os.path.join(stage, 'evidence')):
        os.makedirs(directory, mode=0o755, exist_ok=True)
    for name, destination in files.items():
        relative = os.path.relpath(destination, base_dir)
        staged_destination = os.path.join(stage, relative)
        staged = staged_destination + '.new'
        os.makedirs(os.path.dirname(staged), mode=0o755, exist_ok=True)
        fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC, 0o755)
        try:
            os.fchmod(fd, 0o755)
            os.fchown(fd, 0, 0)
            view = memoryview(payloads[name])
            while view:
                written = os.write(fd, view)
                if written <= 0:
                    raise SystemExit('BLOCKED: incomplete helper write: ' + name)
                view = view[written:]
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(staged, staged_destination)
    for directory in (stage, os.path.join(stage, 'suricata'),
                      os.path.join(stage, 'scan'), os.path.join(stage, 'evidence')):
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    libc_path = ctypes.util.find_library('c')
    libc = ctypes.CDLL(libc_path or None, use_errno=True)
    exchange = getattr(libc, 'renameat2', None)
    if exchange is None:
        raise SystemExit('BLOCKED: atomic directory exchange is unavailable')
    exchange.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int,
                         ctypes.c_char_p, ctypes.c_uint]
    exchange.restype = ctypes.c_int
    at_fdcwd = -100
    if exchange(at_fdcwd, stage.encode(), at_fdcwd, base_dir.encode(), 2) != 0:
        error = ctypes.get_errno()
        raise SystemExit(f'BLOCKED: atomic directory exchange failed: errno {error}')
    parent_fd = os.open('/usr/local/lib', os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        try:
            os.fsync(parent_fd)
        except OSError as error:
            # The exchange is already committed and cannot be rolled back
            # safely. Report that exact state instead of claiming no change.
            raise SystemExit(
                f'COMMITTED_BUT_NOT_DURABLE: directory exchange succeeded; '
                f'parent fsync failed: {error}'
            )
    finally:
        os.close(parent_fd)
finally:
    shutil.rmtree(stage, ignore_errors=True)
REMOTE
echo 'Исходники и сборщик метрик скопированы'
