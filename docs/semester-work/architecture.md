# Архитектура OPLA Security Lab

## Логические роли

```text
management/SSH ──> runtime guest ──> Zabbix API/history
                       │
                       ├── XDP/eBPF: раннее решение PASS/DROP
                       ├── Suricata: EVE JSON / IDS alert
                       ├── nginx: HTTP status/latency/429
                       └── collector: schema validation, snapshot, retry
```

В штатном полном стенде роли attacker, victim и client находятся в отдельной
учебной data-сети, а управление выполняется через management network. Existing
runtime использует подтверждённый SSH к `opla-runtime`; `ens1` не является
испытательным data-интерфейсом. Конкретный отдельный интерфейс должен быть
согласован оператором до traffic-test.

## Поток события

1. Пакет проходит безопасные проверки заголовков XDP.
2. Счётчик и bounded state обновляются при разрешённом ABI.
3. Suricata получает свой поток и формирует EVE-событие.
4. nginx обслуживает HTTP и выдаёт прикладной результат.
5. collector публикует только валидированные метрики.
6. Zabbix хранит history, вычисляет trigger и отображает dashboard.

Взаимодействие с уведомлениями ограничено synthetic lifecycle; автоматическая
Zabbix action delivery в текущем комплекте не подтверждена двумя receipts.

Дополнительные схемы: [компоненты](figures/components.svg),
[испытательный стенд](figures/test-stand.svg),
[обработка пакета](figures/packet-processing.svg),
[телеметрия](figures/telemetry.svg) и
[структура Zabbix](figures/zabbix-monitoring.svg).

## Разделение плоскостей

Management-plane используется для SSH и управляющих API. Data-plane предназначен
для контролируемого учебного потока между ролями attacker, victim и client.
`ens1` в текущем доказательном цикле не используется как data-интерфейс и не
должен включаться только ради получения удобного receipt. Восстановление
стенда начинается с проверки ownership интерфейсов, bridge и адресного плана,
а не с загрузки XDP.

## Контракты компонентов

XDP-контракт включает режим политики, trusted sources, threshold, окно и
идентичность pinned map/program. Collector требует валидную схему и timestamp;
при недоступном интерфейсе значение получает `UNAVAILABLE`, а не `0`. Suricata
требует заданный ruleset, уникальные SID и успешный `suricata -T`. nginx
проверяется по identity listener и marker response. Zabbix проверяется по
точному host, item key, timestamps и отдельному event lifecycle. Notification
контракт дополнительно требует фактический SMTP receipt; создание action через
API для этого недостаточно.

## Отказоустойчивость и cleanup

Каждый временный item, trigger, media type, user и container связывается с
уникальным `run_id`. Если receipt не создан, загрузчик XDP пытается удалить
только свою attachment и известные pins, а harness удаляет только собственные
API-объекты. Неподтверждённый cleanup оставляет статус `BLOCKED` или `PARTIAL`.

## Поток доказательства

Событие проходит цепочку «пакет → XDP decision → IDS/HTTP observation →
collector sample → Zabbix history → event/action». Ни один следующий слой не
подменяет предыдущий. В комплекте сохраняются исходные JSON receipts,
производные CSV/PNG/SVG и SHA-256 manifests, поэтому отчёт можно проверять
без графического интерфейса.

