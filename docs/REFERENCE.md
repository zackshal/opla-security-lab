# Технический справочник

[Главная](../README.md) · [Руководство по стенду](GUIDE.md) · [Учебные материалы](COURSE.md)

## Содержание

- [Целевая микросервисная архитектура](#architecture)
- [Contributing](#contributing)
- [Licensing notices](#licensing)
- [Ansible](#ansible)
- [Иллюстрации OPLA](#assets-demo)
- [Записанная демонстрация сервисов](#assets-demo-services)
- [CI and delivery](#ci)
- [`ci/live/` — live-acceptance для ТЗ №2 и №5](#ci-live)
- [Changelog](#changelog)
- [Документация OPLA](#readme)
- [Acceptance](#acceptance)
- [ADR: целевые сервисные границы](#adr-microservice-architecture)
- [ADR: layout хранения OPLA](#adr-opla-storage-layout)
- [ADR: Trust Gate B](#adr-trust-gate-b)
- [CI/CD и release practices](#ci-cd-release-practices)
- [E2E test plan](#e2e-test-plan)
- [Engineering workflow](#engineering-workflow)
- [Evidence index](#evidence)
- [Host Admission](#host-admission)
- [Integration readiness plan](#integration-readiness-plan)
- [Integration runbook](#integration-runbook)
- [Граф lifecycle](#lifecycle-call-graph)
- [Live acceptance runbook](#live-acceptance-runbook)
- [Каталог метрик](#metrics-catalog)
- [Multi-architecture support](#multiarch-support)
- [Platform backend architecture](#platform-backend-architecture)
- [Platform compatibility](#platform-compatibility)
- [Release](#release)
- [Протокол запуска](#run-protocol)
- [Runtime readiness](#runtime-readiness)
- [Модель безопасности](#security-model)
- [Архитектура управления сервисами](#service-management-architecture)
- [Client coverage](#task-client-coverage)
- [Dual-NIC topology](#task-dual-nic-topology)
- [Спецификация тестового хоста](#test-host-spec)
- [Версии и воспроизводимость](#versions)
- [Acceptance record](#engineering-templates-acceptance)
- [Architecture decision](#engineering-templates-adr)
- [Implementation plan](#engineering-templates-implementation)
- [Task contract](#engineering-templates-task)
- [PDF-сборка OPLA](#tools)
- [eBPF/XDP](#xdp)

<a name="architecture"></a>

<!-- chapter docs/architecture.md -->
## Целевая микросервисная архитектура

Базовая реализация — один модульный control plane с изолированными adapter- и
evidence-границами. Целевые сервисы описаны в ADR; независимый production
runtime ещё не заявлен.

Live three-VM acceptance для текущей ветки не выполнена. Остальные ОС и ISA должны отображаться как `UNKNOWN`, `BLOCKED` или `FEASIBLE`, а не как доказанная
поддержка. QEMU/KVM, XDP, Suricata, nginx, Zabbix/PostgreSQL и Ansible остаются
отдельными проверяемыми модулями с независимым evidence.
<!-- /chapter -->

<a name="contributing"></a>

<!-- chapter CONTRIBUTING.md -->
## Contributing

Проект OPLA я веду как открытый учебный репозиторий. Для изменений прошу сохранять проверяемость результатов, историю авторства и границы безопасности; технические правила ниже действуют независимо от того, кто вносит исправление.

Use a dedicated branch and small commits. Preserve licensing and Git authorship. Keep comments focused on invariants, boundary conditions and operational hazards.

Run make check and git diff --check. Changes to BPF also require clang -target bpf and a real verifier/attach test. Suricata changes require tools/check-suricata.py, then IDS and IPS acceptance on a live sensor. Ansible syntax-check is distinct from deployment, repeated-run and reboot checks.

Update the root README with configuration changes and actual evidence. Do not report mock tests as live integration results or invent performance improvements.
<!-- /chapter -->

<a name="licensing"></a>

<!-- chapter LICENSING.md -->
## Licensing notices

В OPLA я использую компоненты с разными свободными лицензиями и сохраняю их исходные уведомления. Наличие лицензии MIT в корне не отменяет лицензий отдельных файлов и зависимостей.

The existing root [LICENSE](../LICENSE) contains the project MIT notice and its copyright attribution. It is preserved unchanged.

[xdp/xdp_ddos_protect.c](../xdp/xdp_ddos_protect.c) carries `SPDX-License-Identifier: GPL-2.0` and declares the BPF program license as GPL. The full GPL version 2 text is included in [LICENSES/GPL-2.0.txt](../LICENSES/GPL-2.0.txt). This release preserves these existing file-level notices; it does not relabel every source file as MIT or remove attribution.
<!-- /chapter -->

<a name="ansible"></a>

<!-- chapter ansible/README.md -->
## Ansible

Playbook я разделил по назначению: подготовка лабораторного хоста, предварительная проверка и развёртывание отдельного узла. Синтаксическая проверка playbook не равна подтверждённому развёртыванию.

Подробный runbook: [локально, SSH, VPN и bastion](GUIDE.md#deployment).

| Playbook | Назначение | Целевой узел |
|---|---|---|
| `lab-host.yml` | Пакеты для QEMU/KVM-лаборатории; опциональная установка Docker | Выделенный Debian 12/13 amd64 |
| `preflight.yml` | Read-only проверка интерфейса, Docker Compose и controller BPF object | Debian 13 security node |
| `site.yml` | XDP, Suricata, nginx, Zabbix/PostgreSQL и локальная телеметрия | Выделенный Debian 13 security node |

`lab-host.yml` не создаёт ВМ/образы и не запускает мониторинг; для этого остаётся Makefile. `site.yml` не является playbook создания QEMU-стенда. Он требует Docker Compose и собранный объект заранее. Серверная ветка не автоматизирует пассивный AF_PACKET scan detector, Tor и Gmail/Proton polling daemon из лабораторного профиля; optional mail в site.yml — другой путь через Zabbix media type.

Inventory examples не содержат ключей или рабочих адресов. Local connection выполняет задачи на текущем узле без SSH. VPN inventory использует SSH по VPN-адресу: сначала должен существовать маршрут VPN. Создание VPN-туннеля этим комплектом не выполняется.
<!-- /chapter -->

<a name="assets-demo"></a>

<!-- chapter assets/demo/README.md -->
## Иллюстрации OPLA

[Главная страница проекта](../README.md) · [Документация](REFERENCE.md#readme)

### Источники

| Иллюстрация | Откуда взяты подписи |
|---|---|
| [Заголовок](../assets/demo/banner.svg) | Название и подзаголовок README |
| [Схема сети](figures/topology.svg) | Таблица ролей и описание управления SSH |
| [Ход опыта](../assets/demo/overview.svg) | Три шага из раздела «Как устроен опыт» |
| [Результаты](../assets/demo/results.svg) | Раздел «Что показывает опыт» |

Текст и числа в SVG сверяются с корневым README. На карточке результатов SYN и HTTP показаны раздельно. Длина каждого сегмента относится только к своей полосе. Подписи передают значения без необходимости различать цвета.

[Вывод оператора](../assets/demo/observed-results.json) · [Текстовая версия](../assets/demo/results.txt) · [Контрольные суммы](../assets/demo/media-manifest.json)

### Проверка перед публикацией

1. Сверить подписи SVG с корневым README, включая ограничения под диаграммами.
2. Проверить относительные ссылки и открыть предпросмотр Markdown на нужной ветке. Перед публикацией убедиться, что подписи читаются в узком окне.
3. После изменения карточек обновить SHA-256 соответствующих файлов в media-manifest.json и выполнить проверки из корня проекта.

```sh
python3 tools/check-documentation.py
python3 -B -m unittest discover -s tests -p test_demo_media_contract.py
```

### Архивные материалы

[GIF](../assets/demo/overview.gif) · [Карточка PNG](../assets/demo/results.png) · [Отдельная демонстрация CLI](REFERENCE.md#assets-demo-services)

Для сборки архивных GIF и PNG нужны Pillow и шрифты DejaVu. Скрипт читает сохранённые наблюдения. При сборке в отдельную папку он копирует готовые SVG и создаёт манифест. Сборка не запускает виртуальные машины.

```sh
python3 tools/build-demo.py --output release-artifacts/readme-media
```
<!-- /chapter -->

<a name="assets-demo-services"></a>

<!-- chapter assets/demo/services/README.md -->
## Записанная демонстрация сервисов

Это реальный вывод CLI и отдельных процессов с синтетическими evidence.
VM, SSH, Docker и сетевые правила хоста не изменялись.

![Визуализация записанного вывода](../assets/demo/services/terminal.svg)

[Полный stdout/stderr, exit codes, fixtures и hashes](../assets/demo/services/transcript.json)

### Шаг 1

```text
$ python3 bin/opla-cli.py --help
CLI help: lab, vm, deploy, xdp, ids, scenario, report, monitoring, system
```

### Шаг 2

```text
$ python3 bin/opla-cli.py system services
opla-control: NOT_STARTED
opla-evidence: NOT_STARTED
opla-guest-agent: NOT_STARTED
opla-host-backend: NOT_STARTED
opla-monitoring: NOT_STARTED
```

### Шаг 3

```text
$ python3 bin/opla-cli.py system services
opla-control: NOT_STARTED
opla-evidence: RESPONDING
opla-guest-agent: NOT_STARTED
opla-host-backend: NOT_STARTED
opla-monitoring: NOT_STARTED
```

### Шаг 4

```text
$ python3 bin/opla-cli.py report incident <experiment> --via-service --lab lab-DEMO
SYN delta: 50
Suricata: unavailable
Complete evidence verified: False
```

### Шаг 5

```text
$ python3 bin/opla-cli.py report incident <experiment> --via-service --lab lab-OTHER
OPLA: ошибка запуска: service blocked request; inspect operation evidence before retry
exit code: 2
```

### Шаг 6

```text
$ python3 bin/opla-cli.py system services
opla-control: NOT_STARTED
opla-evidence: NOT_STARTED
opla-guest-agent: NOT_STARTED
opla-host-backend: NOT_STARTED
opla-monitoring: NOT_STARTED
```

SVG — визуализация сохранённого вывода, не скриншот и не измерение производительности.
Синтетический lab-DEMO не является созданной лабораторией.
<!-- /chapter -->

<a name="ci"></a>

<!-- chapter ci/README.md -->
## CI and delivery

CI я использую для повторяемых проверок исходников и конфигураций. Результаты автоматизированных тестов не подменяют запуск XDP в ядре и испытания реальной сети.

[Root README](../README.md#сборки) describes validation boundaries and observed pipeline results.

GitLab runs portable/configuration tests, BPF compilation and package generation. `bpf-build` has `dependencies: []`; `delivery` fetches only its BPF artifacts via `needs`. `FF_USE_DIRECT_DOWNLOAD=false` avoids requesting the direct download mode that produced an observed CDN 403.

GitHub Actions uses hosted runners with Debian containers and read-only repository permissions. It runs equivalent portable/configuration checks, then builds and uploads the BPF package. GitHub's workflow is newly prepared; its first live run is not yet confirmed.

`ci/package.sh` accepts `CI_COMMIT_SHA` (GitHub passes `github.sha` explicitly), verifies the object checksum and packages only object/build metadata. SHA-256 detects changes but is not a signature or independent provenance proof.

GitLab staging deployment requires `OPLA_DEPLOY_ENABLED=1`, protected default branch, a manual job, and a separate runner tagged `opla-deploy`. Protected File variables are `OPLA_DEPLOY_INVENTORY`, `OPLA_DEPLOY_VARS`, `OPLA_SSH_PRIVATE_KEY`, `OPLA_SSH_KNOWN_HOSTS`; check `deploy.sh` before configuring them. Host key checking stays enabled. Deployment has not been accepted on a real server.

The public branch contains the reviewed source tree; private audit notes and historical release bookkeeping stay outside the repository.
<!-- /chapter -->

<a name="ci-live"></a>

<!-- chapter ci/live/README.md -->
## `ci/live/` — live-acceptance для ТЗ №2 и №5

Тонкая обёртка вокруг одного портативного оркестратора. GitLab и GitHub
отличаются только entrypoint; сама логика одинаковая.

### Состав

- `run-live-acceptance.sh` — единственная точка входа, платформенно-независимая.
- `verify-evidence.py` — валидатор `manifest.json` и хэшей; выдаёт PASS/BLOCKED.
- `cleanup-stale-labs.sh` — ручная уборка после сбоя.
- `manifest-schema.json` — контракт формата manifest.
- `lib/common.sh` — env, логи, `step`, `capture`, `cleanup_lab`.
- `lib/preflight.sh` — KVM, RAM, disk, tools, `sudo -n`, outbound.
- `lib/lifecycle.sh` — bootstrap → images → install → create → ready →
  activate → scenario → recovery.
- `lib/evidence.sh` — версии, хэши, отчёты, manifest.

### Локальная проверка обвязки
```bash
OPLA_DRY_RUN=1 ci/live/run-live-acceptance.sh
```

В dry-run не выполняются host probes, `sudo`, сеть, QEMU, CLI или lifecycle.
Создаётся синтетический `manifest.json`, а итог намеренно `BLOCKED` (exit 2),
поскольку dry-run не является acceptance evidence. Это проверяет только форму
артефактов и verifier; для реального результата нужен dedicated host.

### Полный прогон (на выделенном хосте)
```bash
sudo -v # закэшировать sudo, иначе прервётся на activate
OPLA_ZABBIX_USER=... OPLA_ZABBIX_PASSWORD=...
bash ci/live/run-live-acceptance.sh
```

В CI это делает job `live_acceptance` (GitLab) или workflow `Live Acceptance`
(GitHub). См. `docs/live-acceptance-runbook.md`.

### Переменные

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `OPLA_SCENARIO` | `syn-scan-baseline` | имя сценария |
| `OPLA_SKIP_RECOVERY` | `0` | пропустить stop/start-drill |
| `OPLA_KEEP_LAB` | `0` | оставить лабораторию после прогона |
| `OPLA_DRY_RUN` | `0` | безопасный синтетический отчёт без host probes; итог BLOCKED |
| `OPLA_ZABBIX_USER` / `OPLA_ZABBIX_PASSWORD` | — | активация Zabbix |
| `OUTPUT_DIR` | `$CI_PROJECT_DIR/live-acceptance-output` | куда складывать артефакты |

### Проверка результата вручную
```bash
python3 ci/live/verify-evidence.py --check live-acceptance-output
ci/live/cleanup-stale-labs.sh lab-XXXXXXXX
```

Recovery всегда получает один точный lab ID; автоматический поиск по префиксу
запрещён, поскольку ID создаются случайно и selection не доказывает ownership.


Печатает `{"overall_status": "PASS"|"BLOCKED", "blockers": [...]}` и
перезаписывает `verification.json`. Это ровно то, что job проверяет
финальным шагом скрипта.

### Чего этот комплект не делает

- Не заменяет `make check` и `make acceptance-offline` — это отдельные jobs.
- Не запускает clang verifier и KVM-приёмку вне своего стенда.
- Не устанавливает сам runner.
- Не настраивает Zabbix. Если активация требует credentials и без них завершается
  ошибкой, acceptance останавливается fail-closed; `SKIPPED` для Zabbix возможен
  только после успешной остальной активации и не означает PASS всей приёмки.
<!-- /chapter -->

<a name="changelog"></a>

<!-- chapter docs/CHANGELOG.md -->
## Changelog

### 2026-11-08

- Усилены CLI/lifecycle/evidence guards и offline acceptance contracts.
- Убрана зависимость Ansible automation от session-specific `/tmp` path.
- Восстановлены документационные contracts; live acceptance по-прежнему
  `NOT TESTED` до dedicated-host прогона.
<!-- /chapter -->

<a name="readme"></a>

<!-- chapter docs/README.md -->
## Документация OPLA

Начать с [README](../README.md). Для завершения работы используйте
[чек-лист сдачи](COURSE.md#completion-checklist): что уже готово и какие проверки ещё нужны.

### Выбор документа

| Что нужно проверить | Где смотреть |
|---|---|
| Результаты из корневого README | [Источники иллюстраций](REFERENCE.md#assets-demo) |
| Работа штатного HTTP на временных гостях | [Сборка и проверка журналов](GUIDE.md#three-vm) |
| Состояние существующей лаборатории | [Диагностика операций](GUIDE.md#operations) |
| Изменение документации | [Проверка ссылок и графики](REFERENCE.md#assets-demo) |

### Учебный комплект по ТЗ

- [Руководство преподавателя](COURSE.md#teacher-guide): демонстрация, вопросы и проверка результатов.

- [Методические указания](COURSE.md#methodology): теория, две схемы, подготовка и девять разделов работы.
- [ФОС](COURSE.md#fos): практические задания, вопросы и тест; ключ передаётся преподавателю отдельно.
- [Шаблон отчёта](COURSE.md#report-template), [средства/лицензии](COURSE.md#software), [версии](REFERENCE.md#versions).
- [Соответствие ТЗ и критерии приёмки](COURSE.md#requirements-traceability).
- Студенческий PDF: `make docs`; отдельный ключ: `make docs-teacher`.

### Пользователю

1. [Установка и обновление](GUIDE.md#local-system-install): checkout, root-owned code и wrapper.
2. [Руководство оператора](GUIDE.md#operator-guide): create/start/ready/stop, права и статусы.
3. [Справочник команд](GUIDE.md#user-guide-commands) и [VM](GUIDE.md#user-guide-virtual-machines).
4. [Демонстрации](GUIDE.md#demonstrations): реальные recordings и их ограничения.
5. [Диагностика](GUIDE.md#operations), [backup/restore](GUIDE.md#backup-restore), [данные и удаление](GUIDE.md#data-lifecycle).

### Архитектура и подтверждение

- Текущий статус и результаты проверок смотрите через `make check`; исторические audit-файлы не входят в public clone.


- [Краткая архитектура](REFERENCE.md#architecture), [сервисное управление](REFERENCE.md#service-management-architecture), [ADR](REFERENCE.md#adr-microservice-architecture).
- [Ресурсы и обычный пользователь](GUIDE.md#resource-and-user-operation), [модель доверия](REFERENCE.md#security-model).
- [Платформы](REFERENCE.md#platform-compatibility), [multiarch](REFERENCE.md#multiarch-support), [host specification](REFERENCE.md#test-host-spec).
- [Evidence index](REFERENCE.md#evidence), [матрица приёмки](REFERENCE.md#acceptance), [протокол](REFERENCE.md#run-protocol).
- [Runtime readiness](REFERENCE.md#runtime-readiness): фактический граф P14–P21, статический отчёт и protocol для FD/process evidence.
- [Host Admission](REFERENCE.md#host-admission): как собрать физические read-only evidence вне sandbox и воспроизводимо импортировать оценку без запуска системных команд.
- [ADR по каталогам хранения](REFERENCE.md#adr-opla-storage-layout): целевое разделение состояния, VM-дисков и артефактов без автоматической миграции существующих лабораторий.
- [Метрики](REFERENCE.md#metrics-catalog), [XDP](GUIDE.md#user-guide-xdp), [Zabbix](GUIDE.md#zabbix-guide).

### Разработка и поставка

- [Engineering workflow](REFERENCE.md#engineering-workflow), [offline lifecycle](GUIDE.md#offline-lifecycle).
- [Ansible deployment](GUIDE.md#deployment), [релиз](REFERENCE.md#release), [CI/CD](REFERENCE.md#ci-cd-release-practices).
- [CHANGELOG](REFERENCE.md#changelog).

### Как читать документы

Операционные руководства описывают текущий код. Файлы `task-*.md`, датированные
протоколы и старые CHANGELOG entries сохраняют историю конкретных изменений;
их числа тестов и промежуточные ограничения не являются статусом текущего HEAD.
Учебные материалы methodology/fos/portfolio не заменяют руководство установки.

При расхождении документа и кода результат не считается PASS: воспроизведите
проверку, сохраните команду, exit status, scope и source hashes. Новый GIF/SVG
или health сервиса не доказывает работу VM, XDP/IDS или production deployment.

Проверить local links и literal CLI examples без исполнения операций:

```bash
python3 tools/check-documentation.py
```
<!-- /chapter -->

<a name="acceptance"></a>

<!-- chapter docs/acceptance.md -->
## Acceptance

Приёмка последовательно подтверждает host admission, lifecycle/QEMU, dual-NIC,
XDP, Suricata, client coverage, monitoring/evidence и cleanup. Каждый шаг требует
durable receipt и независимого evidence.

`make acceptance-check` остаётся read-only и не является live acceptance.
<!-- /chapter -->

<a name="adr-microservice-architecture"></a>

<!-- chapter docs/adr-microservice-architecture.md -->
## ADR: целевые сервисные границы

Сейчас OPLA — модульный монолит с целевыми сервисными границами; независимый production runtime ещё не заявлен. Границы:

- `opla-control` — единственный владелец состояния операции;
- `opla-host-backend` — host admission и QEMU/lifecycle adapter;
- `opla-guest-agent` — guest configure/health/scenario;
- `opla-evidence` — telemetry/report и immutable evidence;
- `opla-monitoring` — publish в monitoring backend.

Каждый запрос содержит exact `operation_id`, `lab_id`, timestamp и envelope.
`UnixServiceRouter` выбирает allowlisted Unix socket, а `JsonLineServiceWorker`
валидирует envelope до handler. Сервисная декомпозиция не отменяет текущие
ownership и cleanup guards.
<!-- /chapter -->

<a name="adr-opla-storage-layout"></a>

<!-- chapter docs/adr-opla-storage-layout.md -->
## ADR: layout хранения OPLA

Состояние лабораторий, VM-диски и acceptance artifacts должны иметь раздельные
корни и ownership. Миграция существующих лабораторий автоматически не
выполняется; изменение layout требует отдельного receipt и rollback-плана.
<!-- /chapter -->

<a name="adr-trust-gate-b"></a>

<!-- chapter docs/adr-trust-gate-b.md -->
## ADR: Trust Gate B

Gate B допускает импорт только evidence с проверяемой identity и provenance.
Для подписанных артефактов используются Ed25519 ключи; test keys отделены от
production и не дают production trust. Подпись хранится detached, а revoked
(отозванный) или неизвестный ключ означает `NOT TRUSTED`, даже если JSON
синтаксически корректен. Такой артефакт также остаётся `BLOCKED` для дальнейшей
операции и `NOT TESTED` в части доверенной активации.

Решение об активации production trust — **decision pending**. До отдельного
утверждения проверка остаётся offline/read-only и не активирует live deployment.
<!-- /chapter -->

<a name="ci-cd-release-practices"></a>

<!-- chapter docs/ci-cd-release-practices.md -->
## CI/CD и release practices

CI выполняет syntax, unit, documentation и offline acceptance contracts. Live
acceptance должна запускаться отдельным явно авторизованным job с retention
evidence и без неявного cleanup чужих лабораторий.
<!-- /chapter -->

<a name="e2e-test-plan"></a>

<!-- chapter docs/e2e-test-plan.md -->
## E2E test plan

План включает preflight/admission, create/configure/ready, service probes,
bounded scenario, client interval coverage, XDP/Suricata/EVE correlation,
Zabbix/PostgreSQL delivery и ownership-aware cleanup. На каждой границе
сохраняются command, exit status, timestamps, identities и source hashes.

До явного разрешения оператора E2E остаётся `NOT TESTED`. Любой missing,
ambiguous или failed evidence переводит соответствующий критерий в `BLOCKED`;
retry не должен повторять неизвестное destructive действие.
<!-- /chapter -->

<a name="engineering-workflow"></a>

<!-- chapter docs/engineering-workflow.md -->
## Engineering workflow

Изменения должны быть минимальными, проверяемыми офлайн и документированными.
Перед live-действием нужны explicit scope, host admission, rollback и сохранение
evidence. Commit/push и host mutation не входят в автоматическую проверку.
<!-- /chapter -->

<a name="evidence"></a>

<!-- chapter docs/evidence/README.md -->
## Evidence index

Evidence хранит manifest, preflight, host/guest snapshots, reports и hashes.
Verifier принимает только output-local regular files, полные mandatory records и
согласованные SHA-256. Неполный bundle получает `BLOCKED`.
<!-- /chapter -->

<a name="host-admission"></a>

<!-- chapter docs/host-admission.md -->
## Host Admission

Admission собирает только read-only сведения: идентификатор машины, ОС/ISA,
`/dev/kvm`, память, диск, интерфейсы и allowlisted tool metadata. Экспорт
подписывается/проверяется отдельно от исполняемых команд и импортируется как
evidence; импорт не запускает VM и не изменяет сеть.

Обязательные поля и provenance должны быть полными, свежими и привязанными к
machine-id. Неполный отчёт остаётся `NOT TESTED`/`UNKNOWN`, а известная
несовместимость — `BLOCKED`. Наличие файла отчёта не является доказательством
capability или готовности.

Перед P14 оператор должен подтвердить dedicated-host scope и сохранить source
hash, timestamp, collector provenance и независимую проверку machine identity.
<!-- /chapter -->

<a name="integration-readiness-plan"></a>

<!-- chapter docs/integration-readiness-plan.md -->
## Integration readiness plan

P14–P21 проверяются последовательно: host admission, lifecycle/QEMU, dual-NIC,
XDP, Suricata, scenario/client coverage, monitoring/evidence и cleanup.
Каждый критерий требует durable receipt и независимого evidence.

Текущий checkout не содержит live three-VM acceptance. До её выполнения статус
остаётся `NOT TESTED`; недостаток обязательного evidence или failed cleanup —
`BLOCKED`. Offline tests не являются заменой dedicated-host проверки.
<!-- /chapter -->

<a name="integration-runbook"></a>

<!-- chapter docs/integration-runbook.md -->
## Integration runbook

1. Собрать admission и проверить dedicated-host scope.
2. Проверить ownership/locks, затем создать и настроить QEMU-лабораторию.
3. Проверить client, nginx, Suricata, XDP и monitoring evidence по отдельности.
4. Сопоставить timestamps и identities, затем выполнить cleanup и post-cleanup
   inventory.

При timeout, неизвестном exit status или конфликте ownership **do not retry**:
сохраните receipt и переходите к recovery. QEMU и Suricata требуют независимых
проб; client coverage обязательна для вывода о трафике. Cleanup должен быть
явным, подтверждённым и проверенным по host key/ресурсам. `NOT TESTED` и
`BLOCKED` нельзя выдавать за PASS.
<!-- /chapter -->

<a name="lifecycle-call-graph"></a>

<!-- chapter docs/lifecycle-call-graph.md -->
## Граф lifecycle

Поток P14: admission → create → configure → ready → start → probes → durable
receipt. Каждая стадия имеет журнал, owner/resource evidence и bounded timeout;
resume повторяет только незавершённые безопасные проверки и не переигрывает
успешные действия.

При ошибке создание не выбирает «последнюю» лабораторию. Cleanup сначала
останавливает точно подтверждённую лабораторию, затем удаляет только её
owned-ресурсы; ошибка stop запрещает delete. Неопределённое состояние требует
ручного reconciliation и остаётся `BLOCKED`.
<!-- /chapter -->

<a name="live-acceptance-runbook"></a>

<!-- chapter docs/live-acceptance-runbook.md -->
## Live acceptance runbook

Выполняйте только на отдельно допущенном Debian x86_64 host. До запуска
сохраните host admission, commit/source hashes и подтверждение scope.

1. Проверьте `make acceptance-check` и установите Ansible environment.
2. Для полного monitoring-профиля зафиксируйте `OPLA_ZABBIX_USER`,
   `OPLA_ZABBIX_PASSWORD` и `OUTPUT_DIR`. Без credentials activation может
   завершиться `BLOCKED`; это не обходится маркировкой `SKIPPED`.
3. Запустите `bash ci/live/run-live-acceptance.sh` один раз.
4. Сохраните manifest, verification, logs и evidence до cleanup.
5. При любом failed/unknown step не повторяйте destructive действие вслепую;
   сохраните receipt и используйте точный lab ID для recovery.

Ожидаемый результат неполного или неавторизованного запуска — `BLOCKED`, а не
PASS. Этот документ не выполняет и не разрешает host mutation.
<!-- /chapter -->

<a name="metrics-catalog"></a>

<!-- chapter docs/metrics-catalog.md -->
## Каталог метрик

Каталог является производным от `monitoring/catalog.py`: **34 исходных элемента,
15 зависимых скоростей**. Ключи ниже должны совпадать с source catalog и
передаваться с корректной единицей/типом; отсутствие telemetry — unknown, а не
нулевое значение.

### Ключи

`xdp.scan_mode` `xdp.scan_events` `xdp.scan_drop` `scan.enabled` `scan.up`
`scan.active` `scan.alerts` `scan.capture_drops` `scan.evictions` `scan.details`
`ids.enabled` `ids.up` `ids.alerts` `ids.blocked` `ids.parse_errors`
`ids.kernel_drops` `xdp.loaded` `xdp.mode` `xdp.syn` `xdp.pass` `xdp.drop`
`xdp.map_full` `xdp.fragment_drop` `xdp.events` `net.rx_packets` `net.rx_bytes`
`http.available` `http.requests` `http.limited` `http.errors5xx`
`http.parse_errors` `http.up` `http.status` `http.latency`

### Производные скорости

`xdp.scan_events.rate` `xdp.scan_drop.rate` `ids.alerts.rate`
`ids.blocked.rate` `ids.kernel_drops.rate` `xdp.syn.rate` `xdp.pass.rate`
`xdp.drop.rate` `xdp.map_full.rate` `xdp.fragment_drop.rate`
`net.rx_packets.rate` `net.rx_bytes.rate` `http.requests.rate`
`http.limited.rate` `http.errors5xx.rate`
<!-- /chapter -->

<a name="multiarch-support"></a>

<!-- chapter docs/multiarch-support.md -->
## Multi-architecture support

Исходный и проверенный deployment target — Debian x86_64. ARM64 и другие ISA
не заявляются как поддержанные для QEMU/KVM/XDP/guest acceptance без отдельного
плана и evidence. Для ARM64 результат текущего runtime-аудита — `NOT TESTED`,
а несовместимый backend — `BLOCKED`.
<!-- /chapter -->

<a name="platform-backend-architecture"></a>

<!-- chapter docs/platform-backend-architecture.md -->
## Platform backend architecture

Platform backend разделяет read-only fact collection, admission decision и
runtime operation. Факты не являются готовностью: отсутствующий KVM/tool/memory
даёт `BLOCKED`, неизвестный факт — `NOT TESTED`/`UNKNOWN`, а `FEASIBLE` требует
явного scope и provenance.

Текущий backend ориентирован на Debian x86_64 и QEMU/KVM. Другие платформы
остаются экспериментальными до отдельной проверки.
<!-- /chapter -->

<a name="platform-compatibility"></a>

<!-- chapter docs/platform-compatibility.md -->
## Platform compatibility

Основной target — Debian x86_64 на Linux с KVM. В текущем checkout нет
подтверждения live acceptance для macOS, Windows или других host platforms.
macOS и Windows могут использоваться только как control-plane environments при
отдельной проверке; guest runtime capability не следует из этого факта.

Для неподтверждённых комбинаций ОС/ISA результат — `NOT TESTED`, `UNKNOWN` или
`BLOCKED`; `FEASIBLE` означает только статическую/host-admission совместимость.
В частности, no non-Debian live acceptance evidence exists.
<!-- /chapter -->

<a name="release"></a>

<!-- chapter docs/release.md -->
## Release

Публикация требует чистого diff, полного offline test suite, документационного
проверяющего скрипта, source/image hashes и отдельной фиксации live-статуса.
Непроверенные runtime-компоненты нельзя обозначать как production-ready.
<!-- /chapter -->

<a name="run-protocol"></a>

<!-- chapter docs/run-protocol.md -->
## Протокол запуска

Фиксируйте UTC, commit, hashes, lab ID, команды и exit status каждого шага.
Не объединяйте evidence нескольких лабораторий. При missing evidence результат
`BLOCKED`, при отсутствии live execution — `NOT TESTED`.
<!-- /chapter -->

<a name="runtime-readiness"></a>

<!-- chapter docs/runtime-readiness.md -->
## Runtime readiness

Граф P14–P21: admission → create → ready → activate → scenario → monitoring →
recovery → cleanup. Статические контракты PASS не заменяют runtime evidence;
текущий checkout без dedicated-host прогона имеет статус `NOT TESTED`.
<!-- /chapter -->

<a name="security-model"></a>

<!-- chapter docs/security-model.md -->
## Модель безопасности

Management и data сети разделены двумя NIC/bridge; управление не должно идти
через XDP data path. Операции с VM требуют явного lab ID, ownership checks и
durable receipts. Evidence verifier fail-closed: неполный, неоднозначный или
небезопасный bundle получает `BLOCKED`.

Это учебный стенд, а не production DDoS-защита.
<!-- /chapter -->

<a name="service-management-architecture"></a>

<!-- chapter docs/service-management-architecture.md -->
## Архитектура управления сервисами

Сервисные операции разделены на host lifecycle, guest provisioning, monitoring
и evidence. Каждый слой имеет отдельный receipt и не должен скрывать ошибку
нижнего слоя.
<!-- /chapter -->

<a name="task-client-coverage"></a>

<!-- chapter docs/task-client-coverage.md -->
## Client coverage

Эксперимент считается покрытым только при наличии непрерывных client probes,
границ интервала, source/destination identity, timestamps и связанного evidence
от XDP/scan/Suricata. Один успешный point probe не заменяет interval coverage.

Отсутствующий, неполный или неоднозначный client artifact — `BLOCKED` для
вывода об эффективности; он не превращается в нулевые ошибки или PASS.
<!-- /chapter -->

<a name="task-dual-nic-topology"></a>

<!-- chapter docs/task-dual-nic-topology.md -->
## Dual-NIC topology

`ens3` — management path, `ens4` — isolated lab/data path. Гостевые роли имеют
отдельные management и data интерфейсы; management SSH не должен использовать
экспериментальный data-маршрут. nftables допускает только явно описанные
направления, а ресурсы создаются с ownership receipt и удаляются fail-closed.

Это статический контракт. Live bridge/TAP/routes/nft evidence остаётся
`NOT TESTED`, пока не выполнен dedicated-host acceptance.
<!-- /chapter -->

<a name="test-host-spec"></a>

<!-- chapter docs/test-host-spec.md -->
## Спецификация тестового хоста

Документ описывает входные условия, а не доказательство готовности конкретного
хоста. Перед P14 должен быть собран и независимо проверен read-only admission
evidence. Отсутствующие или противоречивые данные имеют статус `BLOCKED` или
`NOT TESTED`.

### Минимум

- Debian x86_64 с доступным символьным устройством `/dev/kvm` и правом текущего
  пользователя открыть его.
- `qemu-system-x86_64`, `qemu-img`, `cloud-localds`, `dnsmasq`, `ip`, `nft`,
  `flock`, `python3` и `systemd-run`.
- Два физических/логических интерфейса: management `ens3` и изолированный lab
  data-интерфейс `ens4` (фактические имена проверяются admission-отчётом).
- `MemAvailable` не менее 5120 MiB `MemAvailable`; at least 5120 MiB `MemAvailable`.
  План запуска выделяет attacker 1024 MiB,
  victim 2048 MiB, client 512 MiB и оставляет 1536 MiB резерва для QEMU и
  хоста.

Роли используют `qemu-system-x86_64`: attacker и client подключаются к data и
management сетям, victim — к ним же с отдельным контролем nftables. DHCP/DNS
для лаборатории обслуживается `dnsmasq`; это не разрешение менять сеть хоста
вне явно созданных ресурсов лаборатории.

### Статусы

`FEASIBLE` означает только соответствие наблюдаемым admission-фактам.
`NOT TESTED` означает отсутствие live acceptance, а `BLOCKED` — недостаток или
противоречие обязательного evidence. Этот документ сам по себе не доказывает
работу QEMU, KVM, XDP, Suricata или Zabbix.
<!-- /chapter -->

<a name="versions"></a>

<!-- chapter docs/versions.md -->
## Версии и воспроизводимость

Снимок версий собирается `bin/versions.sh`. Для acceptance сохраняются commit,
hash образов, версии host/guest и Docker RepoDigests. Mutable image source
принимается только через проверенный SHA-512 pin в `bootstrap.sh`.

Исторические значения без привязки к текущему commit имеют статус `NOT TESTED`.
<!-- /chapter -->

<a name="engineering-templates-acceptance"></a>

<!-- chapter engineering/templates/acceptance.md -->
## Acceptance record

- Task, baseline HEAD/tree digest, implementer and reviewer session IDs:
- Requirement -> check/evidence -> executed/blocked/not tested:
- Exact argv, cwd, start/end, return code, test count, log hash:
- Scope and current-tree review:
- Synthetic fixture limitations and live checks not performed:
- Conflicts, rework and unresolved running actions:
- Tokens/cost/resources: native source or null (never inferred zero):
- Safety-rule change: proposal -> fixed-fixture before/after results -> independent review -> explicit human activation:
<!-- /chapter -->

<a name="engineering-templates-adr"></a>

<!-- chapter engineering/templates/adr.md -->
## Architecture decision

- Problem and relevant requirement:
- Existing code and constraints:
- Decision and smaller alternatives considered:
- Trust, failure, ownership and rollback implications:
- Validation evidence and remaining uncertainties:
- Reviewer, date and baseline fingerprint:
<!-- /chapter -->

<a name="engineering-templates-implementation"></a>

<!-- chapter engineering/templates/implementation.md -->
## Implementation plan

- Cohesive package and observable behavior:
- Files owned by each writer:
- Parallel read-only investigations:
- Sequential dependencies and integration order:
- Dirty-baseline transfer and verification for isolated writers:
- Offline checks, exact commands and expected evidence:
- Interruption/reconciliation rules:
- Risks, blockers and next gate:
<!-- /chapter -->

<a name="engineering-templates-task"></a>

<!-- chapter engineering/templates/task.md -->
## Task contract

- ID, parent/session IDs, implementer identity:
- User requirement and exclusions:
- Baseline HEAD and dirty/untracked content manifest:
- Assigned paths, dependencies and private workspace:
- Existing operations to reuse:
- Observable acceptance criteria and fault cases:
- Offline commands and required evidence:
- Independent reviewer and integrator:
- Live/privileged/network gates requiring separate authorization:
- Recovery: inspect native session and local ledger; unresolved running checks block acceptance.
<!-- /chapter -->

<a name="tools"></a>

<!-- chapter tools/README.md -->
## PDF-сборка OPLA

Генерацию PDF я оставил в составе проекта, чтобы методические материалы можно было пересобирать из Markdown и SVG после каждого исправления. Публичные документы и ключ преподавателя создаются раздельно.

Markdown и SVG — исходники документов. PDF создаются автоматически, их не нужно редактировать вручную.

### Первоначальная подготовка

```bash
make docs-deps
```

Требуются Python 3, `venv`, DejaVu/Liberation fonts. Зависимости закреплены в `tools/requirements-docs.txt`.

### Публичные PDF

```bash
make docs
```

Файлы `OPLA_Lab_Manual.pdf`, `OPLA_Engineering_Report.pdf`, `OPLA_Portfolio.pdf` появятся в `release-artifacts/public/`. **Ключ ответов не создаётся этой командой**. Публичные PDF можно прикладывать к GitHub/GitLab Release либо отправлять отдельно.

### Отдельный ключ преподавателя

```bash
make docs-teacher
```

`OPLA_Teacher_Key.pdf` сохраняется в `~/Documents/OPLA-private/` с ограниченными правами. Этот файл передаётся лично преподавателю; он не является публичным release asset. Путь можно изменить через `DOCS_PRIVATE_DIR`.

`docs/teacher-key.md` также является закрытым материалом. Если он уже отслеживается Git, одного `.gitignore` недостаточно: выполните `git rm --cached docs/teacher-key.md` и проверьте индекс. Старая история при этом остаётся неизменной: **не публикуйте ветки/историю, в которых ключ уже присутствует**, без отдельного решения вопроса с историей.

### Проверка

После экспорта проверьте открытие файлов, оглавление, нумерацию, таблицы и иллюстрации. Формат: A4, основной текст 12 pt, интервал 1,5; листинги и таблицы имеют отдельные стили. `make check` проверяет исходники и тесты, но не заменяет визуальную проверку PDF и испытания стенда.

Скрипты `tools/export-pdf.py` и `tools/export-pdf-gost.py` остаются в Git. Служебный `release-artifacts/` и готовые PDF по умолчанию исключены из Git; для публикации используйте release assets.
<!-- /chapter -->

<a name="xdp"></a>

<!-- chapter xdp/README.md -->
## eBPF/XDP

### Доверенный lifecycle helper

При deploy исходники и сборочные материалы временно передаются в изолированный
per-lab staging-каталог `/tmp/opla-xdp-build-<lab-id>` (его можно явно задать
через `XDP_BUILD_DIR`),
от имени guest-пользователя. Исполняемые runtime-guard.py, fingerprint.py и
collect.py через sudo install передаются в /usr/local/lib/opla/ с владельцем
root и режимом 0755. Load, unload и test не запускают временные копии.
Перед установкой deploy проверяет каждый staging-файл как regular non-symlink
с одной hardlink-ссылкой и без group/world-write; нарушение останавливает
передачу. Это контрактная проверка, а не доказательство live race-freedom.
Перед вызовом helper проверяются root-владелец, отсутствие symlink, единственная
ссылка и отсутствие group/world-write у файла. fingerprint.py импортирует
только root-owned collect.py из этого каталога и блокирует небезопасный файл.
Несоответствие блокирует операцию.
Сценарии Suricata, scan policy, source-map и evidence export используют тот же
root-owned handoff под /usr/local/lib/opla. Перед privileged вызовом они
блокируют отсутствующие и symlinked helper-файлы и не исполняют пользовательские
копии из /tmp.
Фактическая работа этого контроля требует live-прогона на допущенном dedicated
host и в текущем режиме имеет статус NOT TESTED.

В этом модуле я реализовал обработку входящих пакетов средствами eBPF/XDP и ограничение начальных TCP SYN. Описание фиксирует точные условия применения политики, чтобы не распространять выводы на неохваченные протоколы.

Полное описание и команды: [README](GUIDE.md#user-guide-xdp).

`xdp_ddos_protect.c` проверяет Ethernet/VLAN/IPv4/TCP, ограничивает начальные SYN по источнику и поддерживает distinct-port scan policy. Default: SYN 100 за 1 секунду, map 4096 sources. Scan threshold: 8 различных портов за фиксированное окно 60 секунд; block TTL 30 секунд.

`scan-policy.py` задаёт off/observe/block и два trusted IPv4 source. Trusted sources обходят scan policy, но не SYN rate limit. При пересоздании карт режим сбрасывается в off. Политика относится к новым SYN, а не ко всем пакетам источника. Обновление сверяет program ID/tag, список `map_ids`, ID/type каждой pinned map и ABI policy map с root-owned load receipt перед изменением map.

Карты: `syn_windows` (bounded ARRAY state slots with per-slot spin locks), `xdp_policy` (режим + trust), `xdp_stats` (per-CPU u64). Фиксированный слот выбирается по source hash; collision заменяет состояние и обеспечивает bounded eviction без helper-вызовов под lock. Индексы stats: 0 syn, 1 pass, 2 drop, 3 map_full, 4 fragment_drop, 5 xdp_scan_events, 6 xdp_scan_drop. Scan drop входит в общий SYN drop. Повреждённые пакеты могут отбрасываться без увеличения этих SYN-счётчиков.

```bash
make xdp-stats
bash bin/source-map.sh
bash bin/xdp-scan-policy.sh observe
```

Перед загрузкой `fingerprint.py validate-build` сверяет SHA-256 как исходника, так и BPF-объекта с root-owned manifest и объектом, промотированными deploy в `/usr/local/lib/opla`. Receipt остаётся в per-lab staging через `XDP_RECEIPT_DIR`; pathname пользовательского staging не передаётся в `bpftool`. Несовпадение блокирует загрузку. Scan policy сверяет ровно одну запись ABI от `bpftool`, включая типы полей; пустой, неоднозначный или malformed ответ не вызывает update.

Публикация helper-набора выполняется транзакционно: deploy строит полный
замещающий каталог на том же filesystem, fsync-ит файлы и каталоги и делает
`renameat2(RENAME_EXCHANGE)` с `/usr/local/lib/opla`. Если операция недоступна,
deploy завершается с `BLOCKED` до публикации. Старое дерево удаляется только
после обмена. Ошибка fsync родительского каталога после обмена явно сообщает
`COMMITTED_BUT_NOT_DURABLE`, поскольку откат уже опубликованного дерева
небезопасен. Crash-recovery и live race-freedom остаются NOT TESTED без
допущенного стенда.

Loader допускает продолжение только при явном `attached=off` на `ens3`; отсутствующее или неизвестное состояние блокирует операцию. При ошибке attach pins сохраняются для сверки, wildcard-очистки нет. Unloader требует совпадения интерфейсного program ID, pinned program identity и load receipt, проверяет точный список карт и удаляет только известные pins. Неизвестные attachment, receipt или map pins блокируют очистку. Эти проверки и shell syntax покрыты offline-тестами, но они не доказывают поведение ядра.

Guest load, unload и policy update координируются одним root-owned `/run/lock/opla-xdp.lock`; lock удерживается на протяжении операции. Он сериализует только OPLA-команды. Внешний root-процесс, который меняет attachment или bpffs pins без этой блокировки, остаётся гонкой между проверкой и изменением. Поэтому перед live-проверкой требуется одиночный writer и отдельная проверка интерфейса. Unload снимает attachment только при совпадении interface program ID с load receipt и pinned program; карты очищаются только при совпадении receipt, pinned map IDs/types и program `map_ids`. При несовпадении ресурсы сохраняются для ручной сверки.

Новые load receipts используют schema 2 и связывают program ID/tag с `map_ids` и ID/type каждой из трёх ожидаемых карт. Для legacy receipt schema 1, где этой связи ещё нет, policy update и unload требуют заново прочитать pinned program и каждую ожидаемую map, а затем проверить, что live map IDs точно равны `program.map_ids`, program ID/tag совпадают с receipt и attachment ID совпадает с program. Это не переписывает старый receipt. Неполная/противоречивая инвентаризация блокирует действие и сохраняет ресурсы.

Внутри guest команды используют `sudo`; cloud-init выдаёт пользователю `student` полный sudo в гостевой ОС. Это не даёт доступ к host root, но guest root сам по себе не является границей доверия против компрометации `student`. Реальные native/generic attachment, verifier result, программа/maps IDs и detach проверяются только на разрешённом dedicated host. Portable C harness проверяет логику с mock maps/часами. Предельный pps и ускорение относительно netfilter не измерены. Автоматического GC HASH map нет.
<!-- /chapter -->

## Проверки и статус

[![GitLab CI](https://gitlab.com/k3rnel_co0n/opla-security-lab/badges/main/pipeline.svg)](https://gitlab.com/k3rnel_co0n/opla-security-lab/-/pipelines)
[![GitHub Actions](https://github.com/zackshal/opla-security-lab/actions/workflows/check.yml/badge.svg)](https://github.com/zackshal/opla-security-lab/actions/workflows/check.yml)

Бейджи относятся к соответствующим репозиториям. [Версии среды](REFERENCE.md#versions) · [Чек-лист сдачи](COURSE.md#completion-checklist)

### Архивная проверка

Результаты относятся к проверке архива от **31.10.2026**, а не к каждому
последующему commit. Исторический отчёт не входит в public clone.

| Проверка | Результат | Граница подтверждения |
|---|---|---|
| Основной набор | 970 прошли, 16 пропущены | 986 запущено; причины skipped сохранены в локальном протоколе |
| Жизненный цикл | 118 тестов прошли | Подмножество основного набора, не дополнительные 118 |
| C packet harness | PASS | Проверка логики пакетов вне ядра |
| Документы | Проверены ссылки, примеры CLI и сборка PDF | Не подтверждает выполнение команд на стенде |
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
[чек-лист сдачи](COURSE.md#completion-checklist) → [E2E-план](REFERENCE.md#e2e-test-plan) →
[протокол](REFERENCE.md#run-protocol) → [матрица требований ТЗ](COURSE.md#requirements-traceability).

## Технологии и первичные источники

| Слой | Документация |
|---|---|
| Виртуализация и ОС | [QEMU](https://www.qemu.org/docs/master/system/index.html) · [KVM](https://docs.kernel.org/virt/kvm/) · [Debian Cloud](https://cloud.debian.org/images/cloud/) |
| Защита ядра | [Linux BPF](https://docs.kernel.org/bpf/) · [XDP](https://docs.ebpf.io/linux/program-type/BPF_PROG_TYPE_XDP/) · [libbpf](https://github.com/libbpf/libbpf) |
| IDS и HTTP | [Suricata 7.0](https://docs.suricata.io/en/suricata-7.0.10/) · [nginx limit_req](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) |
| Мониторинг | [Zabbix 7.0](https://www.zabbix.com/documentation/7.0/en/manual) · [API](https://www.zabbix.com/documentation/7.0/en/manual/api) · [PostgreSQL](https://www.postgresql.org/docs/16/) |
| Управление | [nftables](https://netfilter.org/projects/nftables/) · [OpenSSH](https://www.openssh.com/manual.html) · [systemd](https://www.freedesktop.org/software/systemd/man/latest/) |
| Сборка и поставка | [Docker Compose](https://docs.docker.com/compose/) · [Ansible](https://docs.ansible.com/) · [GitLab CI](https://docs.gitlab.com/ci/) |

[Полный список средств](COURSE.md#software) · [Источники теории](COURSE.md#sources) ·
[Версии и воспроизводимость](REFERENCE.md#versions).

## Помощь и участие

Начните с [диагностики](GUIDE.md#operations) и [справочника CLI](GUIDE.md#user-guide-commands).
В [GitLab issue](https://gitlab.com/k3rnel_co0n/opla-security-lab/-/issues) приложите
commit, шаги воспроизведения и обезличенный вывод. Секреты и private keys не публикуются.

[CONTRIBUTING](REFERENCE.md#contributing) · [Лицензия проекта](../LICENSE) ·
[Лицензии компонентов](REFERENCE.md#licensing) · [История изменений](REFERENCE.md#changelog).
