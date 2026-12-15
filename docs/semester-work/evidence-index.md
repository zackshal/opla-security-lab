# Индекс доказательств

| Утверждение | Evidence | Тип | Статус |
|---|---|---|---|
| 1091 локальный тест | Вывод `make ci-offline` от 15.12.2026, рабочая копия a938f12 с изменениями | offline | PASS |
| XDP verifier load/cleanup | `docs/evidence/live-observed-manifest-20261213.json`, `defensive-status.json` | operator/component | PASS в заявленном scope |
| bounded XDP policy | `tests/test_xdp_scan_policy.py`, source и fixture tests | offline | PASS |
| Suricata ruleset | `release-artifacts/evidence/defensive-status.json`, `security/suricata/opla.rules` | offline | PASS |
| Zabbix API/dashboard/history | `zabbix-dashboard-history-20261214.json` | existing-runtime | PASS |
| PROBLEM/RECOVERY lifecycle | `zabbix-event-lifecycle-acceptance-20261214.json`, `.SHA256SUMS` | synthetic live | PASS |
| SMTP action delivery | `zabbix-action-67c6c468b249.json`, alerts 11/12 | synthetic existing-runtime | PASS |
| Предыдущий запуск | `zabbix-notifications-acceptance.json`; lifecycle PASS, receiver timeout, cleanup `BLOCKED:RuntimeError`, persistent media restored | synthetic existing-runtime | BLOCKED |
| Gmail STARTTLS | зафиксирован внешний TLS block | external | BLOCKED |
| Полная приёмка | `ci/live/verify-evidence.py` существует, имеющийся набор помечен OPLA_DRY_RUN=1 | live | BLOCKED |
| GitLab CI/CD | [Практика и результаты pipeline](../ci-cd-release-practices.md) | GitLab main e4f2f7d | FAILED |

Для каждого receipt сохраняются исходный JSON, timestamp и SHA-256; производные
CSV/PNG/SVG не заменяют исходник. Секреты и credentials из индекса исключаются.

## Правило цитирования

Ссылка на receipt указывает на файл и его класс: `offline`, `component`,
`existing-runtime`, `synthetic` или `full-live`. Если утверждение опирается на
PNG/SVG, рядом указывается исходный JSON. Если исходного файла нет, утверждение
помечается `NOT TESTED`, даже если его можно предположить по dashboard.
Исторический receipt не заменяет current-state receipt после переключения
branch.

## Проверка целостности

Перед экспортом выполняются SHA-256 для исходных evidence и проверяется запись
в manifest. Архив содержит собственные `MANIFEST.json` и `SHA256SUMS`, поэтому
преподаватель может проверить, что график и вывод не были подменены после
испытания. Пароли, private keys и тяжёлые образы намеренно исключаются.

