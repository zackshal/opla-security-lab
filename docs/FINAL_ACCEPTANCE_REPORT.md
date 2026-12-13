# OPLA Security Lab — Final Engineering & Release Acceptance

Дата проверки: 2026-12-14. Ветка: `development/autonomous-offline`. Базовый
commit: `e3a6bee360963de0a568eedd0b7271a1582dd7e3`. Рабочее дерево было dirty
до начала проверки; существующие изменения сохранены.

## Executive Summary

Offline-инженерная проверка текущего дерева завершена успешно: structural check
и финальный операторский `make ci-offline` — PASS, 1068 тестов пройдены, 0 пропущено, документация
проверена без ошибок. Live acceptance не завершена: `LIVE_SCOPE.json` содержит
`approved: false`, а текущая sandbox-сессия не имеет доступа к libvirt/KVM,
runtime-ресурсам. Оператор отдельно подтвердил host-key и интерактивный SSH к
гостю; это не заменяет полный runtime evidence bundle. Итоговый статус: **PARTIAL / NOT RELEASE-READY
FOR FULL LIVE CLAIM**.

## Requirements Coverage

| Область | Offline | Live | Доказательство |
|---|---|---|---|
| CLI, lifecycle, error handling | PASS | BLOCKED | `make ci-offline`, lifecycle tests |
| XDP build/load/policy/security | PASS | NOT TESTED | XDP tests; verifier/attach не запускались |
| VM/data-network isolation | PARTIAL | BLOCKED | contract tests; QEMU/bridge/nft не проверялись |
| Suricata/nginx/Zabbix | PARTIAL | NOT TESTED | mock/contract tests; реальные службы не проверялись |
| Evidence/provenance | PASS (структура) | NOT TESTED | verifier and artifact tests |
| Requirements source/passport | BLOCKED | BLOCKED | оригиналы отсутствуют в checkout |

Полная трассировка находится в [requirements-traceability.md](requirements-traceability.md).

## Implementation Summary

Текущая реализация содержит fail-closed CLI/lifecycle contracts, проверку
артефактов и ownership, root-owned handoff для privileged helpers, XDP staging
guards, rollback для unreceipted attachment, offline scenario runner и
экспортёры отчётов. Изменения были pre-existing/user-owned и не перезаписывались.

## Test Results

| Команда | Результат |
|---|---|
| `python3 .agent-kit/v2/check.py --repo .` | PASS; LIVE declaration BLOCKED |
| `python3 tests/check.py` | Intermediate historical run; superseded by final gate below |
| `make ci-offline` | Operator final PASS; 1068 tests, 0 skips |
| Service process runtime | Operator PASS; 28/28, moved-adapter lifecycle PASS | Production validation unchanged |
| `tools/check-documentation.py` | PASS; 74 Markdown, 294 links, 29 CLI examples, 0 errors |
| shell/Python/YAML/packet gates | PASS |

Пропуски и ограничения не превращены в PASS. Ядро BPF, kernel verifier, KVM,
реальный network traffic, Suricata/nginx/Zabbix runtime и crash/race recovery
не запускались.

## Runtime Readiness

The operator evidence bundle at `/home/k3rnel_co0n/opla-live-evidence/20261213T134136Z`
was checksum-verified: **16/16 SHA-256 PASS**. It records `opla-runtime`
running under KVM, `virbr78`, guest `shalashovzk`, Debian 13.5, management
`ens1`/`192.168.78.10/24`, active SSH/Apache2 and PostgreSQL 17 on 5432.
It also records the absence of nginx, Suricata, Zabbix, Docker, clang and
bpftool. This is LIVE OBSERVED inventory, not functional defensive acceptance.
The schema is [`ci/live/manifest-schema.json`](../ci/live/manifest-schema.json);
the integrated manifest is
[`live-observed-manifest-20261213.json`](evidence/live-observed-manifest-20261213.json)
and is intentionally BLOCKED.

Операторские сведения и запись в `.agent-kit/STATE.md` подтверждают
ограниченную runtime readiness: `opla-runtime`, проверенный ED25519 host key и
интерактивный SSH к `192.168.78.10`, guest `ens1 UP 192.168.78.10/24`,
`networking` и `ssh` active. ICMP не отвечает и остаётся UNKNOWN/contradictory.
Это не заменяет свежий host-preflight manifest. Текущие `virbr78`,
`192.168.78.1/24`, XML, изоляция, protected-domain inventory, компоненты,
recovery и backups требуют `REQUIRES_REVALIDATION`/`BLOCKED` evidence.

## P0 provisioning completion status

Provisioning is **BLOCKED**, not complete. `bin/prepare-image.sh` describes a
Debian 12 role-image path, while `ansible/site.yml` describes a dedicated
Debian 13 deployment path. The current guest inventory lacks the declared OPLA
dependencies and units; Apache2 owns TCP/80. The operator must select the
canonical deployment path, telemetry model, secret/database ownership and HTTP
port ownership before installation. No provisioning command was executed.

## Evidence Index

- Structural output: command above, exit 0, current checkout.
- Offline gate: `make ci-offline`, exit 0, 2026-12-13.
- Final operator gate after fixture ownership and umask hardening: exit 0, 1068
  tests, 0 skips; service process runtime 28/28; documentation checker 73
  Markdown/294 links/29 CLI examples/0 errors.
- Historical machine-readable evidence: `docs/evidence/offline-session-2026-12-10-admission-fix.json`.
- Current traceability: `docs/requirements-traceability.md`.
- Current work log: `docs/codex/WORKLOG.md`.

## Remaining Blockers

- LIVE_SCOPE is not approved and dedicated-host access is unavailable in this session; operator SSH evidence is recorded separately and is not independently captured here.
- Original technical assignment and project passport are absent, so source requirements cannot be independently revalidated.
- Kernel verifier/attach, live services, VM lifecycle, isolation, recovery and backup restore remain untested.
- XDP filesystem race/crash behavior and independent archive provenance remain limitations.

## Manual Acceptance Checklist

1. On the explicitly approved owner host, run the read-only preflight and record
   host, libvirt, bridge, image and protected-domain evidence.
2. Verify candidate Debian 12/13 x86_64 identity and immutable backing chain.
3. Create/start only the approved isolated runtime, then capture guest interface,
   SSH, services, resources and isolation evidence.
4. Run bounded lab scenarios and collect XDP, Suricata, HTTP, monitoring and
   continuity evidence.
5. Verify hashes, provenance, backup and restore on an approved copy.
6. Run independent reviewer sign-off against the completed evidence manifest.

## Release Readiness

Offline release preparation: **PASS**. Full release acceptance: **BLOCKED/PARTIAL**

## Publication preparation

The working tree contains pre-existing and current user changes; no commit,
push, merge or destructive Git operation was performed. Before staging, include
only reviewed source, tests, documentation, approved evidence and release
artifacts. Exclude generated caches, `*.pyc`, temporary runtime output,
credentials, host-specific manifests and duplicate Agent Kit distributions;
the repository `.gitignore` records these exclusions. The canonical agent
configuration is `.agent-kit/`, `.agents/` and `.codex/`.

Suggested logical commits:

1. `fix: make offline service adapter fixtures owner-controlled`
2. `test: cover adapter fixture modes under common umasks`
3. `docs: deliver reproducible demonstration catalog and runtime handoff`
4. `chore: define publication exclusions and canonical agent configuration`

These are proposals only; staging and commit remain under repository owner
control.
until the mandatory live checks and missing source materials are supplied.

## Demonstration readiness addendum

The module matrix, operator runbook, demonstration report and live acceptance
report are in `docs/MODULE_ACCEPTANCE_MATRIX.md`,
`docs/DEMONSTRATION_RUNBOOK.md`, `docs/DEMONSTRATION_REPORT.md` and
`docs/LIVE_ACCEPTANCE_REPORT.md`. They preserve the OFFLINE/SYNTHETIC/LIVE/MANUAL
distinction and list the exact operator permissions needed for a future run.

## Final Verdict

**PARTIAL — offline engineering gate passed; FULL LIVE PASS is not claimed.**
No active attack, exploit, VM mutation, BPF load, network change, external service
access, push or merge was performed.

Independent restore evidence: `RESTORE_BOOT=PASS`, working-image check/compare,
network isolation and read-only inspection PASS; restore hashes 6/6, console
logs 2/2 and final evidence 4/4 PASS. `DATABASE_RESTORE=PASS`, row-count
comparison PASS and HTTP recovery PASS (loopback HTTP 200, 10703 bytes).
Original VM is running and restore VM is shut off with no interfaces. Full
row-content equality and ACL/ownership restoration remain NOT TESTED. FULL LIVE
remains BLOCKED for defensive components.
