# Совместимость платформ

## Подтверждённая область реализации

Встроенный host admission и локальный QEMU/KVM lifecycle рассчитаны на Linux,
x86_64 и профили Debian 12/13. Это целевой профиль исходного кода, а не
подтверждение успешного запуска на чистом хосте текущего commit: live acceptance
для этой редакции `NOT TESTED`. Для создания
лаборатории требуются `/dev/kvm`, QEMU, systemd, `ip`, `nft`, dnsmasq,
cloud-init tooling и другие системные утилиты. Их наличие проверяется отдельно
от проверки идентификатора дистрибутива.

Подготовка хоста и гостевых образов использует Debian/APT. Базовый гостевой
образ — Debian 12 amd64; `bin/prepare-image.sh` устанавливает пакеты через
`apt-get` и добавляет Bookworm backports для Suricata. Следовательно, APT —
важная часть provisioning, но не полный критерий совместимости: имеют значение
ядро, systemd, QEMU/KVM, архитектура, имена пакетов, BTF и поддержка XDP.

## Матрица статусов

| Платформа | Что есть в коде | Статус |
|---|---|---|
| Debian 12, x86_64 | Host profile, APT provisioning, QEMU/KVM template, Debian 12 guest image | Целевая; чистый live-run текущего commit не подтверждён |
| Debian 13, x86_64 | Host admission/provisioning profile и live executor allowlist | Целевая; чистый live-run текущего commit не подтверждён |
| Ubuntu, x86_64 | Python control-plane portions may run; no validated built-in host profile | Не поддерживается; не тестировалась |
| Kali, Linux Mint, Astra Linux | APT-подобный пакетный менеджер сам по себе недостаточен | Не поддерживаются; не тестировались |
| Fedora/RHEL/Rocky, Arch, Alpine, openSUSE | Нет соответствующих provisioning profiles | Не поддерживаются |
| Debian ARM64 и другие ISA | Встроенные QEMU-команды и образы ориентированы на amd64/x86_64 | Не поддерживаются |
| macOS / Windows | Некоторые отчётные или управляющие Python-функции могут быть переносимы | Не являются целевыми VM-host платформами; runtime не подтверждён |

«Не поддерживается» в этой таблице означает отсутствие заявленного и
проверенного профиля, а не доказанную невозможность запустить отдельный модуль.
`FEASIBLE` в platform inspection — только оценка доступных фактов и не равна
проверенной совместимости или live acceptance. Известная несовместимость
обязательного backend prerequisite даёт `BLOCKED`; отсутствие данных о
дистрибутиве или runtime остаётся `UNKNOWN`/`NOT TESTED`.

## Источники в коде

- `bin/opla-platform.py`: Debian 12/13, Linux, x86_64, доверенные системные
  утилиты, `/dev/kvm`, память и read-only capability report.
- `bin/opla-host-admission.py`: отдельные требования host admission, включая
  Debian 12/13 и x86_64.
- `bin/create-lab.sh`, `bin/vm-disk.py`: встроенные команды QEMU x86_64/KVM.
- `bootstrap.sh`, `bin/prepare-image.sh`: Debian cloud image и APT-based guest
  package preparation.
- `ansible/platforms/debian-amd64.yml`, `ansible/playbooks/`: профиль
  provisioning; наличие playbook не означает, что он запускался на целевой ОС.

Новые дистрибутивы добавляются отдельным профилем только после проверки
пакетов, системных служб, KVM, сети и гостевого runtime. До этого не следует
обобщать текущую поддержку до «любого APT-based Linux».
