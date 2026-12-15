# Фактические результаты

## Автоматизированные проверки

15.12.2026 команда `make ci-offline` завершилась с кодом 0. Основной набор
включал 1091 тест. Проверки платформы (31) и жизненного цикла (118)
выполнялись также отдельно и не суммируются с основным набором.
В предыдущей редакции было 1093 теста. Состав изменился при переходе
от проверки текста программы к моделированию взаимодействия с Zabbix.

## Подтверждённые результаты

| Объект | Результат | Evidence |
|---|---|---|
| XDP verifier | PASS: load и cleanup; без attach к `ens1` | `docs/evidence/live-observed-manifest-20261213.json`, defensive receipt |
| Suricata ruleset | PASS: 6 правил; `suricata -T rc=0` в offline override | `release-artifacts/evidence/defensive-status.json` |
| Zabbix | PASS: 7.0.19, hostid 10673, dashboard 5 pages | `zabbix-dashboard-history-20261214.json` |
| Telemetry history | PASS: 3 значения `http.up`, `http.status`, `http.latency`; 5 секунд | тот же receipt |
| Event lifecycle | PASS: PROBLEM 34 → RECOVERY 35; 2 секунды; cleanup PASS | `zabbix-event-lifecycle-acceptance-20261214.json` |
| nginx identity | PASS в existing-runtime | runtime evidence |
| absent `ens3` | `UNAVAILABLE`, без нулевой подмены | runtime receipt |

## Не подтверждено

`ZABBIX_ACTION_DELIVERY=NOT_TESTED`, `EXTERNAL_SMTP_DELIVERY=BLOCKED`,
`FULL_LIVE_ACCEPTANCE=BLOCKED`. Эти статусы не изменяются документацией.

График lifecycle: [zabbix-event-lifecycle-acceptance-20261214.svg](../../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.svg).
Экспорт измерений: [reports/runtime-measurements](../../reports/runtime-measurements/).

## Разбор receipts

`defensive-status.json` показывает PASS для проверки Suricata и шесть правил,
но XDP feature probe остановлен до attach из-за отсутствующих capabilities.
`zabbix-dashboard-history-20261214.json` подтверждает Zabbix 7.0.19, host
`shalashovzk`, hostid `10673`, пять страниц dashboard и три последовательных
sample для `http.up`, `http.status` и `http.latency` с интервалом пять секунд.

Сохранённая сводка испытания описывает PROBLEM event 34 и RECOVERY event
35, разделённые двумя секундами, cleanup прошёл. Более поздний запуск
notifications harness отдельно получил events 38 и 39; он также завершил
lifecycle, но не получил action receipt и зафиксировал `cleanup=BLOCKED:RuntimeError`;
при этом persistent media были восстановлены. В
`zabbix-notifications-acceptance.json` lifecycle также PASS, но
`action_delivery=BLOCKED`: наличие событий не доказывает доставку сообщений.
Это отрицательный результат исследования, который должен быть сохранён в
семестровой работе. Из пяти записей исторического списка SHA-256 совпали
четыре производных файла. Первичная квитанция 34/35 по прежнему пути
заменена квитанцией 38/39. Воспроизвести хеш первичной записи по сводке нельзя.

Локальные тесты подтверждают контракты кода и отрицательные ветви: неверные
границы пакета, чужая attachment, неполный manifest, ownership conflict и
ошибки ACK не должны превращаться в PASS. Они не измеряют throughput и не
заменяют kernel verifier.

Сводная диаграмма статусов: [acceptance-results.svg](figures/acceptance-results.svg)
и экспорт PNG [acceptance-results.png](figures/acceptance-results.png).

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

