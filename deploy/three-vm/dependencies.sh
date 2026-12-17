#!/bin/bash
set -euo pipefail
umask 077

[[ $(id -u) != 0 ]] || { echo 'Run as user. The script uses sudo for apt.' >&2; exit 2; }
state_root=${XDG_STATE_HOME:-"$HOME/.local/state"}
state_dir="$state_root/opla-security-lab"
receipt="$state_dir/installed-packages.txt"
header_v1='opla-security-lab-installed-packages-v1'
header='opla-security-lab-installed-packages-v2'
packages=(ansible-core busybox-static clang cloud-image-utils cpio gcc iproute2 kmod libc-bin libbpf-dev linux-libc-dev make openssh-client python3 qemu-system-x86 qemu-utils suricata)

installed_packages() {
  dpkg-query -W -f='${db:Status-Status} ${binary:Package}\n' 2>/dev/null |
    awk '$1 == "installed" {print $2}' | sort -u
}

write_receipt() {
  local status=$1 packages_file=$2 temporary
  temporary=$(mktemp "$state_dir/.installed-packages.XXXXXX") || return 1
  {
    printf '%s\n' "$header"
    printf 'state=%s\n' "$status"
    cat "$packages_file"
  } > "$temporary" || { rm -f -- "$temporary"; return 1; }
  chmod 600 "$temporary" || { rm -f -- "$temporary"; return 1; }
  if [[ $status == installing ]]; then
    if ! ln -- "$temporary" "$receipt"; then
      rm -f -- "$temporary"
      return 1
    fi
    rm -f -- "$temporary"
  else
    mv -f -- "$temporary" "$receipt" || { rm -f -- "$temporary"; return 1; }
  fi
  sync -f "$state_dir"
}

finish_install() {
  local result=$1
  trap - EXIT
  rm -f -- "${before:-}" "${after:-}" "${new_packages:-}" "${planned:-}" "${actual:-}"
  if [[ $result -eq 0 && ! -e $receipt ]]; then rmdir "$state_dir" 2>/dev/null || true; fi
  exit "$result"
}

case ${1:-} in
  install)
    [[ ! -e $receipt ]] || { echo "Receipt already exists: $receipt" >&2; exit 2; }
    [[ ! -L $state_root && ! -L $state_dir ]] || { echo 'Refusing symlinked state path.' >&2; exit 2; }
    mkdir -p "$state_dir"
    before=$(mktemp)
    after=$(mktemp)
    new_packages=$(mktemp)
    planned=$(mktemp)
    actual=$(mktemp)
    trap 'finish_install "$?"' EXIT
    installed_packages > "$before"
    sudo apt-get update
    sudo env LC_ALL=C apt-get -s install --no-upgrade --no-install-recommends -- "${packages[@]}" |
      awk '$1 == "Inst" {print $2}' | sort -u > "$planned"
    while IFS= read -r package; do
      [[ $package =~ ^[a-z0-9][a-z0-9+.-]*(:[a-z0-9-]+)?$ ]] || { echo 'Invalid package in APT installation plan.' >&2; exit 2; }
    done < "$planned"
    write_receipt installing "$planned"
    sudo apt-get install -y --no-upgrade --no-install-recommends -- "${packages[@]}"
    installed_packages > "$after"
    comm -13 "$before" "$after" > "$actual"
    if ! cmp -s "$planned" "$actual"; then
      echo 'Installed package set differs from the saved APT plan. Pending receipt preserved; inspect manually.' >&2
      exit 3
    fi
    if [[ -s $actual ]]; then
      write_receipt installed "$actual"
      echo "Install receipt saved to $receipt"
    else
      rm -f -- "$receipt"
      echo 'All declared packages were already installed; no uninstall receipt was needed.'
    fi
    ;;
  remove)
    [[ ! -L $state_root && ! -L $state_dir ]] || { echo 'Refusing symlinked state path.' >&2; exit 2; }
    if [[ ! -e $receipt ]]; then
      echo 'No package receipt. Dependencies installed manually or before make deps-install are left unchanged.'
      exit 0
    fi
    [[ -f $receipt && ! -L $receipt ]] || { echo 'Refusing unsafe package receipt.' >&2; exit 2; }
    receipt_header=$(head -n 1 "$receipt")
    case $receipt_header in
      "$header_v1") mapfile -t owned < <(tail -n +2 "$receipt" | sed '/^$/d' | sort -u) ;;
      "$header")
        receipt_state=$(sed -n '2s/^state=//p' "$receipt")
        [[ $receipt_state == installed || $receipt_state == installing ]] || { echo 'Unknown receipt state.' >&2; exit 2; }
        if [[ $receipt_state == installing ]]; then
          echo "An installation was interrupted. The receipt lists its planned packages, but automatic removal is unsafe because the package transaction may have changed concurrently. Inspect the receipt and APT state manually: $receipt" >&2
          exit 3
        fi
        mapfile -t owned < <(tail -n +3 "$receipt" | sed '/^$/d' | sort -u)
        ;;
      *) echo 'Unknown receipt format.' >&2; exit 2 ;;
    esac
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
