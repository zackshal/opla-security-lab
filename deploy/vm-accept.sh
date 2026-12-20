#!/usr/bin/env bash
set -euo pipefail

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
config=${VM_CONFIG:-$HOME/.config/opla-security-lab/vms.toml}
image_dir=${OPLA_IMAGE_DIR:-$HOME/.local/share/opla-security-lab/images}
image="$image_dir/debian-13-genericcloud-amd64-verified.qcow2"
url="https://cloud.debian.org/images/cloud/trixie/latest/debian-13-genericcloud-amd64.qcow2"
sum_url="https://cloud.debian.org/images/cloud/trixie/latest/SHA512SUMS"
key="$HOME/.ssh/opla-lab-ed25519"

command -v python3 >/dev/null || { echo 'missing: python3' >&2; exit 2; }
command -v qemu-system-x86_64 >/dev/null || { echo 'missing: qemu-system-x86_64' >&2; exit 2; }
test -r /dev/kvm -a -w /dev/kvm || { echo '/dev/kvm is not accessible' >&2; exit 2; }

mkdir -p "$image_dir" "$(dirname -- "$config")" "$HOME/.ssh"
chmod 700 "$image_dir" "$(dirname -- "$config")" "$HOME/.ssh"

if [[ ! -s "$key" || ! -s "$key.pub" ]]; then
  ssh-keygen -q -t ed25519 -f "$key" -C opla-security-lab -N ''
  chmod 600 "$key"; chmod 644 "$key.pub"
fi

if [[ -s "$image" ]] && ! qemu-img check "$image" >/dev/null 2>&1; then
  echo "Invalid cached Debian image: $image" >&2
  exit 2
fi
if [[ ! -s "$image" ]]; then
  tmp="$image.part"
  curl --fail --location --retry 3 --output "$tmp" "$url"
  curl --fail --location --retry 3 --output "$tmp.SHA512SUMS" "$sum_url"
  expected=$(awk '$2 == "debian-13-genericcloud-amd64.qcow2" {print $1}' "$tmp.SHA512SUMS")
  actual=$(sha512sum "$tmp" | awk '{print $1}')
  [[ -n "$expected" && "$expected" == "$actual" ]] || { echo 'Debian image SHA-512 verification failed' >&2; exit 2; }
  mv -- "$tmp" "$image"
  rm -f -- "$tmp.SHA512SUMS"
fi

digest=$(sha256sum "$image" | awk '{print $1}')
if [[ ! -e "$config" ]]; then
  python3 "$root/deploy/vms.py" init --config "$config"
fi

sed -i \
  -e "s|^base_image = .*|base_image = \"$image\"|" \
  -e "s|^base_image_sha256 = .*|base_image_sha256 = \"$digest\"|" \
  -e 's|^ssh_user = .*|ssh_user = "debian"|' \
  -e "s|^ssh_public_key = .*|ssh_public_key = \"$key.pub\"|" \
  -e "s|^ssh_private_key = .*|ssh_private_key = \"$key\"|" \
  "$config"

make --no-print-directory vm-up VM_CONFIG="$config"
inventory=$(python3 "$root/deploy/vms.py" inventory --config "$config")
test -s "$inventory" || { echo "Ansible inventory is missing: $inventory" >&2; exit 2; }
uv run --with ansible-core --no-project -- ansible all_opla_vms -i "$inventory" -m ping
make --no-print-directory vm-status VM_CONFIG="$config"
echo "OPLA_VM_ACCEPT PASS"
