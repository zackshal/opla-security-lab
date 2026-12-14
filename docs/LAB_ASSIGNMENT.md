# Лабораторная работа OPLA Security Lab

## Титульные сведения

**Дисциплина:** «Обнаружение, предупреждение и ликвидация последствий компьютерных атак»  
**Тема:** применение eBPF/XDP для обнаружения и предотвращения сетевых атак  
**Автор:** Шалашов Захар Константинович  
**Стенд:** OPLA Security Lab, профиль `existing-runtime`  
**Дата актуализации:** 14.12.2026

Этот файл является навигационным и учебно-методическим входом в проект. Он
сводит подтверждённые инструкции, исходники, ФОС и ограничения, но не заменяет
фактические receipts и не повышает synthetic/offline результат до live PASS.

## 1. Аннотация

Работа исследует защиту Linux-сервиса на нескольких уровнях: ранний фильтр
TCP SYN в eBPF/XDP, обнаружение событий Suricata, ограничение HTTP в nginx и
контроль состояния через Zabbix. Стенд использует только открытое ПО и
изолированную учебную сеть. Результат должен включать команды, исходные
данные, версии, контрольные суммы и объяснение ограничений.

## 2. Теоретическая часть

Сетевая атака — воздействие, нарушающее конфиденциальность, целостность или
доступность ресурса. В этой работе рассматриваются SYN pressure, аномальная
частота HTTP-запросов и сигналы IDS. SYN-фильтр действует до обычной сетевой
обработки: он проверяет IPv4/TCP заголовки, ведёт ограниченное состояние по
источнику и возвращает `XDP_PASS` или `XDP_DROP`. Suricata обнаруживает
совпадение с правилом и пишет EVE JSON; alert IDS сам по себе не доказывает
блокировку. nginx ограничивает HTTP-уровень, а Zabbix хранит телеметрию,
состояния и события.

Защита проверяется тремя независимыми вопросами: обнаружено ли событие,
принято ли защитное решение и сохранилась ли доступность разрешённого сервиса.
Нулевой счётчик и отсутствие данных не равнозначны: `UNAVAILABLE` означает
невозможность измерения и не должен заменяться нулём.

Схемы взаимодействия:

![Топология стенда](figures/topology.svg)

![Путь пакета](figures/packet-path.svg)

Подробное объяснение архитектуры: [architecture.md](architecture.md),
[security-model.md](security-model.md), [methodology.md](methodology.md).

## 3. Состав и лицензии стенда

| Компонент | Роль | Открытый проект и лицензия | Точная версия запуска |
|---|---|---|---|
| Debian/Linux | гостевая ОС и базовые сервисы | Debian, GPL и иные лицензии пакетов | фиксируется evidence; runtime наблюдался на Debian 13 / kernel 6.12.90 |
| QEMU/KVM | виртуализация | QEMU, GPL-2.0; KVM, GPL-2.0 | зависит от хоста |
| clang/LLVM, libbpf, bpftool | сборка и проверка eBPF | Apache-2.0/NCSA и GPL-компоненты | фиксируется `bin/versions.sh` |
| Suricata | IDS и EVE JSON | GPL-2.0 | фиксируется в evidence |
| nginx | HTTP-сервис и rate limit | BSD-2-Clause | фиксируется в evidence |
| Zabbix/PostgreSQL | мониторинг и хранение | GPL-2.0 / PostgreSQL License | Zabbix 7.0.19 подтверждён для existing-runtime |
| Python/Bash/systemd/OpenSSH | автоматизация и управление | PSF-2.0, GPL-компоненты, MIT/ISC и иные лицензии | фиксируется в evidence |

Официальные ссылки, способы установки и системные требования собраны в
[software.md](software.md), [versions.md](versions.md) и
[sources.md](sources.md). Полная лицензия конкретного live-снимка требует
отдельного manifest; этот документ её не подменяет.

## 4. Подготовка и изоляция

1. Используйте Linux-хост с QEMU/KVM, Docker или Podman по принятому профилю,
   SSH и свободным местом согласно [test-host-spec.md](test-host-spec.md).
2. Клонируйте репозиторий и зафиксируйте branch, commit и dirty state:

   ```bash
   git clone <approved-repository-url> opla-security-lab
   cd opla-security-lab
   git status --short --branch
   ```

3. Прочитайте [local-system-install.md](local-system-install.md) и
   [deployment.md](deployment.md). Секреты вводятся интерактивно и не
   помещаются в Git, argv, receipts или архив.
4. Проверьте management/data-разделение. `ens1` запрещён для испытаний;
   эксплуатационные XDP/Suricata-проверки требуют отдельно согласованного
   data-интерфейса.

## 5. Развёртывание и порядок работы

Команды выполняются по порядку; ожидаемый результат указан справа.

| Шаг | Команда/путь | Ожидаемый результат |
|---:|---|---|
| 1 | `make test` | локальные regression tests без VM и трафика |
| 2 | `make acceptance PROFILE=component` | компонентные/offline проверки; XDP без attach |
| 3 | `make start` | управление уже выбранным runtime-профилем |
| 4 | `make status` | актуальное состояние VM и collector, не гостевые логи хоста |
| 5 | `make health` | bounded health-check; недоступные проверки явно отмечены |
| 6 | `make dashboard` | проверенный Zabbix URL через SSH tunnel; чужое приложение не принимается |
| 7 | `make monitoring-configure` | интерактивная конфигурация существующего host без `LAB_DIR` |
| 8 | `make zabbix-acceptance` | API, dashboard и последовательная history проверяются отдельно |
| 9 | `make defensive-status` | read-only XDP/Suricata receipt без изменения интерфейсов |
| 10 | `make evidence` и `make report` | новый каталог evidence, manifest, hashes и отчёт |
| 11 | `make thesis-export` | экспорт материалов в `release-artifacts/` |

Для полного описания команд используйте [user-guide/commands.md](user-guide/commands.md),
[operator-guide.md](operator-guide.md) и [DEMONSTRATION_RUNBOOK.md](DEMONSTRATION_RUNBOOK.md).

### Безопасные испытания

Используются сохранённые benign PCAP, synthetic Zabbix values и локальные
fixtures. Реальные атаки, внешний Gmail, `ens1`, изменение сетевой изоляции,
подключение XDP к чужому интерфейсу и изменение посторонних служб запрещены.
Suricata проверяется командой `suricata -T` с временным writable log-dir и
явным ruleset `security/suricata/opla.rules`.

## 6. Что включить в отчёт студента

1. Цель, схему стенда и границы изоляции.
2. Версии, лицензии, commit и контрольные суммы.
3. Команды подготовки и фактический вывод.
4. Таблицу XDP/Synthetic/Suricata/nginx/Zabbix результатов с типом доказательства.
5. Графики исходных измерений с единицами и временными метками.
6. Анализ расхождений: обнаружение, предотвращение, доступность и свежесть данных.
7. Ошибки, ограничения и процедуру восстановления.
8. Ссылки на конкретные файлы evidence; скриншот без времени и исходных данных
   недостаточен.

Шаблон: [report-template.md](report-template.md). Каталог доказательств:
[evidence/README.md](evidence/README.md).

## 7. Фонд оценочных средств

ФОС вынесен в отдельный документ, чтобы им можно было пользоваться независимо:
[fos.md](fos.md). В нём есть пять практических заданий разной сложности,
двенадцать вопросов самопроверки, пятнадцать тестовых вопросов, ключ и
базовая рубрика. Методика занятия: [teacher-guide.md](teacher-guide.md).

## 8. Фактический статус текущего комплекта

| Уровень | Статус | Комментарий |
|---|---|---|
| Offline | PASS | локальные контракты и regression tests |
| Component | PASS | 40 component tests и Suricata offline config test `rc=0` |
| Existing-runtime | PARTIAL/PASS по подтверждённым подпроверкам | Zabbix 7.0.19, host `shalashovzk`, dashboard 5 pages и три history samples подтверждены оператором |
| Zabbix event lifecycle | PASS | PROBLEM `34` → RECOVERY `35`, cleanup PASS; receipt и SHA указаны в [IMPLEMENTATION_AND_ACCEPTANCE.md](IMPLEMENTATION_AND_ACCEPTANCE.md) |
| Zabbix action delivery | NOT TESTED | два фактических SMTP receipts Zabbix action не представлены |
| External Gmail delivery | BLOCKED | внешний STARTTLS-маршрут заблокирован |
| Full live acceptance | BLOCKED | отсутствуют обязательные многомашинные и action-delivery evidence |

Необходимые ограничения и фактические результаты не скрываются зелёными
значениями dashboard. Канонический статус: [IMPLEMENTATION_AND_ACCEPTANCE.md](IMPLEMENTATION_AND_ACCEPTANCE.md).

## 9. Приложения и воспроизводимость

- XDP: [xdp/](../xdp/) и [user-guide/xdp.md](user-guide/xdp.md).
- Suricata: [security/suricata/](../security/suricata/).
- Monitoring/dashboard: [monitoring/](../monitoring/) и
  [zabbix-guide.md](zabbix-guide.md).
- Receiver/image manifest: [deploy/notifications/](../deploy/notifications/).
- Runtime evidence: [release-artifacts/evidence/](../release-artifacts/evidence/).
- Предложение отдельного data-интерфейса:
  [thesis/isolated-test-interface.md](thesis/isolated-test-interface.md).

Чистая установка всей многомашинной схемы и полный live acceptance в текущем
цикле не подтверждены. Для защиты следует показывать фактический уровень
доказательства каждого опыта и не выдавать synthetic receipt за эксплуатационный.

## 10. Протокол воспроизведения на чистой системе

Этот протокол предназначен для отдельного повторного прогона на выделенном
учебном хосте. Он не выполняется автоматически из public clone и не даёт
разрешения менять сеть или подключать `ens1`.

| Фаза | Действия | Обязательное доказательство |
|---|---|---|
| 0. Приёмка хоста | Проверить Debian, архитектуру, свободное место, QEMU/KVM, SSH и согласованный изолированный bridge | host manifest с timestamp и SHA-256 |
| 1. Исходники | Клонировать нужный commit, проверить `git status`, `SHA256SUMS` и происхождение образов | commit, dirty state и manifest |
| 2. Зависимости | Установить только перечисленные в [software.md](software.md) пакеты из согласованного зеркала | версии пакетов и exit codes |
| 3. Offline gate | Выполнить `make check`, `make acceptance PROFILE=component` и `python3 tools/check-documentation.py` | полные логи, число тестов и hashes |
| 4. Стенд | Создать только три роли стенда через штатный CLI и проверить management/data-разделение | registry receipt, topology и host keys |
| 5. Сервисы | Проверить nginx, Suricata, collector и Zabbix по runbook; не считать HTTP 200 достаточным для identity | service receipts и timestamps |
| 6. Защита | Сначала собрать read-only XDP/Suricata evidence, затем — только при отдельном разрешении — выполнить fixture-тест на data-интерфейсе | program/ruleset identity, counters, EVE и cleanup |
| 7. Эксперимент | Провести benign fixture или согласованный synthetic сценарий с client continuity | before/after, client samples и incident receipt |
| 8. Сборка результата | Выполнить `make evidence`, `make report`, `make thesis-export`; проверить архив и контрольные суммы | manifest, отчёт, CSV/JSON/PNG/SVG и SHA-256 |

Прогон считается воспроизводимым только если каждая обязательная фаза имеет
доказательство, cleanup завершён, а отсутствующие данные помечены
`UNAVAILABLE`, `NOT TESTED` или `BLOCKED`. Ошибка identity, потеря client
continuity, неизвестное владение ресурсом или неполный manifest останавливают
приёмку. Для текущей редакции фазы 0–3 подтверждены offline-контрактами, а
единый чистый live-прогон фаз 4–8 остаётся `NOT TESTED`.

