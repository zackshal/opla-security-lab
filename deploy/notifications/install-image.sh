#!/bin/sh
set -eu
IMAGE_TAR=${1:-/tmp/opla-smtp-receiver-image.tar}
EXPECTED_SHA=e72c3f999da38c84b41ff107d13029d57f358c55ae77a850e4cd24a083b687cd
EXPECTED_FREE=2147483648
[ "$(id -u)" -eq 0 ] || { echo 'BLOCKED: run with sudo on opla-runtime' >&2; exit 2; }
[ -r "$IMAGE_TAR" ] || { echo "BLOCKED: image not found: $IMAGE_TAR" >&2; exit 2; }
[ "$(sha256sum "$IMAGE_TAR" | awk '{print $1}')" = "$EXPECTED_SHA" ] || { echo 'BLOCKED: image SHA-256 mismatch' >&2; exit 2; }
free=$(df -B1 --output=avail / | tail -1 | tr -d ' ')
[ "$free" -ge "$EXPECTED_FREE" ] || { echo "BLOCKED: less than 2 GiB free ($free)" >&2; exit 2; }
docker load --input "$IMAGE_TAR"
docker image inspect opla/synthetic-smtp-receiver:20261214 >/dev/null
echo 'OPLA_RECEIVER_IMAGE_INSTALL=PASS'
