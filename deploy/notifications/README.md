# Temporary Zabbix notification receiver image

This image is used only for the authorized synthetic PROBLEM/RECOVERY test.
It binds to the network namespace selected by the harness, accepts exactly the
configured message count, writes an anonymized receipt, and exits. It has no
Gmail credentials and no external delivery path.

The verified base-image digest and image SHA-256 are recorded in
`image-manifest.json`. The offline tar and `install-image.sh` perform SHA-256
and 2 GiB free-space checks before loading the image. Installation changes only
the local Docker image store; it does not change interfaces, routes,
capabilities, or persistent services.
