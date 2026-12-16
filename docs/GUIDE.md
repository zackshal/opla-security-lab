# Руководство по стенду

[Главная](../README.md) · [Технический справочник](REFERENCE.md) · [Учебные материалы](COURSE.md)

## Содержание

- [Быстрый старт](#быстрый-старт)
- [Способы развёртывания](#способы-развёртывания)
- [OPLA. Проверка штатного обмена](#three-vm)
- [Руководство оператора](#operator-guide)
- [Temporary Zabbix notification receiver image](#deploy-notifications)
- [Ограниченный SMTP relay OPLA](#deploy-relay)
- [Backup и восстановление](#backup-restore)
- [Данные и удаление](#data-lifecycle)
- [Демонстрации](#demonstrations)
- [Deployment](#deployment)
- [Установка и обновление CLI](#local-system-install)
- [Offline lifecycle](#offline-lifecycle)
- [Диагностика операций](#operations)
- [Ресурсы и обычный пользователь](#resource-and-user-operation)
- [Восстановление прерванного создания](#user-guide-active-creation-recovery)
- [Справочник команд](#user-guide-commands)
- [Виртуальные машины](#user-guide-virtual-machines)
- [XDP и политика сканирования](#user-guide-xdp)
- [Zabbix](#zabbix-guide)
- [Мониторинг](#monitoring)
- [Настройка узла Zabbix](#monitoring-zabbix-zabbix_host_setup)

## Быстрый старт

Целевой профиль встроенного стенда - **Debian 12/13, x86_64, QEMU/KVM**.
Нужны systemd, QEMU/libguestfs, cloud-init tooling, nftables, Python/PyYAML,
Make, OpenSSH, Docker Engine и Compose. Поддержка других ОС и архитектур
не подтверждена; подробности в [матрице платформ](REFERENCE.md#platform-compatibility). Create проверяет минимум
**5 GiB MemAvailable**. Для полного опыта ориентир - 12 GiB RAM и 30 GiB
свободного диска; это запас для планирования, а не измеренный минимум. [Полные требования](REFERENCE.md#test-host-spec) и
[подготовка host-зависимостей](GUIDE.md#deployment).

### Установка и запуск

Команды выполняются **на выделенном или явно допущенном тестовом хосте**.
Create меняет host networking; delete безвозвратно удаляет выбранные VM-диски.
Трафик разрешён только в data network своей лаборатории.

Сначала получите исходники и перейдите в каталог проекта:

```bash
git clone https://gitlab.com/k3rnel_co0n/opla-security-lab.git
cd opla-security-lab
```

Сначала подготовьте зависимости по [инструкции хоста](GUIDE.md#deployment).
`make bootstrap` скачивает базовый образ; эта команда **не устанавливает
зависимости хоста**. Проверьте исходники обычным пользователем:

```bash
python3 -m compileall -q bin tests
make check
python3 tools/check-documentation.py
```

Для этих проверок нужны Python/PyYAML, Bash, Make и C-компилятор. Причины
`skipped` сохраняются в протоколе. После проверки переходите к развёртыванию.

**1. Подготовьте образы трёх ролей.**

```bash
make bootstrap
make images
```

Образ victim содержит Suricata, PyYAML, nginx и BPF toolchain; attacker -
hping3, nmap, arp-scan, yersinia и tcpdump. Готовые проверенные образы
переиспользуются. Для прерванной сборки - [восстановление images](GUIDE.md#user-guide-commands).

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
[Установка и обновление](GUIDE.md#local-system-install). Checkout и `/opt` независимы.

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
[Руководство по Zabbix](GUIDE.md#zabbix-guide).

**5. Выполните конечный сценарий.**

```bash
opla scenario check syn-scan-baseline --lab lab-XXXXXXXX
opla scenario run syn-scan-baseline --lab lab-XXXXXXXX --confirm lab-XXXXXXXX
```

Сохраните каталог результатов, указанный в выводе. Для вывода о доступности на всём
интервале нужна [непрерывная проверка с client](REFERENCE.md#task-client-coverage).
[Пошаговый учебный опыт](COURSE.md#methodology).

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

Для массового удаления используйте [готовый Bash-блок с подтверждением](GUIDE.md#data-lifecycle).
Он останавливается при первой ошибке ownership-проверок. Shared Zabbix, история
БД и role images сохраняются. [Backup и восстановление](GUIDE.md#backup-restore).

## Способы развёртывания

**Полный встроенный стенд - локальный QEMU/KVM attacker/victim/client.**
Ansible может [подготовить QEMU-хост](GUIDE.md#deployment)
или настроить [отдельный Debian 13 security node](GUIDE.md#deployment).
Server profile имеет свой scope; это отдельная конфигурация от учебных трёх VM.
Доступ к удалённому узлу описан для SSH, bastion и уже настроенного VPN.
[Выбор платформы и ограничения](REFERENCE.md#platform-compatibility).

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
вводятся скрыто. [Полная настройка, тест письма и диагностика API](GUIDE.md#monitoring).
Если установленная копия не знает этих действий, сначала
[обновите snapshot](GUIDE.md#local-system-install).

## Частые вопросы

**Можно ли развернуть стенд без QCOW2 из архива?**

Да, recipe предусмотрен: `make bootstrap` скачивает базовый Debian-образ,
`make images` подготавливает три роли. Нужны зависимости, сеть и место на диске.
Текущий `latest` может дать новые пакеты, поэтому сохраняйте фактические hashes
и manifests; повторная сборка не гарантирует побайтового совпадения старых образов.

**Почему `recipients` или `api-token` не распознаётся?**

Установленный `/opt` snapshot старше checkout. Обновите код по
[инструкции установки](GUIDE.md#local-system-install).
Git pull обновляет исходники; пользовательский CLI вызывает свою установленную копию.

**Почему `lab activate` требует trusted installation?**

Привилегированные операции принимают root-owned код и проверяют locks/receipts.
Установите проверенный snapshot. Смена ownership рабочего checkout и отключение
проверок не являются процедурой установки.

**Что делать с оставшимся `.qcow2.part`?**

Проверьте candidate и отсутствие его использования, затем примените
`opla system image-resume --role victim` для нужной роли.
[Подробности восстановления](GUIDE.md#user-guide-commands). Образы работающих VM не перезаписываются.

**Почему график показывает старые числа?**

Проверьте выбранный lab/host и время последнего sample. Нулевая нагрузка и
отсутствие свежих данных - разные состояния. См. [диагностику мониторинга](GUIDE.md#monitoring).

**Выполнено ли ТЗ полностью?**

Учебные материалы подготовлены, offline-проверки выполняются. Для итоговой
приёмки нужны чистый live-прогон, точные manifests версий/лицензий и согласование
преподавателя. [Последовательная проверка шести критериев ТЗ](COURSE.md#requirements-traceability).

<a name="three-vm"></a>

<!-- chapter docs/three-vm.md -->
## OPLA. Проверка штатного обмена

### Состав стенда

Временный сервер и два клиента загружаются под KVM. Сервер получает два запроса от первого клиента и пять от второго. На сервере проверяются события Suricata и счётчики XDP. У виртуальной сети нет внешнего подключения.

### Проверка журналов

В каталоге одного запуска должны находиться manifest.json, 1.log, 2.log и 3.log. Для проверки запустите python3 deploy/three-vm/verify.py с путём к каталогу. Проверка не требует запуска VM.

Идентификаторы загрузки трёх гостей должны различаться. Запись EVE должна относиться к тому же запросу и находиться внутри окна XDP. В конце окна загрузчик подтверждает снятие привязки.

### Сборка

Команда python3 deploy/three-vm/run.py создаёт временные образы, запускает гостей, дожидается выключения и проверяет журналы. Запускайте от обычного пользователя с правом работы с KVM.

Используются Debian x86-64, доступное ядро из /boot, модуль e1000 в формате xz, QEMU, BusyBox, iproute2, Suricata, Clang, компилятор C, libbpf-dev, заголовки Linux, cpio, gzip и Python 3.11 или новее. Диски действующих виртуальных машин не используются.

### Границы проверки

Успех этого опыта подтверждает штатный обмен в заданном интервале. Непрерывность при перезагрузке и эффективность блокировки требуют отдельных измерений.

### Что я проверил на практике

16 декабря 2026 года я дважды собрал стенд из исходников `ce8cbc4`. Для каждого запуска я заново подготовил три загрузочных архива. В двух сериях я получил шесть разных идентификаторов загрузки.

| Наблюдение | Первый запуск | Второй запуск |
|---|---|---|
| Время начала, UTC | 18:32:14 | 18:33:07 |
| Проверка ответа на первом клиенте | 2 из 2 | 2 из 2 |
| Проверка ответа на втором клиенте | 5 из 5 | 5 из 5 |
| HTTP в EVE | 7 | 7 |
| События SID 9001100 | 1 | 1 |
| Начальные пакеты TCP, учтено / пропущено XDP | 7 / 7 | 7 / 7 |
| Снятие привязки XDP | Подтверждено | Подтверждено |
| Код завершения run.py | 0 | 0 |

Я проверил оба каталога с помощью [verify.py](../deploy/three-vm/verify.py). Для меня главным было найти в журнале клиента и в EVE одну и ту же метку запроса. Без этого по одному счётчику XDP я не смог бы определить, какой ресурс получил клиент.

В этих опытах HTTP обслуживал BusyBox. nginx и Zabbix я проверял отдельно на ранее установленной машине. По семи обращениям за запуск нельзя судить о непрерывной доступности или эффективности предотвращения атак. Статус полной приёмки в протоколах остался **BLOCKED**.
<!-- /chapter -->

<a name="operator-guide"></a>

<!-- chapter docs/operator-guide.md -->
## Руководство оператора

Последовательность: `opla lab create`, сохранить напечатанный ID, `lab select`,
`lab ready`, `lab activate`, сценарий, `monitoring stop`, `lab stop`, затем
только при необходимости `lab delete ID --confirm-lab ID`.

Операции stop/delete не выбирают latest неявно. Live-команды выполняются только
на явно допущенном dedicated host.
<!-- /chapter -->

<a name="deploy-notifications"></a>

<!-- chapter deploy/notifications/README.md -->
## Temporary Zabbix notification receiver image

This image is used only for the authorized synthetic PROBLEM/RECOVERY test.
It binds to the network namespace selected by the harness, accepts exactly the
configured message count, writes an anonymized receipt, and exits. It has no
Gmail credentials and no external delivery path.

The verified base-image digest and image SHA-256 are recorded in
`image-manifest.json`. The offline tar and `install-image.sh` perform SHA-256
and 2 GiB free-space checks before loading the image. Installation changes only
the local Docker image store; it does not change interfaces, routes,
capabilities, or persistent services.
<!-- /chapter -->

<a name="deploy-relay"></a>

<!-- chapter deploy/relay/README.md -->
## Ограниченный SMTP relay OPLA

Relay подготовлен, но не развёрнут. Он не изменяет Exim4 и слушает только
`127.0.0.1:2525`; наружный SMTP relay отсутствует. Единственный исходящий
маршрут — Gmail `smtp.gmail.com:587` с STARTTLS. Разрешаются только значения
`sender` и `recipient` из root-owned файла `config.json` (`0600`). App password
не входит в репозиторий, evidence или журналы.

### Согласование и установка

1. Проверить владельцев `127.0.0.1:2525`, отсутствие конфликта с Exim4 и
   доступ DNS/egress к `smtp.gmail.com:587` без изменения firewall.
2. Согласовать локальный SSH reverse-forward из VM к relay. Пример с
   физического хоста: `ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -R 127.0.0.1:2525:127.0.0.1:2525 opla@opla-runtime`.
   VM получает только loopback SMTP endpoint, общий интернет не предоставляется.
3. На физическом хосте выполнить из этого каталога:

   `sudo ./install-relay.sh`

4. Создать `/etc/opla-smtp-relay/config.json` с mode `0600`; пароль вводится
   оператором, не через shell history. Unit передаёт файл через `LoadCredential`.
5. Запустить команду, напечатанную installer-ом, затем проверить
   `ss -Hln 'sport = :2525'` и `systemctl status opla-smtp-relay`.
6. В Zabbix Media type указать relay endpoint `127.0.0.1:2525`, sender/recipient allowlist,
   esc_period `1m`, problem и recovery operations. Проверить через
   `make notifications-test` только после согласованного forward. Затем снять
   `make relay-status`, `make relay-test` и `make notifications-status` в evidence.

### Откат

`sudo systemctl disable --now opla-smtp-relay.service`, затем удалить только
файлы relay из `/usr/local/lib/opla`, `/etc/systemd/system` и его каталогов
данных после сохранения evidence. Exim4, Apache2, PostgreSQL, Greenbone и
сетевые интерфейсы не трогаются.

Текущий статус: `NOT DEPLOYED`; Gmail delivery и PROBLEM/RECOVERY остаются
`NOT TESTED`. Синтетические локальные тесты не заменяют реальную доставку.
<!-- /chapter -->

<a name="backup-restore"></a>

<!-- chapter docs/backup-restore.md -->
## Backup и восстановление

Сохраняйте evidence, manifests, role images и журналы отдельно от рабочих
дисков VM. Восстановление выполняется только для явно выбранной лаборатории и
проверяется повторным `ready`; live recovery time пока `NOT TESTED`.
<!-- /chapter -->

<a name="data-lifecycle"></a>

<!-- chapter docs/data-lifecycle.md -->
## Данные и удаление

Сначала экспортируйте reports/evidence, затем остановите monitoring и lab.
Удаление требует точного подтверждения lab ID; при ошибке stop удаление
отклоняется.

### 9. Удалить все зарегистрированные лаборатории

Массовое удаление не является автоматической операцией acceptance. Получите
список, обработайте каждый ID отдельной ownership-aware командой и остановитесь
при первой ошибке. Не используйте glob, prefix или `latest`.
<!-- /chapter -->

<a name="demonstrations"></a>

<!-- chapter docs/demonstrations.md -->
## Демонстрации

Материалы в `assets/demo/` — сохранённые пользовательские наблюдения, а не
новый live-прогон. Они иллюстрируют counters, HTTP 200/429 и границы сценария;
числа нельзя переносить на другой commit или объявлять доказательством защиты.
<!-- /chapter -->

<a name="deployment"></a>

<!-- chapter docs/deployment.md -->
## Deployment

Подготовка host и guest images выполняется Ansible/скриптами с явными
dependency manifests. QEMU/KVM, Suricata, nginx, Zabbix/PostgreSQL, XDP и
Ansible являются отдельными проверяемыми границами; необязательные модули не
должны скрывать отказ базового lifecycle.

Перед публикацией образа проверяются role package manifest и pinned base-image
SHA-512. На host admission проверяются `qemu-system-x86_64`, `dnsmasq`, `nft`,
`ip`, `python3` и другие allowlisted tools. Отсутствие зависимости —
`BLOCKED`, без частичного live deployment.
<!-- /chapter -->

<a name="local-system-install"></a>

<!-- chapter docs/local-system-install.md -->
## Установка и обновление CLI

Проверенный checkout устанавливается в отдельный root-owned destination через
`bin/opla-system-install.py --install --expected-sha256`. Рабочий checkout и
установленный snapshot не смешиваются.

### Обновление установленного CLI

Соберите новый snapshot, проверьте его hash и установите в новый destination;
после этого повторите read-only проверки. Не отключайте ownership и receipt
guards для обхода ошибки.
<!-- /chapter -->

<a name="offline-lifecycle"></a>

<!-- chapter docs/offline-lifecycle.md -->
## Offline lifecycle

Offline fixtures проверяют CLI, receipts, failure guards и verifier без QEMU,
SSH, сети или sudo. Их PASS означает корректность контракта, но не runtime
готовность физического host.
<!-- /chapter -->

<a name="operations"></a>

<!-- chapter docs/operations.md -->
## Диагностика операций

Сначала проверьте выбранный lab, `lab status`, `lab ready` и журналы lifecycle.
При ошибке stop/delete сохраните receipt и не удаляйте каталог вручную.
Для acceptance используйте `make acceptance-check` и verifier evidence.
<!-- /chapter -->

<a name="resource-and-user-operation"></a>

<!-- chapter docs/resource-and-user-operation.md -->
## Ресурсы и обычный пользователь

Непривилегированный пользователь запускает read-only проверки и CLI; sudo
ограничен привилегированными lifecycle-действиями. Минимум host readiness:
Linux x86_64, KVM, 5 GiB MemAvailable и 30 GiB свободного диска для полного
профиля; фактическая пригодность подтверждается preflight.
<!-- /chapter -->

<a name="user-guide-active-creation-recovery"></a>

<!-- chapter docs/user-guide/active-creation-recovery.md -->
## Восстановление прерванного создания

Не повторяйте create автоматически после timeout или неизвестного результата:
сначала сохраните command evidence, журнал и registry receipt. Проверка
ownership должна быть точной для lab ID и каждого ресурса; отсутствие receipt
или конфликт identity означает `BLOCKED`.

Recovery останавливает только подтверждённые owned-ресурсы, сохраняет
неопределённость и формирует reconciliation evidence. Delete выполняется после
успешного stop и отдельного явного подтверждения.
<!-- /chapter -->

<a name="user-guide-commands"></a>

<!-- chapter docs/user-guide/commands.md -->
## Справочник команд

Основной интерфейс — `bin/opla-cli.py`. Сначала используйте read-only
`system audit`/host admission; создание лаборатории требует явного подтверждения
и проверки ресурсов. Рабочий каталог лаборатории передаётся через `LAB_DIR`, а
не через несуществующий общий `--lab` у подкоманд `ready`, `start` и `stop`.

Примеры форм CLI проверяйте через `opla --help`; live-команды не выполняются в
offline-проверках. Любой non-zero результат, неуверенная ownership-проверка или
неполное evidence имеют статус `BLOCKED`. Для удаления сначала строится plan,
затем применяется только явное подтверждение конкретного lab ID.
<!-- /chapter -->

<a name="user-guide-virtual-machines"></a>

<!-- chapter docs/user-guide/virtual-machines.md -->
## Виртуальные машины

Лаборатория состоит из attacker, victim и client под QEMU/KVM. Management NIC
используется для SSH и evidence, data NIC — для ограниченного эксперимента.
Создание, запуск и удаление выполняются только lifecycle CLI с явным lab ID.

Без live acceptance состояние VM считается `NOT TESTED`.
<!-- /chapter -->

<a name="user-guide-xdp"></a>

<!-- chapter docs/user-guide/xdp.md -->
## XDP и политика сканирования

XDP наблюдает новые IPv4 TCP SYN и имеет режимы `off`, `observe`, `block`.
Переход в block требует подтверждённых доверенных источников и evidence
attachment/program/map identity. `syn_windows` использует bounded LRU map, чтобы
полный state не оставлял новые источники навсегда заблокированными.

Сборка, verifier, attachment, counters, policy update и ownership-aware unload
должны быть проверены отдельно. Исходники и offline tests не доказывают kernel
verifier или live packet effectiveness: до этого статус `NOT TESTED`.
<!-- /chapter -->

<a name="zabbix-guide"></a>

<!-- chapter docs/zabbix-guide.md -->
## Zabbix

Zabbix/PostgreSQL — optional monitoring module полного профиля. По умолчанию
activation его включает; для профиля без monitoring используйте
`OPLA_ENABLE_MONITORING=0 make lab-activate LAB=lab-XXXXXXXX CONFIRM=lab-XXXXXXXX`.
После activation с включённым monitoring
проверьте host, Latest data, items/triggers и сохраните evidence. Отсутствие API
или dashboard runtime подтверждается как `NOT TESTED`, а не как PASS.

Глобальная остановка требует явного подтверждения и затрагивает все лаборатории:
`make monitoring-down CONFIRM_GLOBAL=I_UNDERSTAND_GLOBAL_MONITORING_DOWN`.
<!-- /chapter -->

<a name="monitoring"></a>

<!-- chapter monitoring/README.md -->
## Мониторинг

В подсистеме мониторинга я разделил сбор телеметрии, настройку объектов Zabbix и доставку уведомлений. Состояние источника данных и состояние защитного механизма рассматриваются отдельно.

Полный порядок запуска: [README](GUIDE.md#установка-и-запуск).

Источники: pinned BPF maps, sysfs, nginx JSON log/probe, Suricata EVE и пассивный scan detector. Host bridge получает данные по SSH и отправляет в Zabbix trapper. Пароль API нужен provisioning, а не collector.

`local-bridge.py` работает как периодический systemd collector. Он публикует
`/var/lib/opla-telemetry/status.json` с `PASS`/`FAIL`, временем последнего
успешного снимка и количеством последовательных ошибок. HTTP endpoint задаётся
через `OPLA_HTTP_ENDPOINT` и по умолчанию остаётся `http://127.0.0.1:80/`;
для отдельного nginx listener используется `http://127.0.0.1:8081/`. Endpoint
ограничен loopback HTTP, поэтому отсутствующий или внешний адрес не превращается
в успешную метрику.

Collector адресует victim по его management IP (`state.py` разрешает data
identity в management identity), использует отдельный per-lab `known_hosts` с
`StrictHostKeyChecking=yes` и ограничивает SSH 10 секундами/128 KiB вывода.
Первичное заполнение `known_hosts` сейчас происходит через `accept-new` в SSH
helper стенда: это TOFU-bootstrap, а не независимая проверка fingerprint. Для
настоящей верификации при первом подключении требуется отдельный источник
ожидаемого host key.

`catalog.py` содержит 34 исходных значения и 15 скоростей: всего 49 items. `setup.py` управляет 23 triggers, 5 graphs и dashboard из 5 страниц. Повторная настройка обновляет управляемые объекты; свою панель клонируйте отдельно. Политика Zabbix из `policy.json` не меняет предотвращение в XDP или nginx.

```bash
make monitoring-stop
python3 monitoring/diagnose.py --lab "$LAB_DIR"
make monitoring-start
```

Диагностика и фоновый collector разделяют блокировку. Смотрите свежесть Latest data и дельты counters; скорости требуют свежих отсчётов. `xdp.loaded=1` — boolean одной подключённой программы. Счётчики capture/sysfs не являются полным учётом native XDP DROP.

Изменения состояния отправляются через ограниченный outbox
`~/.local/state/opla/monitoring/runtime/<LAB_ID>/pending-events.json`. Он переживает рестарт
collector и очищается после полного успешного Zabbix ACK. Provisioning receipt,
журнал и outbox хранятся вне каталога программы, поэтому работают с защищённой
установкой в `/opt/opla`. Секрет Compose хранится в
`~/.config/opla/monitoring.env` с режимом `0600`. Если БД уже существует, но
файл секрета отсутствует, `monitoring up` автоматически переносит доступный
legacy `monitoring/.env`; системная установка также переносит его в config
пользователя и исключает `.env` из root-owned snapshot. Если старого файла нет,
запуск останавливается и просит восстановить пароль из защищённой копии. Новый
пароль для прежнего volume не генерируется, а существующий пользовательский
секрет не перезаписывается.

Доставка имеет
семантику at-least-once: сбой между ACK и очисткой может повторить событие.
Очередь ограничена 1000 событий и 1 MiB; при переполнении старые события не
выбрасываются, collector пишет ошибку и требует устранить backlog. Журнал и
outbox — локальные данные пользователя; сохраняйте их вместе с evidence и не
считайте одиночный лог доказательством живой доставки.

SQL в `sql/` читает БД. Runtime, `.env` и локальные секреты не публикуются. Web/receiver слушают localhost 8080/10051; PostgreSQL port наружу не опубликован. Не удаляйте Docker volume ради исправления графика.

Почтовые уведомления: `alert_delivery.py` и `alerts_service.py`. Однократная
настройка `alert_delivery.py configure` принимает Gmail sender, Zabbix API token,
Gmail app password и список от 1 до 20 адресов-получателей через запятую.
Получатели могут быть на любом почтовом сервисе; Gmail используется как SMTP
отправитель, доставка идёт через локальный Tor SOCKS5. Секреты хранятся в
`~/.config/opla/alerts.json` с режимом `0600`.
Изменить список позже можно командой `alert_delivery.py recipients`; она
сохраняет остальные secrets и требует перезапустить пользовательскую службу
через `alerts_service.py install`, чтобы применить новый список. Заменить
Zabbix API token можно командой `alert_delivery.py api-token`: она проверит
доступ к выбранному lab host, problems и events до сохранения; затем службу
нужно перезапустить через `alerts_service.py install`.

Сборщик следует за пользовательским выбором `opla lab select lab-...` и
автоматически адресует host `opla-<LAB_ID>` в локальном Zabbix. При смене
выбранного стенда он переключает цель без перезапуска и использует отдельную
очередь/cursor в `~/.local/state/opla-alerts/labs/<LAB_ID>/`. Очереди прежних
стендов сохраняются; события не переносятся между lab. `configure-mail.py` —
альтернативный provisioning штатного Zabbix media type; не включайте оба пути
одновременно без намеренного дублирования.


### Пошаговая настройка уведомлений


Почта — отдельная опциональная интеграция поверх событий Zabbix. При первом
подключении пользователь сам задаёт от одного до двадцати адресов-получателей.
Один сохранённый Gmail app password используется только как SMTP-учётная запись
отправителя; получать письма можно на адреса любых почтовых провайдеров.
Конфигурация находится в `~/.config/opla/alerts.json`, очереди и cursors
разделены по стендам в `~/.local/state/opla-alerts/labs/<LAB_ID>/`, служба
systemd пользователя называется `opla-alerts.service`.

Проверить сохранённое состояние без вывода секретов:

```bash
systemctl --user is-active opla-alerts.service
python3 /opt/opla/monitoring/alert_delivery.py status
stat -c '%a %n' "$HOME/.config/opla/alerts.json"
```

Интеграция отправляет почту через локальный Tor SOCKS5 `127.0.0.1:9050`.
Сборщик автоматически читает выбранный `opla lab select lab-...` и обращается к
Zabbix host `opla-<полный-ID-стенда>`. При переключении выбора он переключает
Zabbix-цель и очередь этого стенда; перезапускать службу не требуется. События
и курсоры сохраняются отдельно для каждого стенда и продолжат обработку, когда
он будет выбран снова. Уже начатая SMTP-отправка может завершиться после
переключения выбора. Существующая legacy-очередь будет переиспользована только
если её старый host точно совпадает с выбранным стендом. Удаление стенда не удаляет почтовую конфигурацию,
очереди и не отключает службу. Для работы нужны Zabbix API token, Gmail app
password и запущенный локальный Tor SOCKS endpoint; секреты хранятся в
пользовательском файле с режимом `0600`.

Первичная настройка на установленной копии (только если `alerts.json` ещё нет):

```bash
python3 /opt/opla/monitoring/alert_delivery.py configure
python3 /opt/opla/monitoring/alert_delivery.py test
python3 /opt/opla/monitoring/alerts_service.py install
```

Сначала выберите существующий стенд командой `opla lab select lab-...`.
`configure` запросит Gmail sender, список адресов через запятую, Zabbix API
token и Gmail app password. Проверит, что локальный Zabbix содержит host
выбранного стенда. Дальше служба сама следует за выбором lab. Команда `test`
отправляет настоящее тестовое письмо получателям. Если `alerts.json` уже есть,
`configure` откажется перезаписывать его: сохраните файл и очередь, если хотите
переходить на новую установку, и не копируйте секреты в репозиторий. Старые
конфигурации с фиксированным `host` продолжают работать, когда lab не выбран;
при наличии выбора выбранная лаборатория имеет приоритет. Старый общий queue
файл сохраняется; если его сохранённый host совпадает с выбранным lab, OPLA
продолжит использовать эту очередь, иначе оставит её без изменений и создаст
отдельную очередь выбранного стенда.

#### После создания API token в Zabbix

В Zabbix 7.0 API token создаётся в разделе **User settings → API tokens**;
в зависимости от роли управление также доступно через **Users → API tokens**.
Значение token показывается только при создании — сразу сохраните его в
менеджер секретов. Token наследует права назначенного пользователя: для OPLA
нужны доступ к host выбранной лаборатории и чтение событий/problems через API.
Смотрите [официальную документацию Zabbix по User settings и API tokens](https://www.zabbix.com/documentation/7.0/en/manual/web_interface/user_profile)
и [справочник Zabbix API](https://www.zabbix.com/documentation/7.0/en/manual/api).

Затем:

1. Выберите lab, чей host уже создан в Zabbix:

   ```bash
   opla lab select lab-XXXXXXXX
   ```

2. Если `~/.config/opla/alerts.json` **ещё не существует**, запустите первичную
   настройку. Вставьте token только в скрытый интерактивный prompt:

   ```bash
   python3 /opt/opla/monitoring/alert_delivery.py configure
   ```

   Введите Gmail sender, адреса получателей через запятую, API token и Gmail
   app password. Не вставляйте token в командную строку, issue или Git.

3. Если `alerts.json` **уже существует**, не запускайте `configure`: он намеренно
   не перезаписывает секреты. Для изменения только получателей используйте
   `recipients`, затем переустановите/перезапустите службу:

   ```bash
   python3 /opt/opla/monitoring/alert_delivery.py recipients
   python3 /opt/opla/monitoring/alerts_service.py install
   ```

   Эта команда сохраняет текущие API/SMTP secrets.

   Если нужно заменить сохранённый API token, сначала выберите правильный lab,
   затем запустите отдельное действие. Оно проверит token на API версии 7.0,
   доступ к выбранному host, problems и events и только затем сохранит его:

   ```bash
   python3 /opt/opla/monitoring/alert_delivery.py api-token
   python3 /opt/opla/monitoring/alerts_service.py install
   ```

   Token запрашивается скрыто; не вставляйте его в shell history.

4. Для настоящего тестового письма worker не должен уже держать очередь:

   ```bash
   systemctl --user stop opla-alerts.service
   python3 /opt/opla/monitoring/alert_delivery.py test
   python3 /opt/opla/monitoring/alerts_service.py install
   ```

   Успех `test` показывает принятие SMTP-сервером, но не подтверждает появление
   письма во входящих. После установки проверьте выбранную цель через
   `python3 /opt/opla/monitoring/alert_delivery.py status` и журнал через
   `journalctl --user -u opla-alerts.service -n 50 --no-pager`.

Если CLI в `/opt/opla` сообщает, что `recipients` — недопустимое действие,
там стоит старая копия проекта. Git checkout сам не обновляет root-owned
установку; используйте [процедуру обновления в новый snapshot](GUIDE.md#local-system-install).

Команда ручной проверки `alert_delivery.py test` отправляет реальное тестовое
письмо заданным получателям; запускайте её только когда это ожидаемо. Статус SMTP
`accepted` означает, что SMTP сервер принял сообщение, а не подтверждение его
появления во входящих.

Чтобы позже заменить список адресов, выполните интерактивную команду. Она
атомарно обновит только список, сохранив API token и SMTP secret:

```bash
python3 /opt/opla/monitoring/alert_delivery.py recipients
python3 /opt/opla/monitoring/alerts_service.py install
```

Введите полный новый список через запятую. Повторный `install` перезапустит
работающую пользовательскую службу, чтобы она загрузила обновлённые адреса.

В проекте есть также альтернативный путь через штатный Zabbix email media type
(`monitoring/configure-mail.py`). Не включайте оба пути одновременно, если не
нужны дублирующие письма. Удаление lab не отзывает Gmail app password или
Zabbix API token; отзывайте их отдельно, если интеграция больше не нужна.
<!-- /chapter -->

<a name="monitoring-zabbix-zabbix_host_setup"></a>

<!-- chapter monitoring/zabbix/zabbix_host_setup.md -->
## Настройка узла Zabbix

Все управляемые объекты создаются через API. Ручное дублирование не требуется. См. [README мониторинга](GUIDE.md#monitoring).
<!-- /chapter -->
