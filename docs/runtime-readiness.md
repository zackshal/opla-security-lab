# Runtime readiness

Граф P14–P21: admission → create → ready → activate → scenario → monitoring →
recovery → cleanup. Статические контракты PASS не заменяют runtime evidence.
Оператор подтвердил работающий `opla-runtime` (`qemu:///system`, `virbr78`,
`192.168.78.10/24`, `ens1`), проверку ED25519 host key и интерактивный SSH.
ICMP не отвечает, но административный SSH работает. Это OPERATOR VERIFIED для
доступности гостя, но не полный LIVE manifest. Component provisioning,
isolation, backup/recovery и full acceptance остаются `NOT TESTED`/`BLOCKED`.
Гостевой inventory показывает Debian 13 base/partial runtime без bpftool,
clang, nginx, Suricata, Zabbix и OPLA units.
