# Демонстрации

Материалы в `assets/demo/` — сохранённые пользовательские наблюдения, а не
новый live-прогон. Они иллюстрируют counters, HTTP 200/429 и границы сценария;
числа нельзя переносить на другой commit или объявлять доказательством защиты.

## Каталог модулей

| Модуль | Безопасный материал | Исходники | Тесты | Фактический статус |
|---|---|---|---|---|
| Архитектура | [topology.svg](figures/topology.svg), [architecture](architecture.md) | [bin/](../bin/) | `tests/test_microservice_architecture_docs.py` | OFFLINE |
| Структура репозитория | [docs README](README.md) | [README.md](../README.md) | документационная проверка | OFFLINE |
| CLI и ownership | [service transcript](../assets/demo/services/transcript.json) | [bin/opla-cli.py](../bin/opla-cli.py) | `tests/test_*cli*` | SYNTHETIC/OFFLINE |
| QEMU/KVM | [deployment](deployment.md) | [ansible/playbooks](../ansible/playbooks/) | lifecycle contracts | LIVE NOT TESTED |
| Network isolation | [dual-NIC topology](task-dual-nic-topology.md) | [bin/opla-network*.py](../bin/) | `tests/test_dual_nic_topology.py` | OFFLINE; LIVE NOT TESTED |
| eBPF/XDP | [XDP README](../xdp/README.md) | [xdp/](../xdp/) | `tests/test_xdp_*` | OFFLINE; LIVE NOT TESTED |
| Suricata | [security docs](security-model.md) | [security/suricata/](../security/suricata/) | `tests/test_suricata_*` | OFFLINE; LIVE NOT TESTED |
| nginx HTTP | [security HTTP scripts](../bin/security-http.sh) | [security/nginx/](../security/nginx/) | `tests/test_security_http*` | SYNTHETIC; LIVE NOT TESTED |
| Zabbix | [Zabbix guide](zabbix-guide.md) | [monitoring/setup.py](../monitoring/setup.py) | `tests/test_monitoring.py` | OFFLINE; LIVE NOT TESTED |
| PostgreSQL | [monitoring README](../monitoring/README.md) | [monitoring/sql/](../monitoring/sql/) | monitoring/config tests | OFFLINE; LIVE NOT TESTED |
| Telemetry | [monitoring README](../monitoring/README.md) | [monitoring/bridge.py](../monitoring/bridge.py), [local-bridge.py](../monitoring/local-bridge.py) | `tests/test_monitoring.py` | OFFLINE; LIVE NOT TESTED |
| Synthetic IDS events | [practical registry](practical-work-registry.md) | [security/](../security/) | fixture tests | SYNTHETIC |
| Correlation | [requirements traceability](requirements-traceability.md) | [bin/opla-event-correlator.py](../bin/opla-event-correlator.py) | correlation tests | OFFLINE/SYNTHETIC |
| Incident reports | [service transcript](../assets/demo/services/README.md) | [bin/opla-incident-report.py](../bin/opla-incident-report.py) | report exporter tests | SYNTHETIC/OFFLINE |
| Evidence manifest | [evidence index](evidence/README.md) | [security/evidence/](../security/evidence/) | evidence verifier tests | OFFLINE |
| Backup/restore | [acceptance matrix](MODULE_ACCEPTANCE_MATRIX.md) | [tools/verify-db-backup.sh](../tools/verify-db-backup.sh) | backup contract tests | LIVE VERIFIED: backup/restore PASS; row-content and ACL/ownership NOT TESTED |
| GitHub/GitLab CI | [CI contracts](../.github/workflows/) | [ci/](../ci/) | CI contract tests | OFFLINE |
| Hooks/skills/agents | [agent-kit state](../.agent-kit/STATE.md) | [.codex/](../.codex/), [.agents/](../.agents/) | structural check | OFFLINE |
| Automated testing | [final report](FINAL_ACCEPTANCE_REPORT.md) | [Makefile](../Makefile) | `make ci-offline` | OFFLINE: 1068 PASS, 0 SKIP (operator baseline) |
| Release acceptance | [matrix](MODULE_ACCEPTANCE_MATRIX.md), [runbook](DEMONSTRATION_RUNBOOK.md) | [release artifacts](../release-artifacts/) | documentation/evidence checks | PARTIAL; LIVE NOT TESTED |

`OFFLINE` означает проверку контракта или локального кода; `SYNTHETIC` —
безопасную fixture-демонстрацию; `LIVE NOT TESTED` означает отсутствие
фактического запуска на гостевой VM. Исторические изображения и результаты в
`assets/demo/` помечены источником и не заменяют текущую live-приёмку.
