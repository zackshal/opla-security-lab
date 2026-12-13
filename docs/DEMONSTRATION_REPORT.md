# OPLA demonstration report

Это русскоязычный сводный результат штатной демонстрации. Он разделяет
OFFLINE, SYNTHETIC, OPERATOR-VERIFIED и LIVE NOT TESTED и не подменяет
отсутствующие журналы гостевой VM фиктивными материалами.

Date: 2026-12-13. Revision: `development/autonomous-offline`, commit
`e3a6bee360963de0a568eedd0b7271a1582dd7e3`. This is a readiness report, not a
claim that the live demonstration ran.

## Result

OFFLINE acceptance is PASS: the final operator `make ci-offline` gate is 1068
tests with 0 skips; service process runtime is 28/28 PASS. The latest
documentation check reports 74 Markdown files, 294 local
links, 29 CLI examples and 0 errors. LIVE
demonstration is BLOCKED/NOT TESTED because `.agent-kit/LIVE_SCOPE.json` has
`approved: false` and no executable host/resources/operations. The operator has
reported a running `opla-runtime` on `virbr78` with guest `192.168.78.10/24`
and `ens1`; SSH host-key verification and interactive SSH were subsequently
confirmed by the operator. These are OPERATOR-VERIFIED runtime facts, not a
complete current evidence manifest; this sandbox cannot access host libvirt/KVM.

## Existing materials

`assets/demo/` contains a local CLI recording and user-supplied historical
observations. `observed-results.json` explicitly says it was not independently
rerun; it is SYNTHETIC/HISTORICAL evidence. It does not prove VM, service,
network, IDS, monitoring, backup or release acceptance. No new live logs,
metrics, terminal transcript or screenshots were fabricated or added.

## Demonstration coverage

Детальная карта всех 20 демонстрационных направлений находится в
[каталоге демонстраций](demonstrations.md). Для каждого направления там
указаны назначение материала, исходный код, тесты, безопасный пример и
фактический статус. Сводная таблица ниже группирует эти результаты и не
заменяет детализацию каталога.

| Area | Result | Basis |
|---|---|---|
| VM/SSH readiness | OPERATOR VERIFIED / PARTIAL | guest identity and SSH confirmed; current host manifest absent |
| Services/network/components | BLOCKED / NOT TESTED | provisioning inventory shows missing OPLA components |
| CLI, correlation, reports | PASS OFFLINE / SYNTHETIC available | tests and `assets/demo/services/transcript.json` |
| monitoring, telemetry, IDS | NOT TESTED live | contracts/fixtures only |
| evidence and release artifacts | PASS OFFLINE | verifier/exporter tests and existing artifacts |
| backups | NOT TESTED | no approved restore target |

## Required handoff

The operator must provide the permission fields and execute
`docs/DEMONSTRATION_RUNBOOK.md` on the approved host. The resulting evidence
must be independently reviewed before any FULL LIVE PASS or release claim.

## Local handoff checks — 2026-12-13

These are real commands executed in this checkout; they are local/offline
results and not LIVE evidence.

| Command | Result | Meaning |
|---|---|---|
| `python3 bin/opla-cli.py system resources` | PASS, exit 0 | Read-only inventory found shared `opla-monitoring`; no resources changed |
| `python3 bin/opla-cli.py system services` | PASS, exit 0 | Local service contract response; all services `NOT_STARTED`, no production readiness claimed |
| `python3 bin/opla-cli.py system audit` | exit 0, overall `NOT TESTED` | Static source/config inventory PASS; P14–P21 runtime verification remains absent |
| `python3 bin/opla-cli.py scenario validate syn-scan-baseline` | PASS, exit 0 | Scenario schema/identifier accepted; execution disabled |
| `python3 bin/opla-cli.py scenario plan syn-scan-baseline` | PASS, exit 0 | Bounded isolated plan rendered; no VM or traffic executed |
| `python3 bin/opla-cli.py system versions` | BLOCKED, exit 3 | netlink socket denied by sandbox; no host probing performed |
| `python3 tools/record-service-demo.py` | BLOCKED | local evidence worker could not bind AF_UNIX: `Operation not permitted` |

The service-demo failure is an environment limitation, not a successful service
demonstration. No new demo artifact was generated and no synthetic output is
presented as LIVE evidence.
# Restore evidence reconciliation

Доступный independent-restore bundle проверен: SHA256 6/6 PASS, boot и image
comparison PASS, но его console log фиксирует неуспешный запуск test cluster и
финальный recheck подтверждает `DATABASE_RESTORE=PASS`, 3 public tables and 15
rows, row-count comparison PASS, and loopback HTTP 200 (10703 bytes). Console
logs are 2/2 and final evidence is 4/4. Full row-content and ACL/ownership
comparison remain NOT TESTED; earlier failures remain historical.

## Defensive LIVE readiness

Текущий гостевой inventory подтверждает только базовую VM readiness. `ansible/site.yml`
явно требует Debian 13, dedicated host, отдельный `opla_interface`, compiled BPF
object, Docker Compose и секреты через vault. `bin/prepare-image.sh` относится к
Debian 12 role-image и не должен запускаться поверх stateful VM.

Required runtime packages: clang/LLVM, libbpf-dev, bpftool, iproute2, nftables,
nginx, Suricata, Docker Compose and Zabbix stack. Они отсутствуют в guest;
поэтому XDP, Suricata, nginx, Zabbix и telemetry имеют статус LIVE NOT TESTED.
Безопасный handoff и критерии receipts находятся в
[`MODULE_ACCEPTANCE_MATRIX.md`](MODULE_ACCEPTANCE_MATRIX.md) и
[`DEMONSTRATION_RUNBOOK.md`](DEMONSTRATION_RUNBOOK.md).
