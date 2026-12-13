#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "$0")/lib.sh"
VICTIM_IP="${1:-$(get_victim_ip)}"
# Фиксированный pin-каталог связывает загрузчик и сборщик метрик.
ssh_vm "$VICTIM_IP" "XDP_BUILD_DIR='$XDP_BUILD_DIR' sudo bash -s" <<'REMOTE'
set -euo pipefail
build_dir="${XDP_BUILD_DIR:?}"
[[ -d "$build_dir" && ! -L "$build_dir" ]] || {
    echo 'BLOCKED: XDP build directory is unavailable' >&2; exit 2;
}
read -r build_uid build_mode < <(stat -c '%u %a' "$build_dir")
(( build_uid != 0 && build_mode == 700 )) || {
    echo 'BLOCKED: XDP build directory ownership or permissions are unsafe' >&2; exit 2;
}
object_path=/usr/local/lib/opla/xdp_ddos_protect.o
[[ -f "$object_path" && ! -L "$object_path" ]] || {
    echo 'BLOCKED: XDP object is unavailable' >&2; exit 2;
}
read -r object_uid object_links object_mode < <(stat -c '%u %h %a' "$object_path")
(( object_uid == 0 && object_links == 1 && (8#$object_mode & 022) == 0 )) || {
    echo 'BLOCKED: XDP object ownership or permissions are unsafe' >&2; exit 2;
}
lock_path=/run/lock/opla-xdp.lock
helper_dir=/usr/local/lib/opla
guard_path=$helper_dir/runtime-guard.py
fingerprint_path=$helper_dir/fingerprint.py
[[ -d "$helper_dir" && ! -L "$helper_dir" ]] || {
    echo 'BLOCKED: trusted XDP helper directory is unavailable' >&2; exit 2;
}
read -r helper_dir_uid helper_dir_mode < <(stat -c '%u %a' "$helper_dir")
(( helper_dir_uid == 0 && (8#$helper_dir_mode & 022) == 0 )) || {
    echo 'BLOCKED: trusted XDP helper directory ownership or permissions are unsafe' >&2; exit 2;
}
for helper_path in "$guard_path" "$fingerprint_path"; do
    [[ -f "$helper_path" && ! -L "$helper_path" ]] || {
        echo "BLOCKED: trusted XDP helper is unavailable: $helper_path" >&2; exit 2;
    }
    read -r helper_uid helper_links helper_mode < <(stat -c '%u %h %a' "$helper_path")
    (( helper_uid == 0 && helper_links == 1 && (8#$helper_mode & 022) == 0 )) || {
        echo "BLOCKED: trusted XDP helper ownership or permissions are unsafe: $helper_path" >&2; exit 2;
    }
done
if [[ ! -e "$lock_path" && ! -L "$lock_path" ]]; then
    (umask 077; set -C; : > "$lock_path") 2>/dev/null || true
fi
[[ -d /run/lock && ! -L /run/lock && -f "$lock_path" && ! -L "$lock_path" ]] || {
    echo 'BLOCKED: unsafe or unavailable XDP lifecycle lock path' >&2; exit 2;
}
read -r lock_dir_uid lock_dir_mode < <(stat -c '%u %a' /run/lock)
read -r lock_uid lock_links lock_mode < <(stat -c '%u %h %a' "$lock_path")
(( lock_dir_uid == 0 && ((8#$lock_dir_mode & 18) == 0
   || ((8#$lock_dir_mode & 512) != 0 && (8#$lock_dir_mode & 2) != 0)) && lock_uid == 0
   && lock_links == 1 && (8#$lock_mode & 18) == 0 )) || {
    echo 'BLOCKED: XDP lifecycle lock ownership or permissions are unsafe' >&2; exit 2;
}
exec 9<>"$lock_path"
flock -n 9 || { echo 'BLOCKED: another OPLA XDP lifecycle operation is active' >&2; exit 2; }
ip link show dev ens3 >/dev/null
# Missing, malformed or unknown attachment state blocks before any BPF changes.
python3 "$guard_path" load-check
# Validate the exact build artifact before modifying BPF state.
XDP_BUILD_DIR=/usr/local/lib/opla XDP_RECEIPT_DIR="$build_dir" python3 "$fingerprint_path" validate-build >/dev/null
if [ -e "$build_dir/load-receipt.json" ] || [ -L "$build_dir/load-receipt.json" ]; then
    echo 'Остался load receipt; сначала проверьте make xdp-unload.' >&2; exit 1
fi

mountpoint -q /sys/fs/bpf || mount -t bpf bpf /sys/fs/bpf
if [ -e /sys/fs/bpf/opla ] || [ -L /sys/fs/bpf/opla ]; then
    echo 'Остался pin-каталог OPLA или чужой ресурс; ручная сверка обязательна' >&2; exit 1
fi
mkdir -p /sys/fs/bpf/opla/maps
cleanup_after_attach_failure() {
    # Once the link is attached, a receipt failure must not leave an
    # untracked program active.  Cleanup is deliberately best-effort; the
    # original error remains the command result and manual review is still
    # required if the kernel refuses either operation.
    ip link set dev ens3 xdp off 2>/dev/null || true
    rm -f -- /sys/fs/bpf/opla/program /sys/fs/bpf/opla/maps/* 2>/dev/null || true
    rmdir -- /sys/fs/bpf/opla/maps /sys/fs/bpf/opla 2>/dev/null || true
}
trap cleanup_after_attach_failure ERR
bpftool prog load "$object_path" /sys/fs/bpf/opla/program type xdp pinmaps /sys/fs/bpf/opla/maps
if ip link set dev ens3 xdpdrv pinned /sys/fs/bpf/opla/program; then
    echo 'XDP: native'
elif ip link set dev ens3 xdpgeneric pinned /sys/fs/bpf/opla/program; then
    echo 'XDP: generic'
else
    echo 'XDP attach failed; attempting to remove the untracked BPF program.' >&2
    exit 1
fi
# Record program identity after successful attachment.
# Failure leaves XDP attached; do not perform unsafe automatic rollback.
XDP_BUILD_DIR=/usr/local/lib/opla XDP_RECEIPT_DIR="$build_dir" \
    python3 "$fingerprint_path" record-load
trap - ERR

ip -details link show ens3
REMOTE
