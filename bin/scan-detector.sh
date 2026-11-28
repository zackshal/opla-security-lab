#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/xdp/lib.sh"
action="${1:-status}"
case "$action" in start|status|off) ;; *) echo 'start|status|off'; exit 2;; esac
victim_ip="$(get_victim_ip)"
ssh_vm "$victim_ip" "sudo test -f /usr/local/lib/opla/scan/install.py && sudo test ! -L /usr/local/lib/opla/scan/install.py && sudo python3 /usr/local/lib/opla/scan/install.py '$action' --target '$victim_ip'"
