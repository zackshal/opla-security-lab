# Средства и лицензии

Состав репозитория: Debian, QEMU/KVM, cloud-init, Python, Bash, nftables,
OpenSSH, eBPF/XDP, Suricata, nginx, Docker Compose, PostgreSQL, Zabbix и
Ansible. Режим `existing-runtime` использует уже существующую VM
`opla-runtime`; offline/component режим не требует запуска VM.

Подтверждено для текущего runtime receipt:

| Компонент | Версия/идентификатор | Область подтверждения |
|---|---|---|
| Guest OS | Debian 13; Linux `6.12.90+deb13.1-amd64` | SSH observation |
| Zabbix | `7.0.19` | API и authenticated dashboard |
| Zabbix host | `shalashovzk`, hostid `10673` | API acceptance |
| Receiver image | ID `sha256:380b709298526737283d2d4072afcea8c75f77fcc4e19d0a13039d34e9765c56` | image manifest receipt |
| XDP | clang/LLVM/BTF object | verifier load/cleanup receipt; attach не принят |
| Suricata | OPLA ruleset, 6 правил | offline `suricata -T` с `rc=0` |

Остальные версии берутся из `bin/versions.sh`, runtime evidence и manifest
конкретного запуска; отсутствие версии в этой таблице не означает её live
подтверждение.

Лицензии проекта и встроенных компонентов перечислены в
[LICENSING.md](../LICENSING.md). Лицензионная проверка полного набора внешних
пакетов остаётся отдельной частью приёмки; наличие этого документа не является
её заменой.
