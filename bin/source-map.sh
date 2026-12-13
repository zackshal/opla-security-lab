#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
source "$ROOT/xdp/lib.sh"
ip="$(get_victim_ip)"
ssh_vm "$ip" 'sudo test -f /usr/local/lib/opla/source-map.py && sudo test ! -L /usr/local/lib/opla/source-map.py && sudo python3 /usr/local/lib/opla/source-map.py'
