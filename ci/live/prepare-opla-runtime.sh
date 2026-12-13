#!/usr/bin/env bash
# Prepare or start only the dedicated OPLA runtime. Never touches audit-lab,
# csu-* domains, or the backing image. Run on the authorized libvirt host.
set -euo pipefail

ACTION="${1:-prepare}"
BASE="${OPLA_BASE_IMAGE:-/mnt/data/Virtualization/ISO/debian_slave.qcow2}"
ROOT="${OPLA_RUNTIME_ROOT:-/mnt/data/opla-vm}"
NETWORK="opla-lab"
DOMAIN="opla-runtime"
OVERLAY="$ROOT/images/$DOMAIN.qcow2"
NETWORK_XML="$ROOT/run/$NETWORK.xml"
DOMAIN_XML="$ROOT/run/$DOMAIN.xml"
EVIDENCE="$ROOT/evidence/$DOMAIN-$(date -u +%Y%m%dT%H%M%SZ).txt"
EXPECTED_SHA256="${OPLA_BASE_SHA256:-2bc2eb4d4a6db1390adcbbff9741dc3411c835999e5c3524461ec4ba460cbcaa}"

die() { echo "BLOCKED: $*" >&2; exit 2; }
require_name_free() {
  virsh -c qemu:///system uri >/dev/null 2>&1 || die 'qemu:///system libvirt access is unavailable'
  if virsh -c qemu:///system net-info "$NETWORK" >/dev/null 2>&1; then die "$NETWORK already exists"; fi
  if virsh -c qemu:///system dominfo "$DOMAIN" >/dev/null 2>&1; then die "$DOMAIN already exists"; fi
}
check_base() {
  [[ -f "$BASE" && ! -L "$BASE" ]] || die "base image is not a regular non-symlink file"
  [[ "$(sha256sum "$BASE" | awk '{print $1}')" == "$EXPECTED_SHA256" ]] || die "base image SHA-256 mismatch"
  qemu-img info --backing-chain "$BASE" | grep -q 'corrupt: false' || die 'base image is corrupt or unreadable'
}
check_resources() {
  local available_bytes free_bytes
  available_bytes="$(free -b | awk '/^Mem:/ {print $7}')"
  # ROOT is intentionally created later in prepare(). Measure the existing
  # parent mount instead, so a clean first preparation is not rejected merely
  # because /mnt/data/opla-vm does not exist yet.
  free_bytes="$(df -PB1 "$(dirname "$ROOT")" 2>/dev/null | awk 'NR==2 {print $4}')"
  [[ "$available_bytes" =~ ^[0-9]+$ && "$available_bytes" -ge 5368709120 ]] || die 'less than 5 GiB RAM available'
  [[ "$free_bytes" =~ ^[0-9]+$ && "$free_bytes" -ge 32212254720 ]] || die 'less than 30 GiB storage available'
}
write_network_xml() {
  cat >"$NETWORK_XML" <<'XML'
<network>
  <name>opla-lab</name>
  <bridge name='virbr78' stp='on' delay='0'/>
  <ip address='192.168.78.1' netmask='255.255.255.0'>
    <dhcp><range start='192.168.78.100' end='192.168.78.199'/></dhcp>
  </ip>
</network>
XML
}
write_domain_xml() {
  cat >"$DOMAIN_XML" <<XML
<domain type='kvm'>
  <name>$DOMAIN</name>
  <memory unit='MiB'>4096</memory>
  <currentMemory unit='MiB'>4096</currentMemory>
  <vcpu placement='static'>2</vcpu>
  <os><type arch='x86_64' machine='q35'>hvm</type><boot dev='hd'/></os>
  <features><acpi/><apic/></features>
  <cpu mode='host-passthrough' check='none'/>
  <clock offset='utc'/>
  <on_poweroff>destroy</on_poweroff><on_reboot>restart</on_reboot><on_crash>destroy</on_crash>
  <devices>
    <disk type='file' device='disk'>
      <driver name='qemu' type='qcow2'/>
      <source file='$OVERLAY'/><target dev='vda' bus='virtio'/>
    </disk>
    <interface type='network'>
      <!-- Current QEMU evidence shows e1000 -> ens1; keep the guest
           interface name aligned with the provisioned ifupdown config. -->
      <mac address='52:54:00:78:00:10'/><source network='$NETWORK'/><model type='e1000'/>
    </interface>
    <serial type='pty'><target type='isa-serial' port='0'/></serial>
    <console type='pty'><target type='serial' port='0'/></console>
    <memballoon model='virtio'/><audio id='1' type='none'/>
  </devices>
</domain>
XML
}
prepare() {
  [[ "$(id -u)" == 0 || -r /var/run/libvirt/libvirt-sock ]] || die 'run on the authorized host with libvirt access'
  require_name_free
  check_resources
  check_base
  install -d -m 0750 "$ROOT/images" "$ROOT/run" "$ROOT/evidence"
  [[ ! -e "$OVERLAY" && ! -L "$OVERLAY" ]] || die 'overlay already exists; refusing overwrite'
  qemu-img create -f qcow2 -F qcow2 -b "$BASE" "$OVERLAY" 24G
  qemu-img info --backing-chain "$OVERLAY"
  write_network_xml
  write_domain_xml
  virsh -c qemu:///system net-define "$NETWORK_XML"
  virsh -c qemu:///system net-start "$NETWORK"
  virsh -c qemu:///system net-autostart "$NETWORK" >/dev/null
  virsh -c qemu:///system define "$DOMAIN_XML"
  {
    date -u +%FT%TZ
    echo "base=$BASE"
    echo "base_sha256=$(sha256sum "$BASE" | awk '{print $1}')"
    echo "overlay=$OVERLAY"
    qemu-img info --backing-chain "$OVERLAY"
    virsh -c qemu:///system net-dumpxml "$NETWORK"
    virsh -c qemu:///system dumpxml "$DOMAIN"
  } >"$EVIDENCE"
  echo "PREPARED domain=$DOMAIN network=$NETWORK overlay=$OVERLAY evidence=$EVIDENCE"
}
start() {
  virsh -c qemu:///system dominfo "$DOMAIN" >/dev/null || die "$DOMAIN is not defined"
  virsh -c qemu:///system net-info "$NETWORK" >/dev/null || die "$NETWORK is not defined"
  [[ -f "$OVERLAY" && ! -L "$OVERLAY" ]] || die 'dedicated overlay is missing or symlinked'
  # libvirt/qemu must traverse only the dedicated runtime path. Do not alter
  # /mnt/data, audit-lab storage, or any unrelated domain path.
  chmod 0755 "$ROOT" "$ROOT/images" 2>/dev/null || true
  # libvirt may chown the overlay to its qemu uid after first start. Do not
  # rewrite an already usable file, and never make a second start depend on
  # ownership retained by the invoking user.
  if [[ ! -r "$OVERLAY" ]]; then
    chmod 0644 "$OVERLAY" || die 'dedicated overlay is not readable by the host operator'
  fi
  virsh -c qemu:///system start "$DOMAIN"
  virsh -c qemu:///system domiflist "$DOMAIN"
}
case "$ACTION" in
  prepare) prepare ;;
  start) start ;;
  *) die "usage: $0 prepare|start" ;;
esac
