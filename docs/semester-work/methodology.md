# Методика экспериментального исследования

## Дизайн

Исследование выполняется в четыре уровня: `offline`, `component`,
`existing-runtime`, `full-live`. Уровень выбирается явно; более низкий уровень
не повышает статус более высокого. Перед каждым опытом фиксируются branch,
commit, версии, topology, source hashes и отсутствие `ens1` в data-сценарии.

## Последовательность

1. Выполнить `make check` и `make acceptance PROFILE=component`.
2. Проверить identity образов, ruleset и объект XDP без загрузки в чужой интерфейс.
3. Проверить владельцев локальных портов и expected HTTP marker.
4. Для Zabbix сверить API version, technical host, key, item history и timestamps.
5. Провести synthetic event lifecycle PROBLEM → RECOVERY с cleanup.
6. При наличии отдельного разрешённого data-interface записать before/after,
   client continuity, XDP counters, Suricata EVE и HTTP series.
7. Собрать evidence, CSV/JSON и графики; вычислить SHA-256.

## Метрики и критерии

Фиксируются timestamp, значение, единица измерения, источник и статус. Для
HTTP: status, availability и latency; для XDP: loaded/attached/mode и counters;
для Suricata: service/config/EVE; для Zabbix: API, history и events. `PASS`
допускается только при принятом ACK/receipt и корректном cleanup. Неполный
канал, stale data или отсутствие разрешённого интерфейса дают `NOT TESTED` или
`BLOCKED`.

## Воспроизводимость

Чистый прогон начинается с protocol в [LAB_ASSIGNMENT.md](../LAB_ASSIGNMENT.md#10-протокол-воспроизведения-на-чистой-системе).
Атакующий трафик не генерируется; используются benign PCAP, synthetic values и
штатные запросы.

## Матрица измерений

| Уровень | Что запускается | Доказательство | Чего нельзя заключать |
|---|---|---|---|
| offline | unit/regression/documentation checks | stdout, exit code, source diff | работу ядра и сети |
| component | XDP policy fixtures, Suricata config, schema contracts | test receipt и hash | live attach и внешний поток |
| existing-runtime | API/history/dashboard probes | host identity и timestamps | clean deployment |
| synthetic | bounded PROBLEM/RECOVERY и receiver | event IDs, cleanup, receipt | реальную атаку |
| full-live | согласованный изолированный стенд | preflight, before/after, continuity, rollback | ничего сверх scope |

Для каждого опыта сохраняются branch, commit, UTC time, команда, return code,
версии, input hashes, output path и статус `PASS`, `FAIL`, `PARTIAL`,
`NOT TESTED` или `BLOCKED`. Новый запуск получает отдельный каталог: старый
receipt не перезаписывается.

## Сценарий event lifecycle

Сначала проверяются bridge и точный host, затем создаются временные item и
trigger. Harness ждёт item cache, отправляет PROBLEM, проверяет event API,
отправляет RECOVERY и только после этого проверяет action и receiver receipt.
ACK с `failed != 0` не считается принятым. После опыта сравнивается hash
постоянных media и удаляются только объекты текущего run.

## Обработка ограничений

Отсутствие capabilities, интерфейса или container runtime фиксируется как
ограничение среды. Оно не превращается в «нулевой трафик» и не устраняется
изменением сетевой изоляции. Для продолжения требуются отдельная авторизация,
checkpoint, точный интерфейс и критерий rollback.

