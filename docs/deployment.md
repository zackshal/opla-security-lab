# Deployment

Подготовка host и guest images выполняется Ansible/скриптами с явными
dependency manifests. QEMU/KVM, Suricata, nginx, Zabbix/PostgreSQL, XDP и
Ansible являются отдельными проверяемыми границами; необязательные модули не
должны скрывать отказ базового lifecycle.

Перед публикацией образа проверяются role package manifest и pinned base-image
SHA-512. На host admission проверяются `qemu-system-x86_64`, `dnsmasq`, `nft`,
`ip`, `python3` и другие allowlisted tools. Отсутствие зависимости —
`BLOCKED`, без частичного live deployment.

## Prerequisites для текущего stateful Debian 13 node

Операторский inventory даёт 24 GiB virtual disk, root ext4 около 7.5 GiB,
5.3 GiB free, 480 MiB swap, 2 vCPU и 4 GiB RAM. Это достаточно для
поэтапной установки базовых OPLA packages при сохранении не менее 2 GiB free
на root после каждой операции, но не является запасом для локальной копии
QCOW2 или полного monitoring stack. Backup должен храниться на host storage,
не на guest root. Host storage также ограничен: около 40 GB available при 92%
usage и около 32 GB available на VM storage filesystem при 97% usage.

Перед provisioning оператор должен получить `qemu-img info --backing-chain`
для `/media/.../opla-runtime.qcow2`, потому что текущий inventory не доказывает
отсутствие backing chain. Allocation size `56754176` bytes не является
backup/restore evidence. Libvirt snapshots отсутствуют.

Новые сведения уточняют layout: QCOW2 capacity 24 GiB, root partition 7.53 GiB,
swap 480 MiB и около 16 GiB unallocated на MBR/DOS disk. Existing extended
partition означает, что root нельзя расширять обычной безопасной процедурой.
Не изменять partition table или backing image автономно. Предпочтительный
вариант — после cold backup и отдельного согласования создать отдельный
filesystem в проверенном свободном logical region для `/var/lib/opla` и
monitoring data; альтернативно использовать отдельный approved virtual disk.
Пока backup не проверен, использовать свободное место только как
наблюдаемое capacity, не как разрешение на repartitioning.

Текущий guest имеет apt candidates, но packages не установлены, apt archive
cache пуст, default route отсутствует. Без отдельного разрешения сетевой route
или proxy не добавлять. Предпочтительный способ доставки — собрать на
подключённом Debian 13 host полный `.deb` bundle с зависимостями, получить
SHA-256/SBOM и передать его по проверенному SSH management path; в guest
установить только из этого bundle и сохранить package manifest. Альтернатива —
отдельно согласованный временный apt proxy, ограниченный management path, с
rollback и удалением proxy configuration после установки.

APT simulation оператора разрешила зависимости: 133 новых packages, 0 upgrades,
0 removals. Это только dependency-resolution evidence; фактическая доставка и
доставка остаётся `NOT TESTED`, установка — `NOT STARTED`.

### Package readiness checkpoint — 2026-12-14

`APT_DEPENDENCY_RESOLUTION=PASS`: simulation завершена как 133 new, 0 upgraded,
0 removed; `iproute2` и `nftables` уже установлены. Реальной установки не было.
Docker Compose не входил в эту симуляцию, а размеры/происхождение Zabbix images
нужно оценить отдельно.

| Объект | Доступно | Безопасный вывод |
|---|---:|---|
| Host root | 34 GiB | достаточно для staging bundle, но сохранять запас и учитывать 32 GiB VM storage |
| Host VM storage | 32 GiB | не использовать для лишней копии QCOW2 без отдельной оценки |
| Guest root | 5.3 GiB | при требовании сохранить 2 GiB свободными доступно около 3.3 GiB для staging/пакетов |
| Guest RAM | 3.5 GiB available | Docker/Zabbix запускать поэтапно; container image footprint не входит в APT simulation |

Точная оценка package download/install size невозможна без `apt-get --print-uris`
или фактического `.deb` manifest. Поэтому 3.3 GiB — верхняя operational envelope,
а не разрешение на установку. Для bundle требуется суммарно проверить download
size, installed size, dependency closure, SHA-256 и SBOM; Zabbix image layers
добавляются отдельным manifest.

Дополнительная operator estimate с Compose: 134 packages, download 239.12 MiB,
installed 1266.36 MiB, combined 1505.48 MiB. При guest root 5.3 GiB это даёт
примерно 3.83 GiB remaining space с archives или 4.06 GiB без archives.
Container image footprint, unpacked database storage, logs и temporary overhead
в эти значения не входят. Минимальный reserve 2 GiB — предлагаемый критерий,
требующий подтверждения владельца.

Wave 3 reconciles the apparent Compose contradiction: the host Docker daemon and
existing containers are active, but the `docker compose` subcommand is unavailable
(exit 1). Existing containers are Greenbone and are not OPLA evidence. The OPLA
Compose file uses mutable tags and has no image digests; before deployment record
pinned OCI digests, compressed/unpacked layer sizes, volume/database/log overhead,
SBOM and SHA-256 receipts. No image pull or container deployment is authorized by
this readiness record.

Минимальные deployment gates: Debian 13 amd64, KVM, 2 vCPU, 4 GiB RAM,
отдельный data interface, не совпадающий с SSH `ens1`, не менее 2 GiB free
после package staging, verified package hashes, external backup checkpoint и
проверяемый rollback. Для Zabbix/Compose при 4 GiB RAM provisioning выполнять
поэтапно и остановить при memory pressure; не объявлять готовность по наличию
APT candidates.

## Канонический порядок для выбранного Debian 13 `opla-runtime` node

1. Выполнить read-only host preflight и проверить checkpoint/rollback.
2. Подтвердить выбранный `opla-runtime`, data-interface contract, BPF object
   digest и Docker Compose. Не создавать дополнительную VM.
3. Использовать `ansible/site.yml` для Debian 13 с явным
   `opla_interface` для выделенного data-интерфейса. Не запускать
   `bin/prepare-image.sh` поверх существующей VM: он создаёт Debian 12 role
   image.
4. До старта nginx определить владельца TCP/80: operator inventory сообщает
   Apache2. Не останавливать Apache автоматически.
5. Проверить PostgreSQL на TCP/5432 и backup ownership. Compose DB публикует
   только Zabbix `10051` и web `8080` на localhost.
   Текущая VM не является пустым или disposable образом: PostgreSQL 17 содержит
   `db_customers`, cluster state — `online,recovery`, каталог данных занимает
   около 156 MiB. Существующие данные и recovery state сохраняются; до любых
   действий требуется подтверждённый backup/restore и назначенный владелец БД.
   Текущий guest не disposable: сохранить PostgreSQL 17, `db_customers`,
   cluster state `online,recovery` и `/var/www` до отдельной backup/restore
   проверки. Владелец системного PostgreSQL не меняется автоматически.
6. После provisioning получить package manifest, unit status, nginx config
   test, Suricata EVE evidence, XDP verifier/attach evidence, monitoring health
   и hashed manifest.

### Defensive dependency readiness

Статический inventory deployment path: Debian 12 `bin/prepare-image.sh` —
только подготовка role-image; Debian 13 `ansible/site.yml` — dedicated-node
runtime. Минимальный dependency set для runtime: `clang`, `llvm`, `libbpf-dev`,
`bpftool`, `iproute2`, `nftables`, `nginx`, `suricata`, Docker Compose и
Zabbix images. Перед доставкой пакетов оператор должен получить полный `.deb`
bundle или approved apt path, проверить SHA256, simulation и свободное место.
Текущий guest package delivery не подтверждён.

Установка не должна занимать TCP/80 без решения владельца Apache2, подключать
Compose к PostgreSQL 5432 или считать `ens1` data interface. Rollback — только
для согласованного runtime: вернуть package/config state, проверить SSH,
Apache2 и PostgreSQL, сохранить partial evidence.

Non-disruptive alternative: keep existing host PostgreSQL, Apache2, Exim4 and
Greenbone untouched and place the OPLA monitoring Compose stack on a separate
approved monitoring host/volume. If in-place deployment is chosen, use a
container-local database volume, localhost-only Zabbix bindings, an explicitly
approved nginx local port, and exactly one telemetry context.

The operator selected the existing verified `opla-runtime` VM as the monitoring
deployment target; the separate-monitoring-host direction is superseded for
this release. See [ADR-001](adr-monitoring-host.md). The guest has 5.3 GiB
free and must retain 2 GiB, leaving a theoretical 3.3 GiB envelope. Image,
volume, database, log and temporary overhead are not measured. Implementation
remains unauthorized pending its
package/OCI provenance, storage, network, ownership and rollback gates.

`ansible/playbooks/preflight.yml` и `ansible/playbooks/provision.yml` относятся
к host lifecycle; `ansible/site.yml` — к dedicated security node. Они не
взаимозаменяемы. В Ansible guest service используется
`monitoring/local-bridge.py`, как указано в `opla-telemetry.service.j2`. В
host-side/CLI режиме используется `monitoring/bridge.py`, как указано в
`monitoring/manage.sh` и покрыто `tests/test_monitoring.py`. Это два
взаимоисключающих deployment modes. Secrets остаются в
`/opt/opla/monitoring/.env`; текущая VM доступна по проверенному SSH, но guest
component provisioning не подтверждён.

## Backup, restore и rollback contract

До любой установки сохранить исходные hashes QCOW2, `qemu-img info` и
backing-chain, PostgreSQL logical backup для `db_customers`, список таблиц,
Apache configuration, `/var/www` и package/service inventory. Для
crash-consistent disk backup использовать либо согласованный cold backup с
остановкой VM, либо проверенный libvirt external snapshot; ни один вариант не
выполнять автоматически.

Backup receipt должен содержать UTC timestamp, source UUID/path label, command,
exit code, size и SHA-256. Restore проверять только на отдельной approved
destination: открыть копию, проверить PostgreSQL tables/row-level smoke query,
Apache configuration and guest boot/service health, затем сравнить hashes.
Источник `opla-runtime`, `db_customers`, recovery state, Apache2 и `/var/www`
не перезаписывать. Rollback после failed provisioning — остановить только
approved runtime, вернуть проверенный overlay/snapshot или исходный package
state, подтвердить SSH/Apache/PostgreSQL и зафиксировать partial evidence. Уже
подтверждённый logical backup `pg_dump -Fc db_customers` с `pg_restore --list`
не заменяет restore drill: host transfer, full QCOW2 backup backing chain и
actual restore подтверждены операторскими receipts; row-content equality и
ACL/ownership restoration остаются отдельными NOT TESTED ограничениями.

Cold-backup receipt подтверждает standalone QCOW2 conversion, `qemu-img check`,
`qemu-img compare` и read-only inspection содержимого. Это не подтверждает boot
восстановленной копии или восстановление базы данных; после перезапуска
исходной VM требуется отдельная health recheck.

Независимый restore boot и read-only inspection прошли, но test cluster не
запустился, поэтому `pg_restore` завершился FAIL: socket PostgreSQL на 55432 не
был создан. Восстановление базы не считается успешным; HTTP test не выполнен,
а `networking.service` в изолированном guest требует отдельной диагностики.

## Functional acceptance contracts

| Component | Required safe evidence | Acceptance condition |
|---|---|---|
| XDP | BPF object SHA-256, `bpftool prog/map` identity, verifier output, before/after counters | object identity matches approved manifest; counters change only under bounded fixture; detach/rollback receipt |
| Suricata | `suricata -T` output, unit status, EVE control fixture and hash | config test PASS, service active, fixture attributed SYNTHETIC, no attack traffic |
| nginx | `nginx -t`, listener ownership, normal local HTTP transcript | config PASS, expected owner/port, normal request PASS; Apache conflict resolved explicitly |
| Zabbix | unit/API health, dashboard export, metric receipt and timestamp | API/dashboard available and one telemetry sample acknowledged |
| Telemetry | collector mode, source snapshot, delivery ACK/outbox state | exactly one selected collector context, bounded delivery and provenance |
| Correlation/report | synthetic event input, correlation output, incident report hash | source and synthetic status retained; report reproducible |
| Backup/evidence | backup/restore receipt, manifest, SHA-256 and command metadata | independent restore/hash verification PASS |
