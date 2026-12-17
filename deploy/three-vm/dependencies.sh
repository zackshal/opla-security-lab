#!/bin/bash
set -euo pipefail

[[ $(id -u) != 0 ]] || { echo 'Run as user. The script uses sudo for apt.' >&2; exit 2; }
state_root=${XDG_STATE_HOME:-"$HOME/.local/state"}
state_dir="$state_root/opla-security-lab"
receipt="$state_dir/installed-packages.txt"
header='opla-security-lab-installed-packages-v1'
packages=(ansible-core busybox-static clang cloud-image-utils cpio gcc iproute2 kmod libc-bin libbpf-dev linux-libc-dev make openssh-client python3 qemu-system-x86 qemu-utils suricata)

installed_packages() {
  dpkg-query -W -f='${db:Status-Status} ${binary:Package}\n' 2>/dev/null |
    awk '$1 == "installed" {print $2}' | sort -u
}

case ${1:-} in
  install)
    [[ ! -e $receipt ]] || { echo "Receipt already exists: $receipt" >&2; exit 2; }
    [[ ! -L $state_root && ! -L $state_dir ]] || { echo 'Refusing symlinked state path.' >&2; exit 2; }
    mkdir -p "$state_dir"
    before=$(mktemp)
    after=$(mktemp)
    trap 'rm -f -- "$before" "$after"' EXIT
    installed_packages > "$before"
    sudo apt-get update
    sudo apt-get install -y --no-upgrade --no-install-recommends "${packages[@]}"
    installed_packages > "$after"
    comm -13 "$before" "$after" > "$state_dir/new-packages.tmp"
    if [[ ! -s $state_dir/new-packages.tmp ]]; then
      rm -- "$state_dir/new-packages.tmp"
      rmdir "$state_dir" 2>/dev/null || true
      echo 'All declared packages were already installed; no uninstall receipt was needed.'
      exit 0
    fi
    {
      printf '%s\n' "$header"
      cat "$state_dir/new-packages.tmp"
    } > "$receipt"
    rm -- "$state_dir/new-packages.tmp"
    chmod 600 "$receipt"
    echo "Install receipt saved to $receipt"
    ;;
  remove)
    [[ ! -L $state_root && ! -L $state_dir ]] || { echo 'Refusing symlinked state path.' >&2; exit 2; }
    if [[ ! -e $receipt ]]; then
      echo 'No package receipt. Dependencies installed manually or before make deps-install are left unchanged.'
      exit 0
    fi
    [[ -f $receipt && ! -L $receipt ]] || { echo 'Refusing unsafe package receipt.' >&2; exit 2; }
    [[ $(head -n 1 "$receipt") == "$header" ]] || { echo 'Unknown receipt format.' >&2; exit 2; }
    mapfile -t owned < <(tail -n +2 "$receipt" | sed '/^$/d' | sort -u)
    for package in "${owned[@]}"; do
      [[ $package =~ ^[a-z0-9][a-z0-9+.-]*(:[a-z0-9-]+)?$ ]] || { echo 'Invalid package name in receipt.' >&2; exit 2; }
    done
    current=$(mktemp)
    expected=$(mktemp)
    plan=$(mktemp)
    planned=$(mktemp)
    trap 'rm -f -- "$current" "$expected" "$plan" "$planned"' EXIT
    installed_packages > "$current"
    printf '%s\n' "${owned[@]}" | sed '/^$/d' | sort -u > "$expected"
    comm -12 "$current" "$expected" > "$expected.installed"
    mv "$expected.installed" "$expected"
    if [[ ! -s $expected ]]; then
      rm -- "$receipt"
      echo 'Tracked packages are already absent. Removed the receipt.'
      exit 0
    fi
    mapfile -t candidates < "$expected"
    sudo apt-get -s purge --no-auto-remove -- "${candidates[@]}" > "$plan"
    awk '$1 == "Remv" {print $2}' "$plan" | sort -u > "$planned"
    if comm -13 "$expected" "$planned" | grep -q .; then
      echo 'APT would remove packages outside the ownership receipt. Nothing changed.' >&2
      comm -13 "$expected" "$planned" >&2
      exit 3
    fi
    if comm -23 "$expected" "$planned" | grep -q .; then
      echo 'APT did not include every tracked package in the removal plan. Nothing changed.' >&2
      comm -23 "$expected" "$planned" >&2
      exit 3
    fi
    read -r -p 'Type PURGE OPLA DEPENDENCIES to continue: ' answer
    [[ $answer == 'PURGE OPLA DEPENDENCIES' ]] || { echo 'Cancelled.'; exit 1; }
    sudo apt-get purge -y --no-auto-remove -- "${candidates[@]}"
    rm -- "$receipt"
    rmdir "$state_dir" 2>/dev/null || true
    echo 'Tracked package removal complete. APT caches and previously installed packages were left alone.'
    ;;
  *)
    echo "Usage: $0 install|remove" >&2
    exit 64
    ;;
esac
