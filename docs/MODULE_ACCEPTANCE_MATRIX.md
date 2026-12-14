# OPLA module acceptance matrix

Итог текущего цикла: `OFFLINE_ACCEPTANCE=PASS`;
`COMPONENT_FUNCTIONAL_ACCEPTANCE=PASS` в пределах выполненных проверок;
`FULL_LIVE_ACCEPTANCE=BLOCKED`. Полная многомашинная полигонная приёмка не
подменяется synthetic-доказательствами и остаётся отдельным эксплуатационным
этапом.

Это единая русскоязычная карта приёмки двенадцати групп компонентов. Для
каждой строки отдельно указаны назначение проверки, безопасное offline или
synthetic-доказательство, требуемое live-доказательство и фактический статус.
`PASS offline` не означает работоспособность службы на гостевой VM; статусы
`NOT TESTED`, `BLOCKED` и `MANUAL` требуют отдельной ручной приёмки.

Revision under review: `development/autonomous-offline`, `7a8baa7e59764a90ddddc1da923a954d37b14061`.
The working tree was already dirty. Statuses below distinguish OFFLINE, LIVE,
SYNTHETIC and MANUAL evidence. No live PASS is inferred from a contract test.

| Module / dependency | Acceptance criterion | OFFLINE evidence | LIVE evidence required | Status |
|---|---|---|---|---|
| VM lifecycle / libvirt / QEMU | Only approved `opla-runtime`, correct image identity, start/stop/SSH | lifecycle contracts; candidate inventory; operator readiness and verified SSH note | host/guest evidence, domain state and guest SSH | LIVE OBSERVED: `opla-runtime` running, KVM, persistent, 2 vCPU/4 GiB; functional lifecycle review remains BLOCKED |
| CLI and lab ownership | CLI help, explicit lab selection, ownership/fail-closed cleanup | `make ci-offline`; CLI tests; `assets/demo/services/transcript.json` | terminal transcript against approved lab | PASS offline / NOT TESTED live |
| Network isolation | dedicated bridge/subnet, no unintended forwarding, protected domains unchanged | topology and admission contracts | bridge XML, routes/nft snapshots and protected-domain inventory | LIVE OBSERVED: `virbr78`/192.168.78.1 and guest `ens1`/192.168.78.10; nft/routes/protected inventory NOT TESTED |
| XDP build/load/policy | trusted artifact, verifier, bounded state and rollback | XDP/security tests; packet harness; isolated fixture | kernel verifier load/cleanup PASS; no ens1 attach; live counters/attach not performed | PASS verifier/fixture; attach/counters NOT TESTED |
| Suricata IDS/IPS | config validity, EVE event, safe export integrity | rules/checkers and synthetic reports | config test PASS; benign PCAP EVE export PASS; rules/control service not tested | PASS config/fixture; rules/service NOT TESTED |
| nginx / HTTP controls | service state, bounded safe HTTP fixture, 200/429 evidence | staging and scenario tests | local guest request 127.0.0.1:8081 HTTP 200; Apache TCP/80 and Zabbix 8080 preserved | PASS loopback/config; rate-limit stress NOT TESTED |
| Monitoring / telemetry | collector, Zabbix/metrics path, timestamps and continuity | monitoring tests and contracts | service status, metrics samples, dashboard/API export | LIVE VERIFIED: guest Compose/API, 49 items and local-bridge one-shot; dashboard/history not tested |
| Package provenance / delivery | exact Debian 13 amd64 versions, dependency closure, source, `.deb` SHA-256 and SBOM | host apt metadata only | verified bundle receipt and post-delivery manifest | PARTIAL metadata: candidate versions/SHA index fields recorded; no `.deb` bundle, closure, SBOM or delivery receipt |
| Synthetic IDS events | fixture accepted, correlated, attributed as synthetic | fixture/report tests | optional only if operator authorizes fixture injection in guest | PASS synthetic / MANUAL |
| Correlation and incident reports | source provenance, correlation limits, report export | 29 correlator tests PASS; 28 service-process tests PASS; synthetic receipt hashed | report generated from retained live logs | PASS synthetic / NOT TESTED live |
| Evidence collection | manifest, unique hashes, safe paths, command/exit code metadata | `verify-evidence.py --check live-acceptance-output`: BLOCKED; mandatory bundle absent | complete manifest from one approved run | BLOCKED: incomplete ci/live bundle |
| Backup integrity | backup and restore on approved copy, hash match | backup contracts only | logical backup receipt, host transfer, cold-image receipt and independent restore/hash check | PASS / LIVE VERIFIED: full disk backup, image integrity, content equivalence, read-only inspection, restore boot/network isolation, database restore, row counts, HTTP recovery and shutdown PASS; full row content and ACL/ownership NOT TESTED |

## Оставшаяся defensive LIVE-приёмка

| Компонент | Критерий PASS | Зависимости и безопасная проверка | Evidence | Failure / rollback | Текущий статус |
|---|---|---|---|---|---|
| XDP/eBPF | object identity, verifier PASS, bounded counters and detach | Debian 13 kernel, clang/LLVM, libbpf-dev, bpftool, `/sys/fs/bpf`; syntax check, read-only policy validation, bounded synthetic fixture | object SHA, verifier and `bpftool` logs, counters, detach receipt | build/load failure; restore approved policy | BLOCKED: packages/evidence absent |
| Suricata | `suricata -T` PASS, active unit, synthetic EVE event | package/rules; config test and fixture JSON parser check, no attack traffic | version/config, unit status, EVE hash | restore reviewed config; stop only approved unit | BLOCKED: absent |
| nginx | `nginx -t` PASS and normal local HTTP response | package and explicit port ownership; Apache TCP/80 preserved | config, listener and loopback transcript | remove staged config; do not stop Apache | BLOCKED: Apache owns 80 |
| Zabbix | stack health, API version and synthetic metric accepted | Docker Compose, reviewed tags, bounded storage, localhost bindings | compose hash, health/API/metric receipt | rollback approved stack only; preserve PostgreSQL main | LIVE VERIFIED: guest stack healthy, API 7.0.19, localhost 8080/10051, 49 items; dashboard/history not tested |
| Telemetry | one selected context delivers validated records with retry provenance | host `bridge.py` via `monitoring/manage.sh` OR guest `local-bridge.py` via Ansible unit | context, schema, ACK/outbox, timestamped log | stop selected collector and retain outbox | LIVE VERIFIED: guest `local-bridge.py --once` exit 0 and snapshot log; detector fields remain disabled |

OFFLINE/SYNTHETIC results cannot be promoted to LIVE VERIFIED without fresh
operator receipts.
| Release artifacts | reproducible bundle, approved digest, report artifacts | offline DOCX/PDF and release tests | operator sign-off against live manifest | PASS offline / MANUAL |

## Zabbix event lifecycle acceptance — 2026-12-14

| Criterion | Evidence | Status |
|---|---|---|
| Synthetic PROBLEM → RECOVERY lifecycle | events `34` → `35`, item `50300`, trigger `25159`, 2 s interval, 11 s duration; source receipt SHA-256 recorded in `docs/thesis/results.md` | `ZABBIX_EVENT_LIFECYCLE_ACCEPTANCE=PASS` |
| Zabbix action execution and receiver receipt | No action/receiver receipt in the supplied run | `ZABBIX_ACTION_DELIVERY=NOT_TESTED` |
| External Gmail SMTP delivery | External route remains blocked at TLS connection stage | `EXTERNAL_SMTP_DELIVERY=BLOCKED` |
| Full multi-machine live acceptance | Mandatory live bundle and external delivery criteria remain incomplete | `FULL_LIVE_ACCEPTANCE=BLOCKED` |

## Read-only defensive status receipt — 2026-12-14

`make defensive-status` завершился с exit 0 и сохранил фактический receipt.
XDP: `BLOCKED` (CAP_SYS_ADMIN/CAP_BPF/CAP_NET_ADMIN/CAP_PERFMON недоступны для
полного probe), attach/load не выполнялись. Suricata ruleset: PASS, 6 правил,
SHA-256 зафиксирован; offline `suricata -T` с временным writable log-dir и
явным OPLA ruleset — PASS (`rc=0`). `ens1_touched=false`, изменения сети
отсутствуют.

## Practical-work mapping

PW-01 (stand/isolation/HTTP/XDP), PW-02 (threshold comparison), PW-03
(collector recovery), PW-04 (TCP/80 policy), and PW-05 (HTTP keepalive and
429) are represented in `docs/practical-work-registry.md`. They remain PARTIAL
until the original assignment/passport and corresponding manual/live evidence
are supplied. `assets/demo/observed-results.json` is user-supplied historical
output, not a rerun.

## Current guest provisioning evidence — operator report

## Deployment consistency and canonical path

The canonical deployment contract is `ansible/site.yml` for the dedicated
Debian 13 security node, with an explicit, separately supplied data interface;
the operator-confirmed `ens1` is management/SSH and must not be inferred as
data. The Debian 12
path in `bin/prepare-image.sh` remains the role-image/fixture preparation path;
it is not run over the existing VM. `ansible/playbooks/preflight.yml` and
`provision.yml` remain host lifecycle helpers.

Telemetry has two explicit deployment modes. The Ansible guest unit
`opla-telemetry.service.j2` runs `monitoring/local-bridge.py` inside the guest.
The host-side/CLI mode runs `monitoring/bridge.py` through `monitoring/manage.sh`;
it resolves the guest management address and sends bounded Zabbix records.
`tests/test_monitoring.py` covers the latter mode. They must not both be
enabled as collectors for the same deployment.

The ingested operator bundle reports a Debian 13 partially configured guest, not an empty or
disposable image: kernel `6.12.90`, KVM, hostname `shalashovzk`,
`ens1`/`192.168.78.10/24`, networking and SSH active, zero failed units, SSH
host-key verification, Apache2 on TCP/80 and PostgreSQL 17 on TCP/5432. The
PostgreSQL cluster is reported `online,recovery`, contains `db_customers`, its
data directory is 156 MiB, and `/var/www` is 20 KiB. nginx,
Suricata and Zabbix are inactive; no OPLA/XDP/BPF units or `bpftool`, `clang`,
`suricata`, `nginx`, `zabbix` commands were found. This is LIVE OBSERVED from
the checksum-verified operator bundle, not functional component acceptance.

| Provisioning area | Repository contract | Guest result | Consequence |
|---|---|---|---|
| Platform | Debian 12/13 amd64, apt, QEMU/KVM (`ansible/platforms/debian-amd64.yml`) | Debian 13/KVM reported | PARTIAL; host/arch transcript required |
| Dependencies | `bin/prepare-image.sh` declares clang/LLVM/libbpf/bpftool/PyYAML/nginx/Suricata/nftables | OPLA commands absent | XDP/IDS/HTTP BLOCKED |
| Runtime deployment | `ansible/site.yml` installs `/opt/opla`, packages, units and monitoring | No OPLA/XDP/BPF units | Not provisioned |
| HTTP ownership | `ansible/site.yml` starts nginx with `security/nginx/opla-l7.conf` | Apache2 owns TCP/80 | Resolve port conflict before nginx |
| Monitoring | `monitoring/compose.yaml` binds localhost 8080/10051 and uses container PostgreSQL | Zabbix inactive; host PostgreSQL 17 contains operator data | No host 5432 mapping is declared for the compose DB; preserve `db_customers`, confirm owner and backup before any action |
| Services | `ansible/templates/opla-xdp.service.j2`, `opla-telemetry.service.j2`, `deploy/systemd/opla-service@.service` | No matching units | NOT TESTED |

[`live-observed-manifest-20261213.json`](evidence/live-observed-manifest-20261213.json)
records the source bundle, 16/16 SHA-256 checks and its intentionally BLOCKED
status. `bin/prepare-image.sh` builds Debian 12 role images; `ansible/site.yml` deploys
the stack to an explicitly dedicated Debian 13 node. Neither path was executed.

The operator-reported `ens1` is the current guest management/SSH interface; it
is not evidence that `ens1` is a valid protected data interface. A live run must
provide separate management and data interface identities and pass the
`opla_allow_management_interface: false` preflight check.

The guest is stateful and must be treated as non-disposable. Before provisioning,
record PostgreSQL owner/cluster state, Apache2 owner, `/var/www` and database
backup hashes. Restore testing must use an approved separate destination and
must not alter the source cluster or recovery state.

Remaining runtime decisions are operational, not competing repository
architectures: approve the existing Apache2-to-nginx TCP/80 transition,
confirm PostgreSQL/backup ownership, approve the BPF object digest and build
manifest, and authorize execution of `ansible/site.yml` on the named guest.

## Acceptance vocabulary

`PASS` means the stated evidence exists and matches the criterion. `PARTIAL`
means only some layers are evidenced. `SYNTHETIC` means fixture or local mock
execution. `MANUAL` means an operator must execute and attest it. `BLOCKED` and
`NOT TESTED` are not release approval.

## Existing-runtime authenticated receipt — 2026-12-14

| Criterion | Result | Evidence |
|---|---|---|
| Zabbix API and host identity | PASS: 7.0.19, `shalashovzk`, hostid `10673` | `release-artifacts/evidence/zabbix-dashboard-history-20261214.json` |
| OPLA dashboard | PASS: one existing dashboard, five pages | same receipt |
| Telemetry history | PASS: three sequential samples for `http.up`, `http.status`, `http.latency`, 5-second interval | same receipt |
| Synthetic SMTP receiver | PASS: two local synthetic messages accepted | `synthetic-smtp-receipt-20261214.json` |
| Zabbix automatic PROBLEM/RECOVERY | NOT TESTED | event/action receipt absent |
| Gmail external delivery | BLOCKED | STARTTLS route unavailable on 465/587 |
