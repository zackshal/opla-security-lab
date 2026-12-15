# Таблица результатов

| Проверка | Результат | Доказательство |
|---|---|---|
| Zabbix API | PASS, 7.0.19 | runtime.json |
| nginx identity | PASS | runtime.json, marker SHA-256 |
| `opla-telemetry.service` | ACTIVE, snapshots not yet readable without privileged access | runtime.json |
| три записи в Zabbix history | PASS: 3 sequential values, 5-second interval | `zabbix-dashboard-history-20261214.json` |
| `ens3` | NOT AVAILABLE | runtime.json |
| Suricata service | BLOCKED: configured `eth0` absent | Suricata log evidence |
| XDP | functional verifier evidence exists; live attach remains bounded/not on `ens1` | prior evidence |

## Zabbix synthetic event lifecycle — 2026-12-14

`ZABBIX_EVENT_LIFECYCLE_ACCEPTANCE=PASS`. На существующем host
`shalashovzk` (`hostid=10673`) временные `itemid=50300` и `triggerid=25159`
сформировали PROBLEM event `34` в `1797197421` и RECOVERY event `35` в
`1797197423`. Интервал перехода — 2 секунды, продолжительность испытания —
11 секунд. PROBLEM был принят с третьей попытки после обновления cache, RECOVERY
с первой. Bridge protocol и cleanup завершились успешно.

Исходный receipt: [`zabbix-notifications-acceptance.json`](../../release-artifacts/evidence/zabbix-notifications-acceptance.json),
SHA-256 `4d13cd4d4b0a272e575e787549e490e9cea308cbb311b7b3653f23028571eaf3`.
Производные данные: [`zabbix-event-lifecycle-acceptance-20261214.json`](../../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.json),
CSV и [SVG-график](../../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.svg).

`ZABBIX_ACTION_DELIVERY=NOT_TESTED`: фактическая обработка action и получение
SMTP receiver не подтверждены этим receipt. `EXTERNAL_SMTP_DELIVERY=BLOCKED`;
`FULL_LIVE_ACCEPTANCE=BLOCKED` сохраняется.

## Read-only defensive status — 2026-12-14

Команда `make defensive-status` создала
[`defensive-status.json`](../../release-artifacts/evidence/defensive-status.json).
Проверка не загружает и не присоединяет BPF и не запускает/останавливает
Suricata. XDP получил `BLOCKED` из-за отсутствия привилегий для полного
`bpftool feature probe`; `ens1_touched=false`. Ruleset `security/suricata/opla.rules`
имеет 6 правил, provenance SHA-256 сохранён в receipt; наличие локального
ruleset — PASS, offline `suricata -T` with temporary writable log directory and
explicit OPLA ruleset — PASS (`rc=0`). Без временного override штатный
непривилегированный запуск отклоняется из-за `/var/log/suricata` и отсутствия
ET rules file; системные права и конфигурация не изменялись.

Нулевые сетевые значения при отсутствии `ens3` не используются.

Авторизованная проверка dashboard/history завершена для existing-runtime:
Zabbix 7.0.19, host `shalashovzk`/`10673`, один dashboard из пяти страниц.
Для `http.up`, `http.status` и `http.latency` получены timestamps
`1797195966`, `1797195971`, `1797195976`.

## Автоматические уведомления Zabbix 7.0.19

`ZABBIX_ACTION_DELIVERY=PASS` для локального SMTP. Оператор выполнил
`make notifications-acceptance` на рабочей копии 2ab87e7 с изменениями.
Временный триггер 25170 вызвал Action 10. У обоих оповещений статус 1,
число повторов 0. Оба SMTP-сеанса завершились ACCEPTED и QUIT.

| Фаза | Event ID | Alert ID | Приём SMTP, Unix с | Байт |
|---|---:|---:|---:|---:|
| PROBLEM | 47 | 11 | 1797354746.29786 | 379 |
| RECOVERY | 48 | 12 | 1797354748.3057728 | 380 |

Между приёмами писем прошло 2,008 с. По часам событий интервал равен 3 с.
Метки событий позже меток приёма, поэтому сквозную задержку по ним вычислить
нельзя. Очистка прошла, проверенные постоянные media не изменились.
Внешняя отправка и полная полигонная приёмка остаются BLOCKED.

[Квитанция](../../release-artifacts/evidence/zabbix-action-67c6c468b249.json) · [SHA-256](../../release-artifacts/evidence/zabbix-action-67c6c468b249.json.sha256) · [CSV](../../release-artifacts/evidence/zabbix-action-67c6c468b249.csv)
