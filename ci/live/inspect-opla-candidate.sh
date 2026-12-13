#!/usr/bin/env bash
# Read-only candidate inspection. No mount, network, overlay or VM mutation.
set -u
candidate="${1:-/mnt/data/Virtualization/ISO/debian_slave.qcow2}"
output="${OPLA_CANDIDATE_OUTPUT:-/mnt/data/opla-vm/evidence/opla-candidate-inspection-$(date -u +%Y%m%dT%H%M%SZ).txt}"
mkdir -p "$(dirname "$output")" || exit 2
exec > >(tee "$output") 2>&1
printf 'UTC=%s\n' "$(date -u +%FT%TZ)"
printf 'COMMAND=ci/live/inspect-opla-candidate.sh\nCANDIDATE=%s\n' "$candidate"
if [[ ! -f "$candidate" || -L "$candidate" ]]; then
  echo 'BLOCKED: candidate is not a regular non-symlink file' >&2; exit 2
fi
stat -Lc 'STAT type=%F size=%s mode=%a uid=%u gid=%g' "$candidate"
sha256sum "$candidate"
qemu-img info --backing-chain "$candidate"
echo '=== filesystems (read-only libguestfs) ==='
if command -v virt-filesystems >/dev/null 2>&1; then
  virt-filesystems -a "$candidate" --all --long --human-readable || echo 'NOT TESTED: virt-filesystems failed'
fi
echo '=== guest identity (read-only libguestfs) ==='
if command -v virt-inspector >/dev/null 2>&1; then
  virt-inspector -a "$candidate" || echo 'NOT TESTED: virt-inspector failed'
fi
echo '=== host resources ==='
free -h
df -h "$(dirname "$candidate")"
echo '=== libvirt visibility (read-only) ==='
virsh -c qemu:///system net-list --all || echo 'NOT TESTED: libvirt network inventory unavailable'
virsh -c qemu:///system list --all || echo 'NOT TESTED: libvirt domain inventory unavailable'
echo "EVIDENCE=$output"
