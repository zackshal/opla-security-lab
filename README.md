![OPLA - лаборатория безопасности Linux](assets/demo/banner.svg)

# OPLA - лаборатория безопасности Linux

### От сетевой нагрузки - к обнаружению, защите и проверяемому результату

Учебная лаборатория по дисциплине **«Обнаружение, предупреждение и ликвидация
последствий компьютерных атак»**. OPLA объединяет offline-реализацию стенда,
component fixtures и отдельный профиль `existing-runtime` для уже существующей
VM `opla-runtime`. В состав входят eBPF/XDP, Suricata, nginx, телеметрия и Zabbix.

Оператор создаёт ограниченную нагрузку, наблюдает работу защиты, проверяет
доступность HTTP с независимого клиента и составляет отчёт на основе
счётчиков, событий и измерений. Исходники, конфигурации и методические
материалы находятся в одном репозитории.

[Начать работу](#быстрый-старт) · [Методичка](docs/methodology.md) ·
[Документация](docs/README.md) · [Статус проверки](#проверки-и-статус) ·
[Единая лабораторная работа](docs/LAB_ASSIGNMENT.md) ·
[Семестровая работа](docs/semester-work/README.md) ·
[Итог реализации и приёмки](docs/IMPLEMENTATION_AND_ACCEPTANCE.md) ·
[Что осталось до сдачи](docs/completion-checklist.md) ·
[Преподавателю](docs/teacher-guide.md)

<div align="center">

[![GitLab CI](https://gitlab.com/k3rnel_co0n/opla-security-lab/badges/main/pipeline.svg)](https://gitlab.com/k3rnel_co0n/opla-security-lab/-/pipelines)
[![GitHub Actions](https://github.com/zackshal/opla-security-lab/actions/workflows/check.yml/badge.svg)](https://github.com/zackshal/opla-security-lab/actions/workflows/check.yml)
[![Лицензия](https://img.shields.io/badge/лицензия-MIT_%2B_GPL--2.0-245de8?style=flat-square)](LICENSING.md)

[![C / eBPF](https://img.shields.io/badge/C%20%2F%20eBPF-XDP-245de8?style=for-the-badge&labelColor=172b49&logo=c&logoColor=white)](xdp/README.md)
[![Python](https://img.shields.io/badge/Python-автоматизация-3776AB?style=for-the-badge&labelColor=172b49&logo=python&logoColor=white)](bin/)
[![Bash](https://img.shields.io/badge/Bash-скрипты-4EAA25?style=for-the-badge&labelColor=172b49&logo=gnubash&logoColor=white)](bin/)
[![QEMU](https://img.shields.io/badge/QEMU-KVM-FF6600?style=for-the-badge&labelColor=172b49&logo=qemu&logoColor=white)](docs/architecture.md)
[![nftables](https://img.shields.io/badge/nftables-изоляция-526580?style=for-the-badge&labelColor=172b49)](docs/security-model.md)
[![nginx](https://img.shields.io/badge/nginx-HTTP-009639?style=for-the-badge&labelColor=172b49&logo=nginx&logoColor=white)](docs/methodology.md)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-хранилище-4169E1?style=for-the-badge&labelColor=172b49&logo=postgresql&logoColor=white)](monitoring/README.md)
[![Suricata](https://img.shields.io/badge/Suricata-IDS%20%2F%20IPS-EF3B2D?style=for-the-badge&labelColor=172b49)](docs/user-guide/commands.md)
[![Zabbix](https://img.shields.io/badge/Zabbix-мониторинг-D40000?style=for-the-badge&labelColor=172b49&logo=zabbix&logoColor=white)](docs/zabbix-guide.md)
[![Ansible](https://img.shields.io/badge/Ansible-развёртывание-EE0000?style=for-the-badge&labelColor=172b49&logo=ansible&logoColor=white)](ansible/README.md)

</div>

Технологические бейджи обозначают состав проекта. Фактические версии
фиксируются в [протоколе среды](docs/versions.md); бейджи CI относятся к
соответствующим репозиториям и не доказывают синхронность GitHub и GitLab.

> **Автономная проверка (15.12.2026) — 1091 тест PASS, 0 SKIP.**
> `make ci-offline` завершился с кодом 0. Проверены 99 Markdown-файлов, 399
> локальных ссылок, 29 CLI-примеров, 0 ошибок. Это подтверждает offline-контракты и
> синтетические fixtures, но не заменяет LIVE-приёмку VM, XDP, IDS и сервисов.
> Исторические результаты сохраняются в датированных протоколах.

<details>
<summary><strong>Навигация по проекту</strong></summary>

- [Что изучается](#что-изучается)
- [Как устроен опыт](#как-устроен-опыт)
- [Демонстрация](#демонстрация)
- [Быстрый старт](#быстрый-старт)
- [Ежедневные команды](#ежедневные-команды)
- [Учебный комплект](#учебный-комплект)
- [Проверки и статус](#проверки-и-статус)
- [Способы развёртывания](#способы-развёртывания)
- [Почтовые уведомления](#почтовые-уведомления)
- [Частые вопросы](#частые-вопросы)
- [Технологии и первичные источники](#технологии-и-первичные-источники)
- [Помощь и участие](#помощь-и-участие)

</details>

## Что изучается

| Направление | Практический результат |
|---|---|
| eBPF/XDP | Ограничение новых IPv4 TCP SYN, политика сканирования, анализ pass/drop |
| Suricata IDS/IPS | Правила обнаружения, события EVE, проверка выбранного режима защиты |
| nginx | Ограничение HTTP-запросов и сравнение ответов 200/429 |
| Независимый клиент | Доступность и задержка HTTP до, во время и после нагрузки |
| Zabbix | Сбор метрик, события и сопоставление наблюдений |
| Эксплуатация | Создание, остановка, восстановление и контролируемое удаление стенда |

Это учебный стенд с ограниченной моделью угроз. Он не заявляет защиту от
произвольного DDoS или готовность к эксплуатации в production.

## Как устроен опыт

1. **Создать нагрузку.** Attacker отправляет конечный поток в изолированную data network.
2. **Наблюдать решение.** XDP предоставляет counters, Suricata - EVE alerts, nginx - HTTP-ответы.
3. **Проверить результат.** Client измеряет доступность, Zabbix показывает метрики, отчёт связывает evidence.

| Роль | Назначение |
|---|---|
| **attacker** | Генерация конечного тестового трафика внутри лаборатории |
| **victim** | HTTP-сервис, XDP и Suricata |
| **client** | Независимая проверка HTTP |

Управление SSH отделено от защищаемой сети данных. Адреса выделяет allocator;
значения на схеме иллюстративны.

![Три роли и отдельные data/management сети](docs/figures/topology.svg)

XDP ограничивает IPv4 TCP SYN и поддерживает scan policy. Suricata обнаруживает
события; блокировка требует отдельно проверенного IPS-режима. nginx ограничивает
HTTP-запросы. В подтверждённом профиле Zabbix зарегистрирован host
`shalashovzk` с 49 items; отдельный dashboard содержит 5 страниц. Число
triggers зависит от конфигурации и не используется как самостоятельный критерий.
[Каталог метрик](docs/metrics-catalog.md) · [Путь пакета](docs/figures/packet-path.svg) ·
[Модель доверия](docs/security-model.md).

## Демонстрация

![Архитектура лаборатории и сохранённые результаты опытов](assets/demo/overview.svg)

*Схема показывает текущую архитектуру. Числовые сцены - визуализация сохранённого
вывода оператора от 24.10.2026; темп анимации не отражает время исполнения.*
[SVG-обзор](assets/demo/overview.svg) · [Данные и происхождение](assets/demo/README.md) ·
[Текстовый результат](assets/demo/results.txt).

### Что показывает опыт

![Сохранённые результаты SYN и отдельного HTTP burst](assets/demo/results.svg)

Карточка построена из [пользовательского transcript от 24.10.2026](assets/demo/observed-results.json).
В SYN-опыте counters выросли на **2003 SYN**, **300 pass**, **1703 drop**;
отдельный HTTP burst дал **11 ответов 200** и **189 ответов 429**.
Фоновые SYN могут влиять на counters. Эти числа не являются измерением pps,
гарантией предотвращения атаки или доказательством непрерывной доступности.

Suricata evidence и полный dashboard в этой исторической записи не показаны.
Сравнивайте данные только внутри одного опыта: результат SYN и HTTP burst
не объединяется в одну временную серию.
[Текстовая версия результатов](assets/demo/results.txt) ·
[Offline CLI/evidence-worker demo](assets/demo/services/README.md) ·
[Все демонстрации и каталог 20 модулей](docs/demonstrations.md).

Полный набор материалов связывает назначение, исходники, тесты, безопасный
пример и фактический статус каждого модуля. Используйте [матрицу приёмки](docs/MODULE_ACCEPTANCE_MATRIX.md)
для 12 групп компонентов и [отчёт демонстрации](docs/DEMONSTRATION_REPORT.md)
для границ OFFLINE/SYNTHETIC/OPERATOR-VERIFIED/LIVE NOT TESTED. Реальные live
доказательства отсутствующих служб не подменяются локальными fixtures.

| Модуль | Назначение и безопасный материал | Исходники / тесты | Статус |
|---|---|---|---|
| Архитектура | C4, topology SVG и deployment flow | [architecture](docs/architecture.md) / `tests/test_microservice_architecture_docs.py` | OFFLINE |
| Структура репозитория | Навигация по коду, docs и assets | [docs README](docs/README.md) / documentation check | OFFLINE |
| CLI и управление | Выбор lab, ownership и fail-closed lifecycle | [CLI](bin/opla-cli.py), [transcript](assets/demo/services/transcript.json) / CLI tests | OFFLINE/SYNTHETIC |
| QEMU/KVM | Lifecycle и resource ownership | [deployment](docs/deployment.md), [Ansible](ansible/) / lifecycle tests | LIVE NOT TESTED |
| Network isolation | Management/data separation и nft contracts | [topology](docs/task-dual-nic-topology.md) / network tests | OFFLINE; LIVE NOT TESTED |
| eBPF/XDP | Defensive policy, build/load и rollback | [xdp](xdp/), [policy](xdp/scan-policy.py) / XDP tests | verifier/cleanup OPERATOR VERIFIED; attach/counters BLOCKED |
| Suricata IDS/IPS | Rule/configuration validation и EVE contract | [Suricata](security/suricata/) / Suricata tests | offline config/fixture PASS; live traffic BLOCKED |
| nginx HTTP protection | Safe HTTP limits и identity marker | [nginx](security/nginx/) / HTTP tests | identity/HTTP OPERATOR VERIFIED; attack scenario NOT TESTED |
| Zabbix monitoring | Items, triggers, dashboard и trapper | [monitoring](monitoring/) / `make zabbix-acceptance` | LIVE VERIFIED: 7.0.19, host 10673, dashboard 5 pages, 3 history samples / 5 s |
| PostgreSQL | Database ownership и monitoring integration | [SQL](monitoring/sql/) / integration tests | OFFLINE; LIVE NOT TESTED |
| Telemetry | Host-side и guest-local collector contexts | [bridge.py](monitoring/bridge.py), [local-bridge.py](monitoring/local-bridge.py) / `tests/test_monitoring.py` | 3 sequential Zabbix samples OPERATOR VERIFIED |
| Synthetic IDS events | Безопасные fixture events | [practical registry](docs/practical-work-registry.md) / fixture tests | SYNTHETIC |
| Event correlation | Provenance, correlation limits и attribution | [correlator](bin/opla-event-correlator.py) / correlation tests | OFFLINE/SYNTHETIC |
| Incident reporting | Report export и uncertainty preservation | [incident report](bin/opla-incident-report.py) / exporter tests | OFFLINE/SYNTHETIC |
| Evidence manifest | SHA-256, provenance и safe paths | [evidence](security/evidence/) / verifier tests | OFFLINE |
| Backup/restore | Contracts, ownership и hash verification | [backup verifier](tools/verify-db-backup.sh) / backup tests | LIVE NOT TESTED |
| GitHub/GitLab CI | Offline CI и deployment contracts | [.github](.github/), [ci](ci/) / CI tests | OFFLINE |
| Hooks, skills, agents | Каноническая agent infrastructure | [.agent-kit](.agent-kit/), [.agents](.agents/), [.codex](.codex/) / structural check | OFFLINE |
| Automated testing | Regression, syntax, packet и docs gates | [Makefile](Makefile) / `make check` | OFFLINE: 1091/0 |
| Release acceptance | Matrix, runbook, reports и artifacts | [acceptance matrix](docs/MODULE_ACCEPTANCE_MATRIX.md), [runbook](docs/DEMONSTRATION_RUNBOOK.md) / release checks | PARTIAL; LIVE NOT TESTED |

Подробные команды и ограничения каждого пункта приведены в [каталоге
демонстраций](docs/demonstrations.md); существующие изображения в
`assets/demo/` помечены как исторические или SYNTHETIC и не являются
неподтверждёнными live screenshots.

### Демонстрация проекта: карта материалов

Материалы разделяют `OFFLINE`, `SYNTHETIC` и `LIVE NOT TESTED`. Исторические
изображения и наблюдения из `assets/demo/` не выдаются за свежие live-логи.

| Модуль | Демонстрация | Исходники и тесты | Статус |
|---|---|---|---|
| Архитектура и структура | [C4](docs/architecture.md), [docs](docs/README.md) | `bin/`, `docs/`, `tests/` | OFFLINE |
| CLI и lifecycle | [commands](docs/user-guide/commands.md), [service demo](assets/demo/services/README.md) | `bin/opla-cli.py`, `tests/` | OFFLINE/SYNTHETIC |
| QEMU/KVM и isolation | [deployment](docs/deployment.md), [topology](docs/figures/topology.svg) | `bin/lab-lifecycle.py`, `tests/test_lifecycle_artifacts.py` | LIVE NOT TESTED |
| eBPF/XDP | [XDP guide](docs/user-guide/xdp.md) | `xdp/`, `tests/test_xdp_runtime_guard.py` | verifier/cleanup OPERATOR VERIFIED; attach BLOCKED |
| Suricata и nginx | [security model](docs/security-model.md), [methodology](docs/methodology.md) | `security/`, `tests/` | Suricata offline; nginx identity OPERATOR VERIFIED |
| Zabbix, PostgreSQL и telemetry | [monitoring](monitoring/README.md) | `monitoring/`, `tests/test_monitoring.py` | API/dashboard/history OPERATOR VERIFIED; local action delivery PASS |
| Events, correlation, incidents | [report](docs/DEMONSTRATION_REPORT.md) | `bin/opla-event-correlator.py`, `bin/opla-incident-report.py` | SYNTHETIC/OFFLINE |
| Evidence SHA-256 | [evidence index](docs/evidence/README.md) | `security/evidence/`, `tests/` | OFFLINE |
| Backup/restore | [backup guide](docs/backup-restore.md) | `tools/`, `tests/` | Contract only; LIVE NOT TESTED |
| CI, hooks, skills, agents | [release](docs/release.md), [.agent-kit](.agent-kit/) | `.github/`, `.gitlab-ci.yml`, `.codex/`, `.agents/` | STRUCTURAL OFFLINE |
| Acceptance and release | [final report](docs/FINAL_ACCEPTANCE_REPORT.md), [matrix](docs/MODULE_ACCEPTANCE_MATRIX.md) | `Makefile`, `tests/` | OFFLINE; LIVE BLOCKED |

Для полного списка безопасных команд и ограничений используйте
[DEMONSTRATION_RUNBOOK.md](docs/DEMONSTRATION_RUNBOOK.md).

## Быстрый старт

Целевой профиль встроенного стенда - **Debian 12/13, x86_64, QEMU/KVM**.
Нужны systemd, QEMU/libguestfs, cloud-init tooling, nftables, Python/PyYAML,
Make, OpenSSH, Docker Engine и Compose. Поддержка других ОС и архитектур
не подтверждена; подробности в [матрице платформ](docs/platform-compatibility.md). Create проверяет минимум
**5 GiB MemAvailable**. Для полного опыта ориентир - 12 GiB RAM и 30 GiB
свободного диска; это запас для планирования, а не измеренный минимум. [Полные требования](docs/test-host-spec.md) и
[подготовка host-зависимостей](docs/deployment.md#1-подготовка-локального-qemu-хоста).

Текущий операторский `opla-runtime` — Debian 13 с проверенным SSH и профилем
`existing-runtime`. Фактические статусы и границы проверок приведены в
[итоге реализации и приёмки](docs/IMPLEMENTATION_AND_ACCEPTANCE.md). Старые
протоколы могут описывать состояние до deployment и не переопределяют текущий receipt.

### Установка и запуск

Команды выполняются **на выделенном или явно допущенном тестовом хосте**.
Create меняет host networking; delete безвозвратно удаляет выбранные VM-диски.
Трафик разрешён только в data network своей лаборатории.

Сначала получите исходники и перейдите в каталог проекта:

```bash
git clone --branch development/autonomous-offline https://github.com/zackshal/opla-security-lab.git
cd opla-security-lab
```

Сначала подготовьте зависимости по [инструкции хоста](docs/deployment.md#1-подготовка-локального-qemu-хоста).
`make bootstrap` скачивает базовый образ; эта команда **не устанавливает
зависимости хоста**. Проверьте исходники обычным пользователем:

```bash
python3 -m compileall -q bin tests
make check
python3 tools/check-documentation.py
```

Для этих проверок нужны Python/PyYAML, Bash, Make и C-компилятор. Причины
`skipped` сохраняются в протоколе. После проверки переходите к развёртыванию.

**1. Выберите профиль работы.**

Для offline/component проверки используйте `make check` и
`make acceptance PROFILE=component`. Для существующего runtime не создавайте
новую лабораторию: используйте `make start`, `make status`, `make health`,
`make dashboard`, `make monitoring-configure` и `make zabbix-acceptance` согласно
[операционному руководству](docs/semester-work/user-guide.md).

Исторический трёхролевой QEMU/KVM-сценарий ниже сохраняется как отдельный
режим воспроизведения и не является требованием для `existing-runtime`.

### Отдельный полигон QEMU/KVM

**1. Подготовьте образы трёх ролей.**

```bash
make bootstrap
make images
```

Образ victim содержит Suricata, PyYAML, nginx и BPF toolchain; attacker -
hping3, nmap, arp-scan, yersinia и tcpdump. Готовые проверенные образы
переиспользуются. Для прерванной сборки - [восстановление images](docs/user-guide/commands.md).

**2. Установите проверенный snapshot и CLI.**

```bash
python3 bin/opla-system-install.py --source "$PWD"
sudo python3 bin/opla-system-install.py --source "$PWD" --install \
  --destination /opt/opla --expected-sha256 DIGEST
python3 /opt/opla/bin/opla-cli-install.py install
sudo install -d -o root -g root -m 0755 /var/lib/opla
```

Замените `DIGEST` напечатанным SHA-256 после просмотра исходников. Установка копирует код
и образы в **новый** root-owned каталог. Для обновления существующей версии
выберите другой путь и используйте его в дальнейших командах.
[Установка и обновление](docs/local-system-install.md). Checkout и `/opt` независимы.

**3. Создайте лабораторию и выберите напечатанный ID.**

```bash
opla lab create --confirm-host-changes
opla lab list
opla lab select lab-XXXXXXXX
opla lab ready
```

`lab-XXXXXXXX` в примерах заменяется реальным ID. Ожидается `cloud-init done`
для всех трёх VM. Если `LAB_DIR` задан в окружении, он имеет приоритет над
сохранённым выбором.

**4. Активируйте защиту и мониторинг.**

```bash
opla lab activate lab-XXXXXXXX
opla xdp stats
opla ids status
```

Активация настраивает гостевые модули, Zabbix/PostgreSQL, dashboard и collector.
Настройка запросит учётные данные Zabbix. Откройте [локальный Zabbix](http://127.0.0.1:8080),
смените начальный пароль и проверьте свежесть Latest data выбранного host.
[Руководство по Zabbix](docs/zabbix-guide.md).

В штатном Ansible deployment telemetry запускается внутри гостя через
`monitoring/local-bridge.py` и `opla-telemetry.service`. В host-side CLI режиме
`make monitoring-start` запускает `monitoring/bridge.py`, который подключается
к гостю по management SSH. Это разные deployment contexts; одновременно оба
сборщика для одного lab не запускаются. Подтверждённый SSH-интерфейс не
назначается data-интерфейсом автоматически.

Для повседневной демонстрации доступны единые команды из корня репозитория:

```bash
make start      # штатно запустить выбранный существующий стенд
make status     # read-only состояние и свежесть collector snapshot
make health     # JSON health; отсутствующие данные остаются NOT TESTED
make dashboard  # навигация к Zabbix и локальным материалам
make test       # переносимые offline-тесты
make evidence   # отдельный evidence run с manifest и SHA-256
make report     # отчёт по последнему фактическому evidence run
make stop       # штатно остановить стенд
```

`make evidence` не выполняет live probes, не требует `sudo` и не затрагивает
`ens1` или работающие службы. Каталоги находятся в
`release-artifacts/evidence/runs/`; live acceptance остаётся `BLOCKED`, пока
не собраны обязательные многомашинные receipts.

**5. Выполните конечный сценарий.**

```bash
opla scenario check syn-scan-baseline --lab lab-XXXXXXXX
opla scenario run syn-scan-baseline --lab lab-XXXXXXXX --confirm lab-XXXXXXXX
```

Сохраните каталог результатов, указанный в выводе. Для вывода о доступности на всём
интервале нужна [непрерывная проверка с client](docs/task-client-coverage.md).
[Пошаговый учебный опыт](docs/methodology.md).

## Ежедневные команды

| Действие | Команда |
|---|---|
| Выбрать лабораторию | `opla lab list` → `opla lab select lab-XXXXXXXX` |
| Проверить VM / guest readiness | `opla lab status` · `opla lab ready` |
| Проверить защиту | `opla xdp stats` · `opla ids status` |
| Проверить Suricata marker | `opla ids test` |
| Остановить сбор метрик | `opla monitoring stop` |
| Остановить VM, сохранив диски | `opla lab stop` |
| Продолжить работу | `opla lab start` → `opla lab ready` |

### Завершение работы и удаление

Обычная остановка через `opla lab stop` сохраняет диски. Следующий блок
**безвозвратно удаляет выбранный стенд**; выполняйте его после сохранения результатов:

```bash
opla monitoring stop
opla lab stop
opla lab delete lab-XXXXXXXX --confirm-lab lab-XXXXXXXX
```

Для массового удаления используйте [готовый Bash-блок с подтверждением](docs/data-lifecycle.md#9-удалить-все-зарегистрированные-лаборатории).
Он останавливается при первой ошибке ownership-проверок. Shared Zabbix, история
БД и role images сохраняются. [Backup и восстановление](docs/backup-restore.md).

## Учебный комплект

| Материал | Содержание |
|---|---|
| [Методические указания](docs/methodology.md) | Теория, две схемы, установка, опыт и восстановление |
| [ФОС](docs/fos.md) | 5 практических заданий, 12 вопросов самопроверки, тест из 15 вопросов |
| [Шаблон отчёта](docs/report-template.md) | Результаты, fingerprints, client coverage и выводы |
| [Соответствие ТЗ](docs/requirements-traceability.md) | Требования исходного PDF и условия итоговой приёмки |
| [Средства и лицензии](docs/software.md) | Версии, назначение, установка и незакрытые лицензионные проверки |

Сборка трёх публичных PDF - методички, инженерного отчёта и портфолио:

```bash
make docs-deps
make docs
```

`make docs-deps` создаёт локальное окружение и скачивает закреплённые Python-зависимости;
нужны доступ к сети и шрифты Liberation/DejaVu. Результат - каталог
`release-artifacts/public/`. Если зависимости уже установлены, достаточно `make docs`.

Ключ преподавателя хранится отдельно и не входит в публичный clone. При наличии
локального `docs/teacher-key.md` он собирается через `make docs-teacher` в приватный
каталог. [Правила публикации](docs/release.md) · [Все документы](docs/README.md).

## Проверки и статус

Автономные проверки охватывают локальный код. Для стенда отдельно учитываются
подтверждённые события 34 и 35. Action 10 доставил оба письма для событий 47 и 48 локальному SMTP-приёмнику.

| Проверка | Результат | Граница подтверждения |
|---|---|---|
| Основной набор | 1091 PASS, 0 SKIP | Последний локальный `make check` на текущем дереве |
| Жизненный цикл | 118 тестов прошли | Подмножество основного набора, не дополнительные 118 |
| C packet harness | PASS | Проверка логики пакетов вне ядра |
| Документы | Проверены ссылки и примеры CLI | Не подтверждает выполнение команд на стенде |
| Полная приёмка | **BLOCKED** | Нужен чистый live-прогон трёх ВМ |

Повторить автономные проверки:

```bash
python3 -m compileall -q bin tests
make check
make acceptance-offline
python3 tools/check-documentation.py
git diff --check
```

В предыдущем ограниченном окружении аудита недоступны Unix-сокеты; часть тестов требует запуска обычным
пользователем. На подходящем Linux-хосте эти проверки необходимо выполнить,
а не переносить причины пропуска автоматически.

KVM, verifier/attach реального ядра, IDS/IPS под нагрузкой, Zabbix API и
восстановление после сбоя требуют отдельной проверки. Порядок завершения:
[чек-лист сдачи](docs/completion-checklist.md) → [E2E-план](docs/e2e-test-plan.md) →
[протокол](docs/run-protocol.md) → [матрица требований ТЗ](docs/requirements-traceability.md).

## Способы развёртывания

**Полный встроенный стенд - локальный QEMU/KVM attacker/victim/client.**
Ansible может [подготовить QEMU-хост](docs/deployment.md#1-подготовка-локального-qemu-хоста)
или настроить [отдельный Debian 13 security node](docs/deployment.md).
Server profile имеет свой scope; это отдельная конфигурация от учебных трёх VM.
Доступ к удалённому узлу описан для SSH, bastion и уже настроенного VPN.
[Выбор платформы и ограничения](docs/platform-compatibility.md).

## Почтовые уведомления

Получатели задаются пользователем - от 1 до 20 адресов. Gmail используется как
SMTP sender через локальный Tor SOCKS5; это факультативная интеграция.
Worker следует за выбранным lab и ведёт отдельные очереди.

### После создания API token в Zabbix

Для новой конфигурации запустите `alert_delivery.py configure`. Если
`~/.config/opla/alerts.json` уже существует, замените token без повторного setup:

```bash
python3 /opt/opla/monitoring/alert_delivery.py api-token
python3 /opt/opla/monitoring/alerts_service.py install
```

Смена списка адресов - действие `recipients`. Token и Gmail app password
вводятся скрыто. [Полная настройка, тест письма и диагностика API](monitoring/README.md#пошаговая-настройка-уведомлений).
Если установленная копия не знает этих действий, сначала
[обновите snapshot](docs/local-system-install.md#обновление-установленного-cli).

## Частые вопросы

**Можно ли развернуть стенд без QCOW2 из архива?**

Да, recipe предусмотрен: `make bootstrap` скачивает базовый Debian-образ,
`make images` подготавливает три роли. Нужны зависимости, сеть и место на диске.
Текущий `latest` может дать новые пакеты, поэтому сохраняйте фактические hashes
и manifests; повторная сборка не гарантирует побайтового совпадения старых образов.

**Почему `recipients` или `api-token` не распознаётся?**

Установленный `/opt` snapshot старше checkout. Обновите код по
[инструкции установки](docs/local-system-install.md#обновление-установленного-cli).
Git pull обновляет исходники; пользовательский CLI вызывает свою установленную копию.

**Почему `lab activate` требует trusted installation?**

Привилегированные операции принимают root-owned код и проверяют locks/receipts.
Установите проверенный snapshot. Смена ownership рабочего checkout и отключение
проверок не являются процедурой установки.

**Что делать с оставшимся `.qcow2.part`?**

Проверьте candidate и отсутствие его использования, затем примените
`opla system image-resume --role victim` для нужной роли.
[Подробности восстановления](docs/user-guide/commands.md). Образы работающих VM не перезаписываются.

**Почему график показывает старые числа?**

Проверьте выбранный lab/host и время последнего sample. Нулевая нагрузка и
отсутствие свежих данных - разные состояния. См. [диагностику мониторинга](monitoring/README.md).

**Выполнено ли ТЗ полностью?**

Учебные материалы подготовлены, offline-проверки выполняются. Для итоговой
приёмки нужны чистый live-прогон, точные manifests версий/лицензий и согласование
преподавателя. [Последовательная проверка шести критериев ТЗ](docs/requirements-traceability.md#5-последовательная-проверка-критериев-приёмки).

## Технологии и первичные источники

| Слой | Документация |
|---|---|
| Виртуализация и ОС | [QEMU](https://www.qemu.org/docs/master/system/index.html) · [KVM](https://docs.kernel.org/virt/kvm/) · [Debian Cloud](https://cloud.debian.org/images/cloud/) |
| Защита ядра | [Linux BPF](https://docs.kernel.org/bpf/) · [XDP](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_XDP/) · [libbpf](https://github.com/libbpf/libbpf) |
| IDS и HTTP | [Suricata 7.0](https://docs.suricata.io/en/suricata-7.0.10/) · [nginx limit_req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) |
| Мониторинг | [Zabbix 7.0](https://www.zabbix.com/documentation/7.0/en/manual) · [API](https://www.zabbix.com/documentation/7.0/en/manual/api) · [PostgreSQL](https://www.postgresql.org/docs/16/) |
| Управление | [nftables](https://netfilter.org/projects/nftables/) · [OpenSSH](https://www.openssh.com/manual.html) · [systemd](https://www.freedesktop.org/software/systemd/man/latest/) |
| Сборка и поставка | [Docker Compose](https://docs.docker.com/compose/) · [Ansible](https://docs.ansible.com/) · [GitLab CI](https://docs.gitlab.com/ci/) |

[Полный список средств](docs/software.md) · [Источники теории](docs/sources.md) ·
[Версии и воспроизводимость](docs/versions.md).

## Помощь и участие

Начните с [диагностики](docs/operations.md) и [справочника CLI](docs/user-guide/commands.md).
В [GitLab issue](https://gitlab.com/k3rnel_co0n/opla-security-lab/-/issues) приложите
commit, шаги воспроизведения и обезличенный вывод. Секреты и private keys не публикуются.

[CONTRIBUTING](CONTRIBUTING.md) · [Лицензия проекта](LICENSE) ·
[Лицензии компонентов](LICENSING.md) · [История изменений](docs/CHANGELOG.md).
