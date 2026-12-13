#!/usr/bin/env bash
# Offline provisioning of the named OPLA overlay only. The source image is
# never opened for writing and no external network is attached.
set -euo pipefail
DOMAIN="opla-runtime"
ROOT="${OPLA_RUNTIME_ROOT:-/mnt/data/opla-vm}"
OVERLAY="$ROOT/images/$DOMAIN.qcow2"
KEY="${OPLA_SSH_PUBLIC_KEY:-$HOME/.ssh/id_ed25519.pub}"
NETWORK_FILE="${OPLA_GUEST_NETWORK_FILE:-$ROOT/run/opla-interfaces}"
EXPECTED_SHA256="${OPLA_BASE_SHA256:-2bc2eb4d4a6db1390adcbbff9741dc3411c835999e5c3524461ec4ba460cbcaa}"

die() { echo "BLOCKED: $*" >&2; exit 2; }
virsh -c qemu:///system domstate "$DOMAIN" 2>/dev/null | grep -Fxq 'shut off' ||
  die "$DOMAIN must be shut off before offline provisioning"
[[ -f "$OVERLAY" && ! -L "$OVERLAY" ]] || die 'dedicated overlay is missing or symlinked'
[[ -r "$KEY" && ! -L "$KEY" ]] || die 'SSH public key is missing or symlinked'
base="${OPLA_BASE_IMAGE:-/mnt/data/Virtualization/ISO/debian_slave.qcow2}"
[[ "$(sha256sum "$base" | awk '{print $1}')" == "$EXPECTED_SHA256" ]] || die 'base image SHA-256 mismatch'

umask 077
cat >"$NETWORK_FILE" <<'EOF'
# OPLA runtime guest: isolated static address, no default route or DNS.
auto lo
iface lo inet loopback
auto ens1
allow-hotplug ens1
iface ens1 inet static
    address 192.168.78.10/24
EOF

virt-customize -a "$OVERLAY" \
  --upload "$NETWORK_FILE:/etc/network/interfaces" \
  --ssh-inject "shalashovzk:file:$KEY" \
  --run-command 'install -d -m 700 -o shalashovzk -g shalashovzk /home/shalashovzk/.ssh' \
  --run-command 'chown shalashovzk:shalashovzk /home/shalashovzk/.ssh/authorized_keys && chmod 600 /home/shalashovzk/.ssh/authorized_keys' \
  --run-command 'install -d -m 755 /run/sshd && sshd -t' \
  --run-command 'systemctl enable ssh' \
  --run-command 'systemctl enable networking' \
  --run-command 'systemctl enable serial-getty@ttyS0.service' \
  --run-command 'sync'

sha256sum "$OVERLAY" >"$ROOT/evidence/opla-runtime-overlay-after-provision.sha256"
printf 'PROVISIONED domain=%s address=192.168.78.10 interface=ens1 overlay=%s\n' "$DOMAIN" "$OVERLAY"
