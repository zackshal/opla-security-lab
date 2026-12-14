# Паспорт найденного учебного стенда

> Этот документ содержит исторический inventory найденного стенда и не является
> текущим паспортом `opla-runtime`. По сообщению оператора от 2026-12-13 текущая
> OPLA VM использует `virbr78`, host `192.168.78.1/24`, guest `192.168.78.10/24`
> и `ens1`; эти сведения требуют timestamped host/guest evidence.

Дата инвентаризации: 2026-12-10. Режим: read-only, без запуска скриптов,
виртуальных машин, сетевых проверок и чтения секретов.

## Раздел A. Что подтверждено конфигурацией и артефактами

| Поле | Факт | Источник | Статус |
|---|---|---|---|
| Гипервизор | QEMU/KVM через libvirt/virsh | `lab/README.md`, `evidence/qemu-host-check.txt` | подтверждено как целевая схема |
| QEMU | `qemu-img 10.0.13` | `evidence/qemu-host-check.txt` | подтверждено |
| Виртуализация CPU | `vmx` обнаружен в исторической проверке | `evidence/qemu-host-check.txt` | историческое |
| Основная сеть | `audit-lab`, bridge `virbr77`, MAC `52:54:00:db:35:ae`, `192.168.77.0/24`, DHCP `.100-.199`, gateway `.1`, без `<forward>` | актуальный `virsh net-dumpxml` пользователя | подтверждено на host |
| BWA | OWASP Broken Web Apps, split-VMDK, около 8 GiB virtual disk | `lab/README.md`, extracted VMDK, runtime evidence | образ найден; текущее состояние неизвестно |
| Kali | Kali Linux 2026.3, amd64 qcow2, 86 GB virtual size | extracted qcow2, `qemu-img info` | образ найден; текущее состояние неизвестно |
| CHR/The Dude | MikroTik RouterOS CHR 7.24.7; historical 1024 MiB | `lab/images/chr`, `evidence/runtime/chr-proof.txt` | отдельный стенд/историческое |
| The Dude network | `dude-lab`, `virbr-dude`, `172.16.16.0/28`, DHCP `.8-.14`, no forwarding | `lab/dude/network.xml`, README | конфигурацией подтверждено |
| Historical access | BWA loopback forwards `127.0.0.1:2222→22`, `:8080→80`, `:8443→443`; documented noVNC `127.0.0.1:6098` | `evidence/runtime/README.md`, access guide | historical/documented only |

## Раздел B. Текущее состояние среды проверки

## Раздел B.1. Актуальный вывод Debian-хоста (предоставлен пользователем)

Проверка выполнена непосредственно на Debian-хосте `daco0n`:

- `/dev/kvm` существует, группа `kvm`, пользователь `k3rnel_co0n` имеет `rw` ACL;
- `libvirtd` active и `virsh -c qemu:///system` работает;
- `audit-lab` active, bridge `virbr77`, forwarding отсутствует;
- DHCP leases сейчас пусты — обе проверенные VM выключены;
- `csu-pilot`: persistent, shut off, 1 vCPU, 1 GiB RAM, disk
  `/var/lib/libvirt/images/cybersage/csu-pilot.qcow2`, seed ISO, одна NIC
  `debian-lab-mgmt`, MAC `52:54:00:b9:4e:fb`;
- `csu-test`: persistent, shut off, 1 vCPU, 1 GiB RAM, disk
  `/var/lib/libvirt/images/cybersage/csu-test.qcow2`, seed ISO, одна NIC
  `debian-lab-mgmt`, MAC `52:54:00:08:f5:46`;
- оба домена не autostart, managed save отсутствует;
- QEMU-процессы отсутствуют.

Назначение `csu-pilot` и `csu-test` по предоставленным `dominfo/domblklist/domiflist`
не установлено: имена, qcow2-пути и сеть известны, но XML ОС, cloud-init seed
содержимое и гостевые версии ещё не просмотрены. Диски принадлежат `nobody:nogroup`,
режим `0600`; чтение их содержимого из Codex запрещено правами.

## Раздел B.2. Ограниченная Codex-среда

Read-only probes в managed-контексте дали:

- `qemu-img` доступен, версия 10.0.13;
- `virsh list --all` не выполнился: libvirt lock/read-only filesystem;
- `/dev/kvm` отсутствует внутри Codex-среды; это не противоречит актуальному host-output;
- `VBoxManage` отсутствует;
- доступные ресурсы хоста на момент проверки: 15 GiB RAM, 8.3 GiB available,
  `/home` 106 GiB free. Это не является допуском к запуску VM;
- текущие домены, leases, MAC, vCPU/RAM, процессы, listening ports и snapshots
  фактически не установлены.

Граница исполнения установлена непосредственно перед инвентаризацией Codex: `id` показал
UID 1000 `k3rnel_co0n`, hostname `daco0n`, PID 1 — `codex-linux-sandbox`;
`/dev/kvm` отсутствует внутри sandbox, netlink закрыт (`Operation not permitted`), а `virsh`
получил ошибку read-only filesystem при создании lock. Следовательно, это не
полноценная host-сессия с доступом к libvirt.

Historical `evidence/runtime/*` содержит успешные отдельные запуски BWA/Kali/CHR,
но это не доказательство текущего состояния. PID-файлы и текстовые протоколы не
заменяют текущий `virsh dominfo/dumpxml`.

## Раздел C. Способ доступа и ограничения

Планируемый доступ — локальная консоль/noVNC, SSH только внутри изолированной
лабораторной сети. Домашняя сеть, Wi-Fi интерфейс хоста, NAT/bridge наружу и
сторонние системы не входят в scope. Host-доступ подтверждён пользователем, но
Codex не может выполнить эти команды непосредственно из-за sandbox; доступный
только следующий шаг — анализ предоставленного вывода и подготовка плана.

Команды для обычного терминала пользователя (только чтение, запуск VM не выполняют):

```bash
id; hostname; uname -a
test -r /dev/kvm && echo KVM_READABLE || echo KVM_UNAVAILABLE
virsh -c qemu:///system list --all
virsh -c qemu:///system net-list --all
for d in $(virsh -c qemu:///system list --all --name); do
  virsh -c qemu:///system dominfo "$d"
  virsh -c qemu:///system dumpxml "$d"
  virsh -c qemu:///system snapshot-list "$d"
done
for n in $(virsh -c qemu:///system net-list --all --name); do
  virsh -c qemu:///system net-dumpxml "$n"
  virsh -c qemu:///system net-dhcp-leases "$n"
done
ip -br link; ip -br addr
ss -lntup
free -h; df -h /home
```

Если системный libvirt требует административной группы, те же команды можно
запустить с `sudo` по одной; `sudo` не следует применять к запуску VM или сетевым
изменениям в рамках текущего поручения.

## Раздел D. Граница отдельного практического стенда

`csu-pilot` и `csu-test` подключены к `debian-lab-mgmt`, а не к `audit-lab`.
`audit-lab`, BWA/Kali/CHR и связанные материалы являются отдельным стендом
практических работ. Они не являются стендом проекта OPLA и не должны использоваться
для вывода о работоспособности OPLA, eBPF/XDP, Suricata, nginx или Zabbix.

## Раздел E. Фактический способ запуска Kali/BWA

Read-only поиск исходников показал:

- `lab/scripts/import-vm.sh` — общий helper, который проверяет `audit-lab` и
  вызывает `virt-install --connect qemu:///system --import` с одной NIC,
  VNC на `127.0.0.1`; его запуск зарегистрировал бы новый libvirt-домен, поэтому
  он не выполнялся;
- `lab/dude/start-lab.sh` и `start-extra-nodes.sh` запускают только CHR и Debian
  nodes напрямую через `qemu-system-x86_64`, с loopback user-forwarding и socket
  сегментом; это не Kali/BWA OPLA runtime;
- для Kali/BWA в найденном каталоге нет отдельного актуального start-script.
  Исторический запуск BWA/Kali описан в `evidence/runtime/README.md` и отчётах,
  но командная строка запуска не принята как текущая конфигурация.

Вывод: `csu-pilot` и `csu-test` нельзя назначить Kali/BWA или OPLA VM только по
именам и путям дисков. Сначала на Debian-хосте нужно read-only получить XML,
описание seed ISO, формат/backing chain qcow2 и snapshots.

## Раздел F. Граница с OPLA

Конкретная VM для OPLA в этих материалах не выбирается. Инвентаризация этого
стенда относится только к отдельным практикам. OPLA требует отдельный
подтверждённый Debian 12/13 x86_64 стенд с собственной ролью, сетью, диском и
rollback-планом; отсутствие такого стенда остаётся отдельной блокировкой проекта.
