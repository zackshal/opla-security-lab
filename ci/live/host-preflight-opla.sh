#!/usr/bin/env bash
set -Eeuo pipefail

# Read-only host admission/preparation snapshot for the explicitly assigned
# OPLA lab. This script never starts/stops a domain, creates an overlay, changes
# interfaces, changes firewall rules, or mounts a guest image.
OUT="${OPLA_PREFLIGHT_OUTPUT:-/mnt/data/opla-vm/evidence/host-preflight-$(date -u +%Y%m%dT%H%M%SZ).txt}"
mkdir -p "$(dirname -- "$OUT")"
umask 077
exec > >(tee -- "$OUT") 2>&1

status=0
pass() { printf 'PASS: %s\n' "$*"; }
warn() { printf 'NOT TESTED/BLOCKED: %s\n' "$*"; status=1; }

printf 'OPLA_HOST_PREFLIGHT_UTC=%s\n' "$(date -u --iso-8601=seconds)"
printf 'COMMAND=ci/live/host-preflight-opla.sh\n'
printf 'BRANCH=%s\n' "$(git branch --show-current 2>/dev/null || echo UNKNOWN)"
printf 'REVISION=%s\n' "$(git rev-parse HEAD 2>/dev/null || echo UNKNOWN)"
printf 'DIRTY_STATE=%s\n' "$(git status --porcelain=v1 2>/dev/null | wc -l | tr -d ' ')"
printf 'HOST_ID=%s\n' "$(cat /etc/machine-id 2>/dev/null || echo UNAVAILABLE)"
uname -a || warn 'uname unavailable'

if [[ -r /dev/kvm && -w /dev/kvm ]]; then pass '/dev/kvm readable and writable'; else warn '/dev/kvm is not readable and writable'; fi
free -h || warn 'memory inventory unavailable'
df -h /mnt/data || warn '/mnt/data capacity unavailable'

for tool in virsh qemu-img qemu-system-x86_64 cloud-localds dnsmasq ip nft systemd-run; do
    if command -v "$tool" >/dev/null 2>&1; then
        pass "tool present: $tool"
    else
        warn "tool absent: $tool"
    fi
done

if command -v virsh >/dev/null 2>&1; then
    virsh -c qemu:///system net-list --all || warn 'libvirt network inventory failed'
    if virsh -c qemu:///system net-info audit-lab; then
        pass 'audit-lab network is visible'
        network_xml="$(virsh -c qemu:///system net-dumpxml audit-lab)" || {
            warn 'audit-lab XML unavailable'
            network_xml=''
        }
        printf '%s\n' "$network_xml"
        if grep -Fq "bridge name='virbr77'" <<<"$network_xml"; then
            pass 'audit-lab bridge is virbr77'
        else
            warn 'audit-lab bridge is not virbr77'
        fi
        if grep -Fq '<forward' <<<"$network_xml"; then
            warn 'audit-lab XML declares forwarding'
        else
            pass 'audit-lab XML has no forwarding element'
        fi
        virsh -c qemu:///system net-dhcp-leases audit-lab || warn 'audit-lab leases unavailable'
    else
        warn 'audit-lab network is not visible'
    fi
    virsh -c qemu:///system list --all || warn 'libvirt domain inventory failed'
    for domain in csu-pilot csu-test; do
        if virsh -c qemu:///system dominfo "$domain"; then
            state="$(virsh -c qemu:///system domstate "$domain" 2>/dev/null || true)"
            if [[ "$state" == 'shut off' ]]; then
                pass "$domain remains shut off"
            else
                warn "$domain is not shut off: ${state:-UNKNOWN}"
            fi
            virsh -c qemu:///system dumpxml "$domain" || warn "$domain XML unavailable"
        else
            warn "$domain inventory failed"
        fi
    done
fi

image_root=/mnt/data/Virtualization/ISO
if [[ -d "$image_root" ]]; then
    find "$image_root" -maxdepth 1 -type f \( -name '*.qcow2' -o -name '*.img' -o -name '*.vmdk' \) -print -exec qemu-img info --output=json {} \; 2>&1 || warn 'image inventory incomplete'
else
    warn "image root absent: $image_root"
fi

printf 'PREFLIGHT_SCRIPT_SHA256='
sha256sum "${BASH_SOURCE[0]}" | awk '{print $1}'
printf 'PREFLIGHT_RESULT=%s\n' "$([[ "$status" -eq 0 ]] && echo PASS || echo BLOCKED_OR_NOT_TESTED)"
exit "$status"
