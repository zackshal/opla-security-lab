# OPLA live acceptance report

## Итог текущего цикла разработки

- `OFFLINE_ACCEPTANCE=PASS` — локальные acceptance-контракты и регрессионные
  проверки завершены.
- `COMPONENT_FUNCTIONAL_ACCEPTANCE=PASS` — в пределах фактически выполненных
  проверок XDP verifier/fixture, Suricata safe fixture и nginx loopback.
- `FULL_LIVE_ACCEPTANCE=BLOCKED` — полная многомашинная полигонная приёмка
  выделена как отдельный незавершённый эксплуатационный этап.

## Current verdict

**BLOCKED — functional live acceptance remains incomplete.** Operator evidence
was ingested and checksum-verified, but `LIVE_SCOPE.json` remains
unchanged with `approved: false`, `host: null`, empty resources and operations,
empty limits, and no rollback declaration. This report records the missing
authorization and the exact evidence needed; it does not grant permission.

## Required permissions from the operator

Approve one explicitly named owner host and one isolated OPLA resource set.
Authorize read-only host/libvirt/image/network/service/evidence inspection;
authorize only the named runtime's non-destructive start/readiness checks;
authorize safe local fixtures for IDS/correlation; authorize report/export and
hash collection; and separately authorize backup verification/restore to a
disposable approved destination. Specify stop, timeout, rollback and evidence
retention rules. Confirm that no attack traffic, exploit, external target,
protected VM, host network change, BPF outside the reviewed component, or secret
export is allowed.

Операторский host-side acceptance для service-process runtime завершён:
основной lifecycle и moved-adapter regression прошли, service runtime — 28/28.
Это `OPERATOR VERIFIED` evidence и не меняет вердикт репозитория: `LIVE
ACCEPTANCE` остаётся `BLOCKED`, пока `LIVE_SCOPE.json` не авторизован и не
собран полный runtime evidence bundle.

## Missing mandatory live evidence

The supplied bundle provides LIVE OBSERVED host/guest inventory and repository
provenance. Subsequent operator receipts now provide XDP verifier load/cleanup,
Suricata config and safe-fixture processing, nginx loopback HTTP health, and
synthetic correlation/incident registration. Retained-live-log correlation,
dashboard/history and the complete `ci/live/verify-evidence.py` bundle remain
LIVE NOT TESTED/BLOCKED.

The operator additionally reports a PostgreSQL logical backup PASS:
`pg_dump -Fc db_customers`, `pg_restore --list` and `SHA256SUMS` 2/2 PASS for
the 32 KiB backup directory. Host transfer via verified SSH/SCP is PASS; host
backup integrity is 2/2 PASS, libvirt domain/network and storage metadata are
PASS, and libvirt metadata integrity is 3/3 PASS. Actual restore remains NOT
TESTED and FULL_VM_BACKUP remains NOT VERIFIED.

## Ingested evidence

Source label: `operator-supplied/live-evidence/20261213T134136Z` (the original
bundle remains in the operator's local evidence store).
`sha256sum -c SHA256SUMS`: **16/16 PASS**. Host timestamp is
`2026-12-13T13:41:43Z`; guest snapshot is `13:41:59Z`. Repository revision is
`e3a6bee360963de0a568eedd0b7271a1582dd7e3`, with a dirty working tree.

Observed: `opla-runtime` running under KVM, `virbr78`/`192.168.78.1/24`, guest
`shalashovzk`, Debian 13.5, `ens1`/`192.168.78.10/24`, SSH and Apache2 active,
PostgreSQL 17 on TCP/5432. nginx, Suricata, Zabbix, Docker, clang and bpftool
were absent/not found. The repository schema is
`ci/live/manifest-schema.json`; the integrated
[`live-observed-manifest-20261213.json`](evidence/live-observed-manifest-20261213.json)
is intentionally `overall_status: BLOCKED`.

## Offline result

Structural check: PASS, declaration correctly reported BLOCKED. Operator offline
gate: PASS, 1068 tests and 0 skips; service runtime 28/28. These results and
the observed inventory do not prove functional defensive acceptance and cannot
be promoted to FULL LIVE PASS. Backup & Restore acceptance is separately PASS
on the final operator evidence bundle.

## Cold backup receipt — 2026-12-13

Отдельный operator receipt подтверждает `FULL_DISK_BACKUP=PASS`,
`BACKUP_IMAGE_INTEGRITY=PASS`, `BACKUP_CONTENT_EQUIVALENCE=PASS` и
`RESTORE_READONLY_INSPECTION=PASS`; cold-backup checksums: 11/11 PASS.
`POST_RESTART_HEALTH=PASS` по receipt `post-restart-recheck.txt`,
`RESTORE_BOOT=NOT TESTED`,
`DATABASE_RESTORE=NOT TESTED`. QCOW2, raw XML и database dump в репозиторий не
включались. См. [`cold-backup-receipt-20261213.json`](evidence/cold-backup-receipt-20261213.json).
Первоначальный SSH failure из cold-backup evidence сохранён как исторический
результат; повторная проверка с strict host-key verification завершилась PASS.

Независимое восстановление: `RESTORE_BOOT=PASS`, network isolation PASS,
`DATABASE_RESTORE=PASS`, row-count comparison PASS, HTTP recovery PASS
(loopback, 200, 10703 bytes), cluster stop и graceful shutdown PASS. Final
evidence SHA-256: 4/4; console logs: 2/2. Ранее зафиксированные ошибки
сохранены исторически; networking.service FAILED, поскольку ens1 намеренно
отсутствует в isolated guest. Полное сравнение строк и ACL/owners не
проверялись.

## Defensive runtime receipts — operator supplied

После доставки проверенных пакетов оператор подтвердил Docker `26.1.5` и
Compose `2.26.1-4`; локальный Compose stack поднят без изменения Apache2,
PostgreSQL main или SSH. Контейнеры db/server/web имеют соответственно
`healthy/running/healthy`, bindings — только `127.0.0.1:10051` и
`127.0.0.1:8080`. HTTP получил 200, API сообщил Zabbix `7.0.19`.
Provisioning зарегистрировал host `shalashovzk` и 49 items.

`monitoring/local-bridge.py --once` после provisioning завершился с exit 0 и
добавил snapshot в `/var/log/opla/events.jsonl`; snapshot содержит
`http_up=1`, `http_status=200`, `loaded=0`, `mode=off`, `ids_enabled=0` и
`scan_enabled=0`. Это LIVE VERIFIED для telemetry delivery и HTTP/Zabbix path,
но не является доказательством XDP или Suricata acceptance.

Оставшиеся статусы: `XDP_LIVE_ACCEPTANCE=PASS` (verifier load/cleanup; без
ens1 attach), `SURICATA_LIVE_ACCEPTANCE=PASS` (config и безопасный fixture),
`NGINX_LIVE_ACCEPTANCE=PASS` (127.0.0.1:8081; Apache2 TCP/80 сохранён),
`FULL_LIVE_ACCEPTANCE=BLOCKED`.

## FINAL_LIVE_ACCEPTANCE update — 2026-12-13

Synthetic correlation/incident acceptance завершена: 29 тестов корреляторов и
28 service-process acceptance тестов прошли; failures/errors/skips — 0.
SHA-256 service receipt:
`dbdce3454777045b551b78f2de188694da0ff4e354c8bdfe01c615a84b9ab01b`.
Live retained-log correlation остаётся NOT TESTED.

`python3 ci/live/verify-evidence.py --check live-acceptance-output` вернул
`BLOCKED`: отсутствуют обязательные preflight, lifecycle, before/after и
client-continuity artifacts. Поэтому `FULL_LIVE_ACCEPTANCE=PASS` не
устанавливается.

## Existing-runtime authenticated dashboard/history receipt — 2026-12-14

Оператор подтвердил `make zabbix-acceptance`: Zabbix `7.0.19`, host
`shalashovzk`, hostid `10673`, один существующий dashboard из пяти страниц.
Для `http.up`, `http.status` и `http.latency` получено по три последовательных
значения с timestamps `1797195966`, `1797195971`, `1797195976` (интервал 5
секунд). Dashboard не пересоздавался и не изменялся.

На момент предыдущей записи автоматический Zabbix PROBLEM/RECOVERY receipt ещё
не был сформирован; этот исторический статус заменён подтверждённым receipt
ниже. Gmail остаётся внешним заблокированным критерием.

## Zabbix event lifecycle receipt — 2026-12-14

Операторский запуск `make notifications-acceptance` подтверждён как
`ZABBIX_EVENT_LIFECYCLE_ACCEPTANCE=PASS`. Zabbix API `7.0.19`, host
`shalashovzk`/`10673`, временные item/trigger `50300`/`25159`. PROBLEM event
`34` (`clock=1797197421`) принят с третьей попытки; RECOVERY event `35`
(`clock=1797197423`) — с первой. Интервал — 2 секунды, продолжительность —
11 секунд. Bridge protocol и cleanup — PASS.

Исходная квитанция событий 34/35 была заменена в
[`zabbix-notifications-acceptance.json`](../release-artifacts/evidence/zabbix-notifications-acceptance.json),
поздней записью 38/39. Исторический SHA-256 исходника
`4d13cd4d4b0a272e575e787549e490e9cea308cbb311b7b3653f23028571eaf3`
не совпадает с текущим файлом. CSV/JSON/SVG/PNG в `release-artifacts/evidence/`
прошли проверку по историческому списку.

В запуске 34/35 действовал статус `ZABBIX_ACTION_DELIVERY=NOT_TESTED`,
`EXTERNAL_SMTP_DELIVERY=BLOCKED`, `FULL_LIVE_ACCEPTANCE=BLOCKED`.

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

[Квитанция](../release-artifacts/evidence/zabbix-action-67c6c468b249.json) · [SHA-256](../release-artifacts/evidence/zabbix-action-67c6c468b249.json.sha256) · [CSV](../release-artifacts/evidence/zabbix-action-67c6c468b249.csv)
