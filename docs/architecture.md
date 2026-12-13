# Архитектура OPLA Security Lab

## Доверенная граница XDP lifecycle

При deploy временный staging-каталог используется только для передачи
материалов. runtime-guard.py через sudo install продвигается в
/usr/local/lib/opla/runtime-guard.py с владельцем root. Unload выполняет guard
только из этого пути и fail-closed проверяет владельца, режимы, symlink и число
ссылок каталога и файла. До privileged install deploy также проверяет staging
источники на regular-file, non-symlink, single-link и non-writable свойства.
Это статический и контрактный контроль; race-free live-передача требует
отдельной проверки на стенде. Фактические
права, SSH и guest runtime остаются NOT TESTED без разрешённого dedicated host.

## Назначение и границы

OPLA Security Lab — CLI-управляемый лабораторный комплекс для изучения
обнаружения и ограничения сетевых воздействий средствами eBPF/XDP, Suricata
и прикладного HTTP-сервиса. Основная тема исследования — XDP; остальные
компоненты дают дополнительные сигналы и позволяют измерять доступность
сервиса. Комплекс не заявляется как промышленная DDoS-защита.

Текущий продукт — модульное приложение с локальным Linux/QEMU backend,
сценариями, гостевыми конфигурациями и обработкой evidence. Границы сервисов
в коде и Unix-сокетный протокол существуют, но развёрнутые независимые
production-сервисы не заявлены. Подробности целевых границ — в
[ADR сервисной архитектуры](adr-microservice-architecture.md).

Уровень доказательности: структура и связи сверены с текущим исходным деревом;
запуск QEMU/KVM, ядра, гостевых систем и мониторинга не подтверждён. Полная
приёмка текущего commit остаётся `NOT TESTED`.

## C4 Level 1 — контекст системы

```mermaid
flowchart LR
  Operator[Оператор лаборатории]
  Teacher[Преподаватель / проверяющий]
  OPLA((OPLA Security Lab))
  Host[Linux host<br/>Debian 12/13 x86_64 profile]
  Repo[Debian cloud image<br/>and package repositories]
  External[Внешняя сеть хоста<br/>не является целью сценариев]
  Operator -->|CLI: lifecycle, scenario, report| OPLA
  OPLA -->|read-only admission; guarded lifecycle| Host
  OPLA -->|bootstrap / image preparation| Repo
  OPLA -->|report and evidence bundle| Teacher
  Host -.->|host isolation boundary| External
```

Хостовый профиль и гостевые образы — разные платформенные решения. Текущий
встроенный backend ориентирован на Debian 12/13, Linux и x86_64; role images
создаются как Debian 12, а dedicated-node deployment contract рассчитан на
Debian 13. Установка части зависимостей использует APT,
но наличие APT в другом дистрибутиве не означает его поддержку.

## Канонические deployment-решения

Для dedicated security node канонической последовательностью считаются
`ansible/preflight.yml`, затем `ansible/site.yml` на Debian 13 с явно заданным
`opla_interface`, проверенным BPF-объектом и мониторинговым Compose-профилем.
`bootstrap.sh`, `bin/prepare-image.sh` и роль Debian 12 создают входной role
image; они не являются способом переустановки текущей Debian 13 VM.
`ansible/playbooks/*` и `bin/opla-automation.sh` относятся к отдельному
host-runtime/QEMU lifecycle и не подменяют dedicated-node deployment.

Telemetry имеет два явных deployment modes. Ansible-шаблон
`opla-telemetry.service.j2` запускает guest-local `monitoring/local-bridge.py`,
который читает локальные XDP-данные. Host-side/CLI режим запускает
`monitoring/bridge.py` через `monitoring/manage.sh`; он получает SSH-снимок по
management path, использует bounded outbox и передаёт Zabbix records. Тесты
`tests/test_monitoring.py` относятся ко второму режиму. Оба режима не должны
одновременно собирать один lab.

Текущий операторский runtime — одноинтерфейсный guest `ens1` в management
сети `192.168.78.0/24`; это не data-интерфейс и не доказательство целевой
трёхролевой топологии.
В общей лабораторной архитектуре management/data interfaces остаются
разделёнными, обычно через `ens3`/`ens4`; конкретные имена интерфейсов должны
передаваться конфигурацией, а не приниматься по историческому умолчанию.

## C4 Level 2 — контейнеры C4

```mermaid
flowchart TB
  User[Оператор]
  CLI[OPLA CLI / Make targets]
  Core[Control and lifecycle modules<br/>bin/]
  Scenario[Scenario and report pipeline<br/>scenarios/ + bin/]
  Evidence[Evidence readers, verifier, bundles<br/>security/evidence + ci/live]
  XDP[eBPF/XDP program and tools<br/>xdp/]
  Guests[Three QEMU guests<br/>attacker / victim / client]
  IDS[Suricata and nginx<br/>inside victim guest]
  Monitor[Zabbix + PostgreSQL<br/>Docker Compose, optional profile]
  State[(Lab state, receipts,<br/>images and evidence files)]
  User --> CLI --> Core
  Core -->|create/start/stop/configure| Guests
  Core --> State
  Scenario -->|bounded experiment| Guests
  Guests --> XDP
  Guests --> IDS
  XDP -->|counters and status| Evidence
  IDS -->|EVE / service observations| Evidence
  Guests -->|independent client samples| Evidence
  Core --> Scenario
  Evidence --> State
  Evidence -.->|publish when enabled| Monitor
```

В C4 «контейнер» означает крупную исполняемую часть или хранилище, а не
обязательно OCI/Docker контейнер. Docker Compose относится к опциональному
мониторинговому стеку. Управление локальными VM выполняется QEMU/KVM; Ansible
имеет отдельный Debian acceptance/provisioning профиль и не заменяет локальный
backend.

## C4 Level 3 — управляющая подсистема

```mermaid
flowchart LR
  CLI[bin/opla-cli.py]
  Dispatch[Make / guarded launchers]
  Admission[Platform and host admission]
  Lifecycle[Create, ready, configure,<br/>start, stop, recovery, delete]
  Registry[Lab identity and resource receipts]
  Backend[QEMU, QMP, SSH adapters]
  Scenario[Scenario validation and execution]
  Evidence[Evidence parsing, hashing,<br/>verification and reports]
  CLI --> Dispatch --> Admission
  Dispatch --> Lifecycle
  Lifecycle --> Registry
  Lifecycle --> Backend
  Dispatch --> Scenario --> Backend
  Backend --> Evidence
  Scenario --> Evidence
  Evidence --> Registry
```

Диаграмма показывает логические обязанности, а не утверждает, что всё
выполняется в одном процессе: конкретные команды запускают отдельные Python,
Bash и C процессы. Основные контракты: `bin/opla-cli.py`,
`bin/opla-platform.py`, `bin/lab-lifecycle.py`, `bin/opla-registry.py`,
`bin/opla-scenario.py`, `bin/opla-experiment-bundle.py`.

## Развёртывание и сети

```mermaid
flowchart TB
  subgraph Host[Linux host: local QEMU/KVM backend]
    CLI[CLI / lifecycle]
    subgraph Lab[Одна лаборатория]
      Attacker[Attacker VM]
      Victim[Victim VM<br/>XDP / Suricata / nginx]
      Client[Client VM<br/>независимые HTTP probes]
      Mgmt[(Management bridge / subnet)]
      Data[(Data bridge / subnet)]
      Attacker --- Mgmt
      Victim --- Mgmt
      Client --- Mgmt
      Attacker --- Data
      Victim --- Data
      Client --- Data
    end
    CLI -->|SSH/QMP lifecycle via management path| Mgmt
    Bridge[Host-side monitoring bridge / SSH collector]
    Zabbix[Zabbix trapper/API<br/>127.0.0.1:10051 / 127.0.0.1:8080]
    Bridge -->|SSH collector| Victim
    Bridge -->|localhost publish| Zabbix
  end
  Internet[Внешние цели запрещены сценарием]
  Data -.->|не маршрутизировать наружу| Internet
```

Двойные NIC и разделение management/data предусмотрены кодом создания и
проверяются статическими и контрактными тестами. Эта схема не доказывает
реальное отсутствие маршрута, корректность bridge/TAP или nftables на хосте;
для этого нужны runtime evidence на допущенном Linux-хосте.

## Обработка пакета и evidence

На входящем data-интерфейсе XDP разбирает ограниченный набор IPv4/TCP пакетов,
обновляет bounded map state и возвращает действие ядру. `XDP_DROP` прекращает
обработку пакета; `XDP_PASS` передаёт его дальше в сетевой стек и сервис. Точный
режим Suricata зависит от профиля; IDS-наблюдение само по себе не является
блокировкой.

```mermaid
flowchart LR
  Traffic[Экспериментальный трафик] --> NIC[Data NIC]
  NIC --> XDP{eBPF/XDP policy}
  XDP -->|DROP| Drop[Пакет отброшен]
  XDP -->|PASS| Stack[Linux network stack]
  Stack --> IDS[Suricata observation / configured IPS path]
  Stack --> Nginx[nginx service]
  Client[Independent client] -->|HTTP probes| Nginx
  XDP --> Counters[XDP maps / counters]
  IDS --> Events[EVE events]
  Nginx --> HTTP[HTTP outcomes]
  Client --> Samples[Timed client samples]
  Counters --> Bundle[Identity-bound evidence bundle]
  Events --> Bundle
  HTTP --> Bundle
  Samples --> Bundle
  Bundle --> Verify{Evidence verifier}
  Verify -->|complete and consistent| Pass[PASS]
  Verify -->|missing / invalid / ambiguous| Blocked[BLOCKED]
```

## Платформы и качество

## AS-IS и TO-BE deployment views

AS-IS: host/libvirt and `opla-runtime` are observed, with management SSH on
`ens1`, existing Apache2 on TCP/80 and PostgreSQL 17 containing `db_customers`.
Defensive packages and units are not installed; this is not represented as an
operational security stack.

```mermaid
flowchart LR
  Host[HOST / libvirt] --> VM[opla-runtime Debian 13.5]
  VM --> SSH[ens1 management SSH]
  VM --> Apache[Apache2 TCP/80]
  VM --> PG[PostgreSQL 17 / db_customers]
  VM -. pending .-> XDP[XDP]
  VM -. pending .-> IDS[Suricata]
  VM -. pending .-> Nginx[nginx]
  VM -. pending .-> Zabbix[Zabbix/Compose]
  Host -. host context .-> HB[monitoring/bridge.py]
  VM -. guest context .-> LB[monitoring/local-bridge.py]
```

TO-BE is conditional on owner-approved package delivery, a distinct data
interface, explicit TCP/80 ownership and bounded rollback. It must not be read
as evidence that pending components are running.

```mermaid
flowchart TB
  Data[Approved data interface] --> XDP[eBPF/XDP policy]
  Data --> IDS[Suricata EVE]
  Apache[Existing Apache2] -. preserved or explicitly transitioned .-> HTTP[HTTP evidence]
  XDP --> Telemetry[One selected telemetry context]
  IDS --> Telemetry
  Zabbix[Local Zabbix stack] --> Evidence[Hashed evidence manifest]
  Telemetry --> Zabbix
  Backup[Verified backup/restore receipts] --> Evidence
```

## Backup and restore evidence flow

```mermaid
flowchart LR
  Source[Stateful opla-runtime] -->|cold QCOW2 + metadata| Backup[Protected backup store]
  Source -->|logical pg_dump| DBBackup[Database backup receipt]
  Backup -->|working copy only| Restore[Isolated restore VM]
  DBBackup -->|test cluster| Verify[Read-only checks and row counts]
  Restore --> Verify
  Verify --> Manifest[SHA-256 evidence manifest]
  Source -. remains untouched .-> Source
```

The backup/restore acceptance is LIVE VERIFIED from existing receipts; the
diagram does not authorize another restore or imply full row-content/ACL
comparison.

Подробная матрица находится в [совместимости платформ](platform-compatibility.md).
Встроенный host/VM путь рассчитан на Debian 12/13 x86_64 с Linux, systemd,
QEMU/KVM и APT-based provisioning. Ubuntu, Kali и прочие APT-дистрибутивы не
считаются поддержанными без отдельной проверки. Fedora/RHEL, Arch, Alpine,
openSUSE, macOS и Windows не имеют подтверждённого встроенного VM backend.

Автономные проверки подтверждают кодовые контракты, парсеры, переходы состояния,
пакетный harness и документацию в указанном объёме. Они не подтверждают
загрузку eBPF verifier, XDP attachment, межсетевую изоляцию, работу трёх VM,
производительность либо результаты live-эксперимента. Критерии приёмки см. в
[acceptance](acceptance.md) и [матрице требований](requirements-traceability.md).

## Архитектурные решения

- [Сервисные границы и модульный монолит](adr-microservice-architecture.md).
- [Layout состояния и дисков](adr-opla-storage-layout.md).
- [Trust Gate B](adr-trust-gate-b.md).

Для отчёта C4-схемы можно экспортировать из Mermaid в SVG. Фактическую
изоляцию и runtime-поведение следует обозначать `NOT TESTED`, пока нет
соответствующего протокола.
