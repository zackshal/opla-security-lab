# План отдельного runtime-стенда OPLA

Статус: план, не разрешение на запуск.

## Выбранная гостевая ОС

Для штатной проверки OPLA нужна Debian 12/13 x86_64 с Linux kernel, поддерживающим
требуемые eBPF/XDP операции и инструментами `clang`, `bpftool`, `ip`, `nft`, SSH,
Docker/Compose и Python/PyYAML согласно preflight. Kali, Windows DC01/Win7/Win10
и BWA не выбираются: они не подтверждают целевой OPLA guest contract.

На текущем этапе подходящая VM не выбрана: в `Сгущенка` Debian-образ отсутствует,
а `csu-pilot`/`csu-test` подключены к `debian-lab-mgmt`, имеют неизвестные guest
OS/role и не должны изменяться до чтения XML/seed/snapshot на host.

## Ресурсы и отдельный overlay

После подтверждения базового Debian-образа:

1. сохранить исходный диск неизменным;
2. создать отдельный qcow2 overlay в согласованном каталоге с backing file,
   проверить `qemu-img info --backing-chain` и SHA-256 исходника;
3. использовать минимум 2 vCPU и 4 GiB RAM для одного bounded OPLA guest;
   полноценный attacker/victim/client сценарий требует планировать не менее
   3 VM и около 12 GiB RAM суммарно, с host headroom;
4. подключить ровно одну выбранную NIC к заранее проверенной изолированной сети,
   без Wi-Fi, домашнего bridge и NAT наружу;
5. использовать VNC только на `127.0.0.1` или консоль libvirt.

## Последовательность штатных проверок

1. Host admission: Debian/x86_64, `/dev/kvm`, libvirt, RAM/disk, required tools.
2. Domain/XML audit: exact VM, disk backing chain, one NIC, isolated network,
   snapshot and rollback receipt.
3. Guest readiness: OS/kernel/version, SSH, clocks, package/tool versions.
4. OPLA offline preflight on the selected guest and source fingerprint.
5. Only after separate approval: create/ready/activate of the explicitly assigned
   lab; no external targets and one writer for XDP lifecycle.
6. Baseline evidence: XDP/IDS/HTTP/monitoring snapshots before scenario.
7. Bounded scenario from the project, client continuity and post-scenario snapshots.
8. Recovery: stop/start through OPLA lifecycle, re-check readiness and counters.
9. Cleanup or snapshot restore; verify no extra interfaces, routes or processes.

## Criteria and recovery

Success requires every mandatory step, matching lab ID, non-empty evidence,
hash manifest, correct XDP program/map identity, client samples and clean stop.
Any preflight, identity, network isolation, evidence or rollback failure is
`BLOCKED`/`FAILED`; do not continue to traffic or BPF attach. Recovery is the
pre-run snapshot restore or discard of the named overlay only, followed by a
read-only libvirt/domain/network inventory.
