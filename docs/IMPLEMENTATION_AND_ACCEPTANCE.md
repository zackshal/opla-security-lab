# OPLA Security Lab — реализация и фактическая приёмка

Дата актуализации: 2026-12-14  
Профиль: `existing-runtime`  
Ветка: `development/autonomous-offline`  
Базовый commit: `e91fe08b46b4721396d262207fbe4d1016e9cb81`

Документ объединяет фактически реализованные изменения, команды управления,
доказательства и объективные ограничения текущего цикла. Статусы `PASS` ниже
относятся только к указанному виду проверки; synthetic/offline результат не
повышается до полного live acceptance.

## Итоговые статусы

| Критерий | Статус | Основание |
|---|---|---|
| `OFFLINE_ACCEPTANCE` | `PASS` | локальные контракты и regression tests |
| `COMPONENT_FUNCTIONAL_ACCEPTANCE` | `PASS` | component profile: 40 tests; Suricata offline `-T` с OPLA ruleset `rc=0` |
| `ZABBIX_EVENT_LIFECYCLE_ACCEPTANCE` | `PASS` | PROBLEM event `34` → RECOVERY event `35`, receipt сохранён |
| `ZABBIX_ACTION_DELIVERY` | `NOT_TESTED` | action payload реализован, SMTP receipts в live run ещё не получены |
| `EXTERNAL_SMTP_DELIVERY` | `BLOCKED` | Gmail STARTTLS route заблокирован внешними условиями |
| `FULL_LIVE_ACCEPTANCE` | `BLOCKED` | отсутствуют обязательные полигонные live artifacts и action delivery receipt |

## Что реализовано

### Zabbix event/action harness

[`bin/opla-zabbix-notifications-acceptance.py`](../bin/opla-zabbix-notifications-acceptance.py)
реализует bounded synthetic испытание для существующего host `shalashovzk`
(`hostid=10673`):

- проверяет bridge protocol через SSH без `zabbix_sender`;
- создаёт уникальные Item и Trigger с `run_id`;
- ожидает готовность trapper item через `item.get`;
- отправляет PROBLEM и RECOVERY только через существующий bridge;
- принимает ACK только при `response=success`, `processed=1`, `failed=0`;
- создаёт временные Media type, User и Action с уникальными именами;
- Action ограничен текущим trigger (`conditiontype=2`, `operator=0`, точный `triggerid`);
- использует только временного получателя;
- сохраняет baseline постоянных media без паролей и проверяет его после теста;
- выполняет cleanup только по ID объектов текущего запуска;
- сохраняет отдельные `event_lifecycle` и `action_delivery` статусы;
- ограничивает ожидание receiver receipt и завершает запуск при timeout.

API methods, используемые harness: `apiinfo.version`, `user.login`, `user.get`,
`item.create`, `item.get`, `trigger.create`, `mediatype.create`, `user.create`,
`action.get`, `action.create`, `alert.get`, `event.get`, `role.get`, `host.get`,
`hostgroup.get`, `usergroup.create`, `usergroup.delete`, `usergroup.get`,
`mediatype.get`, `trigger.get`, `user.delete`, `action.delete`,
`mediatype.delete`, `trigger.delete`, `item.delete`, `user.logout`.

Ошибки JSON-RPC сохраняют code/message и безопасный detail; credential-поля
редактируются.

### Локальный SMTP receiver

Образ описан в [`deploy/notifications/`](../deploy/notifications/):

- Python `3.13.1-alpine3.20`;
- base digest: `sha256:7788ec80bdacc4736a50adce4c3711581e83650a8895c6dbf202caf4af7a3270`;
- image ID: `sha256:380b709298526737283d2d4072afcea8c75f77fcc4e19d0a13039d34e9765c56`;
- tar SHA-256: `e72c3f999da38c84b41ff107d13029d57f358c55ae77a850e4cd24a083b687cd`;
- внешний SMTP путь отсутствует;
- контейнер запускается временно в network namespace Zabbix Server;
- receiver принимает ровно два сообщения и завершает работу.

Сквозная доставка Zabbix Action на локальный receiver в текущем receipt не
подтверждена: `ZABBIX_ACTION_DELIVERY=NOT_TESTED`. Наличие образа и отдельного
event lifecycle не является доказательством выполнения Media type/Action.

Исходник receiver: [`tools/synthetic-smtp-receiver.py`](../tools/synthetic-smtp-receiver.py). По умолчанию bind — loopback; контейнерный запуск использует bind только внутри namespace Zabbix.

### XDP/eBPF и Suricata

- XDP implementation совместима с verifier после переработки состояния:
  bounded slot storage, spin-lock без helper calls в critical section, BTF;
  ранее подтверждено `XDP_VERIFIER_LOAD=PASS` и cleanup.
- `make defensive-status` — read-only receipt; attach/load не выполняется.
- XDP live probe остаётся `BLOCKED` при отсутствии требуемых capabilities.
- OPLA Suricata ruleset содержит 6 правил с уникальными SID.
- `suricata -T` с временным writable log-dir и явным OPLA ruleset завершён `rc=0`.
- `ens1` не используется как data interface; `ens3` без подмены метрик отображается как unavailable.

### Dashboard

[`monitoring/dashboard-opla-security-lab.json`](../monitoring/dashboard-opla-security-lab.json)
содержит 5 страниц:

1. состояние комплекса;
2. XDP/eBPF;
3. Suricata IDS/IPS;
4. nginx и telemetry;
5. инциденты, корреляция и ресурсы.

Существующий authenticated Zabbix dashboard подтверждён оператором:
Zabbix `7.0.19`, host `shalashovzk`, 1 dashboard, 5 pages. Для `http.up`,
`http.status`, `http.latency` получено по 3 последовательных значения с
интервалом 5 секунд.

## Подтверждённое event lifecycle испытание

Сводка испытания доступна в JSON ниже. Исходная квитанция событий 34/35
не сохранилась по прежнему пути. Сейчас файл
[`zabbix-notifications-acceptance.json`](../release-artifacts/evidence/zabbix-notifications-acceptance.json)  
содержит события 38/39 с ошибкой очистки. Исходный SHA-256 событий 34/35
сохранён в историческом списке сумм. Четыре производных файла совпали с ним.

- Zabbix API: `7.0.19`;
- Item: `50300`;
- Trigger: `25159`;
- PROBLEM event: `34`, clock `1797197421`;
- RECOVERY event: `35`, clock `1797197423`;
- интервал: 2 секунды;
- duration: 11 секунд;
- PROBLEM принят с третьей попытки;
- RECOVERY принят с первой попытки;
- bridge protocol и cleanup: PASS.

Производные материалы:

- [JSON](../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.json);
- [CSV](../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.csv);
- [PNG](../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.png);
- [SVG](../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.svg);
- [SHA256 manifest](../release-artifacts/evidence/zabbix-event-lifecycle-acceptance-20261214.SHA256SUMS).

## Команды

```bash
# component/offline acceptance
make acceptance PROFILE=component

# существующий runtime
make start
make status
make health
make dashboard

# Zabbix configuration/history (interactive authorization where required)
make monitoring-configure
make zabbix-acceptance

# synthetic event/action acceptance
make notifications-acceptance

# read-only XDP/Suricata receipt
make defensive-status

# evidence/report/export
make evidence
make report
make thesis-export
```

`make notifications-acceptance` запрашивает Zabbix password и VM sudo password
только интерактивно. Пароли не записываются в receipt, argv или репозиторий.
Используйте учётную запись с полным обзором правил оповещения. Перед отправкой
программа проверяет существующие активные действия. Если нельзя исключить
пересечение с проверяемым событием, запуск завершается без отправки.
Постоянные правила не отключаются.

Из установленного образа по ID запускается Python с текущей версией
обработчика из репозитория. Хеш исходника записывается в результат.
Для каждой фазы сопоставляются статус отправки из alert.get, получатель,
тип оповещения, ID действия, тема письма и фактическая запись SMTP.
Журнал временного контейнера доступен и после выхода процесса.
Файл `release-artifacts/evidence/zabbix-action-<run_id>.json` сохраняется
до удаления объектов и дополняется результатом очистки. Рядом записывается
контрольная сумма SHA-256. При ошибке очистки общий результат остаётся BLOCKED.

## Ограничения

- `ZABBIX_ACTION_DELIVERY` не переводится в PASS без двух фактических SMTP
  receipts от Zabbix actions.
- Gmail не проверяется повторно до изменения внешнего маршрута.
- XDP attach и Suricata эксплуатационный traffic test требуют отдельного
  согласованного data interface; `ens1` запрещён.
- Полная многомашинная приёмка остаётся `FULL_LIVE_ACCEPTANCE=BLOCKED`.
- Docker image installation changes only the local image store; no group
  membership, sudoers, docker.sock permissions or network configuration changes.

## Репозиторий и публикация

Канонический remote текущей ветки — GitHub:
`https://github.com/zackshal/opla-security-lab`, ветка
`development/autonomous-offline`, commit `a938f122acf3705e7b6bbc0eb9d0d62bc85ac931`.
GitLab `https://gitlab.com/k3rnel_co0n/opla-security-lab` рассматривается как
внешний mirror и не используется как источник статуса текущего checkout.

Публикация не считается доказательством live-приёмки: проверяйте commit, dirty
state, секреты и состав generated artifacts перед каждым push.
