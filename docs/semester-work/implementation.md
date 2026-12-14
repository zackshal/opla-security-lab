# Программная реализация

## XDP/eBPF

Основной исходник находится в `xdp/xdp_ddos_protect.c`. Карта состояния имеет
фиксированный размер, eviction bounded, а конкурентный доступ к slot защищён
lock. BTF сохраняется в ELF-объекте. После исправления verifier-контракт был
подтверждён оператором `XDP_VERIFIER_LOAD=PASS` и cleanup PASS; attach к `ens1`
не выполнялся.

## Suricata и nginx

Ruleset `security/suricata/opla.rules` содержит шесть правил с уникальными SID.
Offline `suricata -T` с временным writable log-dir и явным ruleset завершён с
`rc=0`. nginx получает отдельный identity marker, а проверка HTTP сверяет
владельца listener и содержимое ответа, поэтому посторонняя Apache-страница не
выдаётся за OPLA.

## Telemetry и Zabbix

`monitoring/local-bridge.py` и host-side `monitoring/bridge.py` имеют разные
deployment contexts. Collector валидирует схему, не использует отсутствующий
`ens3` как нулевой источник и помечает сетевые метрики `UNAVAILABLE`. Existing
runtime подтверждён для Zabbix 7.0.19, host `shalashovzk`/`10673`, dashboard из
пяти страниц и трёх последовательных samples `http.up`, `http.status`,
`http.latency` с интервалом 5 секунд.

## Управление и evidence

Makefile разделяет offline, component, existing-runtime и full-live profiles.
Evidence run создаёт уникальный каталог, manifest и SHA-256; secrets excluded.
Notifications harness использует bridge protocol без обязательного
`zabbix_sender`, уникальные временные API-объекты и cleanup по ID.

## Жизненный цикл XDP

Операторский путь разделяет build, load, collect и unload. Перед изменением
проверяются source/object fingerprints, режим карты политики, идентичность
интерфейса и отсутствие чужой attachment. Receipt связывает программу с map
IDs и pin paths. `make defensive-status` является read-only командой и не
пытается загрузить BPF; это позволяет честно запускать gate без capabilities.

## Обработка пакета

Функция `xdp_ddos_protect` начинает с Ethernet bounds check, учитывает VLAN,
проверяет IPv4 version/IHL и только затем TCP header bounds. SYN классифицируется
как новый, если установлен SYN и не установлен ACK. Established traffic не
должен расходовать тот же счётчик. При истечении окна состояние начинается
заново; при заполнении bounded map фиксируется специальная ветвь. Политика
сканирования имеет режимы `off`, `observe` и `block`, а trusted sources не
отменяют базовые проверки безопасности памяти.

## Suricata и telemetry

Ruleset проверяется через временный writable log-dir, чтобы validation не
зависела от системных прав. В evidence зафиксировано шесть правил и
`suricata -T` с `rc=0`; это подтверждает конфигурацию, но не live detection.
Collector валидирует типы и timestamp, а производные скорости строит только
между двумя снимками с реальным интервалом. Одно оконное SYN-значение нельзя
выдавать за bytes-per-second.

## Zabbix action delivery: граница исправления

Harness создаёт временные item, trigger, media type, user и action с уникальным
`run_id`, затем отправляет PROBLEM и RECOVERY через существующий bridge.
Синтетический lifecycle в текущем receipt прошёл: events 38 и 39 получены,
оба bridge ACK приняты. Однако receiver receipt для двух Zabbix action-сообщений
не получен из-за timeout, а cleanup этого конкретного запуска завершился
`BLOCKED:RuntimeError`; hash постоянных media восстановлен. Поэтому
`action_delivery=BLOCKED`. Нужен операторский запуск с
доступным Zabbix server container, проверенной image identity и двумя
фактическими сообщениями в receiver; документация не повышает этот статус.

