# OPLA штатная демонстрация

Документ описывает воспроизводимую штатную демонстрацию и границы её
доказательств. Англоязычные названия команд и файлов оставлены без перевода,
чтобы команды можно было копировать непосредственно из репозитория.

This runbook is executable only on the explicitly approved owner host. The
current `.agent-kit/LIVE_SCOPE.json` is `approved: false`; therefore this
session must stop after read-only reconciliation and must not run live commands.
Do not recreate or restart the running `opla-runtime` based on old `virbr77`,
`virbr177`, `ens3` or ARP-failure records.

## Required operator authorization

Record these fields in the approved scope before execution: dedicated host
identifier and owner; exact resource names (`opla-runtime`, its overlay and
bridge (current operator report: `virbr78`); exact CIDR/IP and guest account;
allowed read-only probes; allowed
non-destructive lifecycle actions; synthetic-fixture injection permission;
output directory; time limit; stop condition; rollback owner and procedure;
known-hosts/public-key source; and confirmation that `csu-*`, `audit-lab`,
source images, host routes, Wi-Fi/home networks and external targets are out of
scope. Credentials must be supplied through the approved host environment and
must not be copied into evidence.

## Evidence ingestion and remaining functional checks

The operator inventory bundle is accepted only after:

```bash
cd /home/k3rnel_co0n/opla-live-evidence/20261213T134136Z
sha256sum -c SHA256SUMS
```

The repository manifest contract is `ci/live/manifest-schema.json`;
`ci/live/verify-evidence.py` requires the full preflight, XDP before/after,
network snapshots, package inventories and client-continuity artifacts. The
current inventory bundle is therefore `LIVE OBSERVED / BLOCKED`, not a
verifier PASS.

After separate authorization and backup checkpoint, collect without attack
traffic: service health for every declared unit; `nginx -t` and a normal local
HTTP request; `bpftool` program/map identity and bounded defensive counters;
Suricata configuration plus one approved control fixture; Zabbix health,
dashboard and metric receipt; telemetry delivery receipt; synthetic event
correlation and incident report; then backup and restore to a separate approved
destination with independent SHA-256. Preserve PostgreSQL `db_customers` and
`online,recovery`, Apache2 and SSH management state. Missing artifacts remain
`NOT TESTED` or `BLOCKED`.

## Phase A — read-only preflight (manual)

### Current operator baseline

The operator reports a running Debian 13 guest (`shalashovzk`), kernel
`6.12.90`, `ens1` at `192.168.78.10/24`, active networking and SSH, zero failed
systemd units, verified ED25519 host key and successful interactive SSH login.
ICMP does not respond; this is recorded separately and does not invalidate the
confirmed administrative SSH path. Apache2 currently owns
TCP/80 and PostgreSQL listens on TCP/5432. nginx, Suricata and Zabbix are
inactive; no matching OPLA/XDP/BPF units exist; `bpftool`, `clang`, Suricata,
nginx and Zabbix executables are absent from PATH. This is a provisioning
baseline, not component acceptance evidence.

The baseline identifies the guest as a partially configured, stateful runtime,
not a disposable base image. PostgreSQL 17 contains `db_customers` and is
reported `online,recovery`; `/var/lib/postgresql` is 156 MiB and `/var/www` is
20 KiB. Do not start nginx until Apache ownership of TCP/80 is explicitly
resolved. The monitoring compose file does not publish PostgreSQL to the host,
but its localhost Zabbix ports and credentials must still be checked during
provisioning.

### Deployment capacity and package delivery gate

The guest has a 24 GiB virtual disk, 7.5 GiB root ext4, 5.3 GiB free, 480 MiB
swap, 2 vCPU and 4 GiB RAM. Keep at least 2 GiB free after every package
staging step. Do not place a QCOW2 backup or restore copy on guest root. Host
storage is also near capacity (about 40 GB available on a 92% full root and
about 32 GB available on a 97% full VM filesystem).

APT candidates exist for clang, LLVM, libbpf-dev, bpftool, nginx, Suricata,
Docker and Zabbix Agent, but packages are not installed and the APT archive
cache is empty. The guest has no default route. Preferred delivery is a
dependency-complete Debian 13 `.deb` bundle built on the approved connected
host, hashed/SBOM-recorded, and transferred over verified SSH on `ens1`.
Install only from the verified bundle. A temporary apt proxy requires a
separate network authorization and must be removed with a rollback receipt.

Before package delivery, capture `qemu-img info --backing-chain` and verify the
QCOW2 source. The reported allocation size and absence of listed libvirt
snapshots do not prove backup integrity. Create an external backup checkpoint
before provisioning; restore only to a separate approved destination.

The operator reports an MBR/DOS partition table, 7.53 GiB root, 480 MiB swap
and approximately 16 GiB unallocated inside a 24 GiB virtual disk. An existing
extended partition prevents treating root expansion as a routine action. Do
not repartition or grow root autonomously. After a verified cold backup, the
operator may separately approve a logical filesystem for `/var/lib/opla` and
monitoring data, or an approved secondary virtual disk. The backup must include
the QCOW2 backing chain and libvirt domain/network configuration.

APT simulation reports 133 newly installed, 0 upgraded and 0 removed. Record
this as dependency-resolution only. Package transfer, installation and the
post-install package manifest are still `NOT VERIFIED`.

From the checkout on the approved host:

```bash
bash ci/live/host-preflight-opla.sh
bash ci/live/inspect-opla-candidate.sh
make acceptance-check
```

Retain stdout/stderr, exit codes, timestamp, host identity, domain/network
inventory, candidate checksum, disk backing-chain result, and protected-domain
state. Stop if identity, scope, isolation, image, SSH, or resource gates fail.

## Phase B — bounded runtime demonstration (manual/live)

After explicit approval of the preflight, use only the repository's reviewed
launcher for the named runtime. Capture before/after snapshots; do not change
network mode, attach extra interfaces, load arbitrary BPF, generate hostile
traffic, exploit services, or touch protected VMs.

1. VM: `virsh domstate/dominfo/domiflist` and guest SSH identity.
2. CLI: `python3 bin/opla-cli.py --help`, `system services`, lab status.
3. Services: guest `systemctl is-active` for approved OPLA, SSH, networking,
   nginx, Suricata and monitoring services.
4. Network: bridge/domain XML, guest addresses/routes, bounded isolation rules.
5. Monitoring/telemetry: read-only metric samples and service/API health.
6. IDS: inject only the approved safe fixture, then collect Suricata EVE and
   scan-detector output; label every event SYNTHETIC.
7. Correlation/reporting: run the report CLI on retained logs and record its
   source manifest, limitations and output hash.
8. Evidence: produce manifest, hashes, transcripts, metrics and screenshots.
9. Backup: verify an existing approved backup and restore only to the approved
   separately approved copy; do not overwrite the source cluster, `db_customers`,
   `/var/www`, Apache state or PostgreSQL recovery state.
10. Release: hash the resulting bundle and obtain independent reviewer sign-off.

## Provisioning handoff — operator execution only

The guest currently lacks the OPLA runtime dependencies. Use one reviewed path,
after checkpoint and explicit approval:

- For a disposable role image, inspect `bin/prepare-image.sh victim`; it targets
  Debian 12 role images and declares clang/LLVM/libbpf/kernel headers, bpftool,
  iproute2, PyYAML, nginx, Suricata, nftables and related tools.
- For the current dedicated Debian 13 guest, inspect the approved Ansible path
  `ansible/site.yml` with `opla_dedicated_host=true`, explicit `opla_interface`,
  `opla_mode`, BPF object, network and reviewed Zabbix/PostgreSQL tags. It
  installs `/opt/opla`, nginx, Suricata, OPLA XDP/telemetry units and the
  containerized monitoring stack.

Before enabling nginx, identify the Apache2 owner of TCP/80; do not stop or
remove Apache automatically. PostgreSQL on TCP/5432 is a host listener, while
the repository monitoring stack uses containerized PostgreSQL, so ownership and
port exposure must be confirmed before `docker compose up`.

After provisioning, capture package versions, unit files, `systemctl is-active`,
`ss -ltnp`, nginx config test, Suricata config test, Zabbix API health, XDP
verifier/attach evidence and a complete manifest.

## Required deployment decisions before provisioning

Do not execute either path until the operator records the selected canonical
OS/workflow, authoritative telemetry model, secret path, PostgreSQL owner and
HTTP port owner. The source currently contains both Debian 12 image preparation
and Debian 13 dedicated-node deployment, both local and SSH telemetry models,
and separate Ansible/host-lifecycle playbooks. `ansible/site.yml` additionally
requires Docker Compose and a prebuilt BPF object but does not independently
verify the object's digest or compiler provenance.

## Stop conditions

Stop immediately on scope mismatch, unknown ownership, unexpected interface or
route, missing image/overlay, failed SSH identity, service mutation, failed
rollback, evidence hash mismatch, or any request to use attack/exploit traffic.
Preserve the partial evidence and report `BLOCKED` or `PARTIAL`.

## Evidence naming

Use a fresh operator-selected output directory outside the source tree when
possible. Each record must include UTC timestamp, branch/commit, command, exit
code, environment, scope, artifact path and SHA-256. Redact keys, passwords,
tokens, cookies and private host data. Synthetic, historical and live evidence
must be stored in separate subdirectories.
# Restore evidence note

Для принятия database restore требуются receipt запуска кластера 17/restorecheck,
успешный `pg_restore` и запрос таблиц/строк с SHA256-журналом. Отсутствие такого
receipt должен содержать запуск кластера, успешный `pg_restore`, запрос таблиц
и строк, а также SHA256. Финальный операторский bundle подтверждает
`DATABASE_RESTORE=PASS`, row counts 2/2/11 и loopback HTTP 200 (10703 bytes).
Полное сравнение содержимого строк и ACL/ownership не выполнялось.

## Defensive runtime handoff

Последовательность предназначена для явно согласованного dedicated guest и не
выполняется автоматически. Она не включает атакующий трафик.

1. Подтвердить cold-backup receipt, ресурсы, `opla-runtime`, `ens1` как
   management interface и отдельный разрешённый data interface. SSH-интерфейс
   не считать data interface.
2. Доставить проверенный `.deb` bundle через verified SSH/SCP или согласованный
   apt path; проверить SHA256, `apt-get --simulate` и свободное место.
3. Выполнить `ansible-playbook ansible/site.yml --check` с Debian 13,
   `opla_dedicated_host=true`, явным `opla_interface` и reviewed BPF object.
4. До nginx определить владельца TCP/80; выполнить `nginx -t`, Apache не
   останавливать автоматически.
5. Проверить XDP syntax/verifier/object SHA и counters на bounded synthetic
   fixture; attach/detach выполнять только после отдельного разрешения.
6. Выполнить `suricata -T`, service health и один synthetic EVE event без
   attack traffic.
7. Проверить `docker compose config`, localhost-only Zabbix bindings, API
   health и synthetic metric; не подключать stack к PostgreSQL 5432.
8. Выбрать ровно один context: host `bridge.py` через `monitoring/manage.sh`
   или guest `local-bridge.py` через `opla-telemetry.service`. Зафиксировать
   schema, ACK/retry/outbox; не запускать оба для одной лаборатории.
9. При ошибке остановить только согласованный компонент, сохранить журнал и
   outbox, вернуть staged configuration/package state и проверить SSH, Apache2
   и PostgreSQL.

## Recording and screenshot checklist

Запись итоговой демонстрации рассчитана на 10–15 минут. Номера сегментов и
имена файлов ниже являются checklist, а не утверждением о существующих
скриншотах.

| ID | Segment | Safe action / expected output | Screenshot | Evidence source | Status |
|---|---|---|---|---|---|
| REC-01 | Infrastructure | operator terminal capture of branch, revision and host/runtime probe commands | external `opla-final-demo/20261213T152121Z/recordings/REC-01-infrastructure.{log,mkv}` | operator-supplied; log SHA256 `d07d80e382bf15974c78152531862c9c4f01d499aafe911491e1a2a0cb30b524`, MKV SHA256 `86479eba245336741f9a91ab38f73eb0ed6e662ab1b697b7e0e4c648a15a35bd` | AVAILABLE EXTERNAL; not published |
| REC-02 | CLI/lifecycle | локальный `--help` и ownership contract | `assets/demo/recording/REC-02-cli.png` | offline artifacts | OFFLINE |
| REC-03 | Backup/restore | показать существующие sanitized receipts, без повторного restore | `assets/demo/recording/REC-03-backup-restore.png` | `docs/evidence/*receipt*.json` | LIVE VERIFIED |
| REC-04 | Synthetic defense | fixture parsing, correlation and report generation | `assets/demo/recording/REC-04-synthetic.png` | tests/assets, SYNTHETIC logs | SYNTHETIC |
| REC-05 | Runtime inventory | operator-provided service/package state | `assets/demo/recording/REC-05-runtime.png` | live manifest | LIVE OBSERVED |
| REC-06 | Defensive components | only after provisioning: XDP/Suricata/nginx/Zabbix/telemetry receipts | `assets/demo/recording/REC-06-defensive.png` | operator LIVE bundle | NOT TESTED |

No screenshot or recording is fabricated by this runbook; absent files remain
NOT RECORDED.

Host Zabbix observation is available as a terminal result, but it is not an
OPLA guest demonstration: the observed containers are Greenbone and host
10051 is globally bound. It may be used only as HOST OBSERVED evidence after
network ownership review.

## Execution checkpoint

Local checks recorded on 2026-12-14: Compose YAML parse PASS (exit 0), Docker
Compose unavailable (exit 1), synthetic monitoring/Suricata contracts 32 run / 2
environment skips / exit 0. No package install, image pull, service start or
LIVE component evidence was produced.
