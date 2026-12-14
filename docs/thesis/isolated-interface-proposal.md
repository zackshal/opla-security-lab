# Предложение отдельного испытательного интерфейса

Статус: `OPERATOR APPROVAL REQUIRED`; изменения сети не выполнялись.

Предлагается отдельный виртуальный data-интерфейс `opla-test0` внутри
`opla-runtime`, подключённый к выделенному изолированному bridge без default
route и без доступа к management `ens1`. Интерфейс используется только для
XDP/Suricata component acceptance.

## Ресурсы и ограничения

- отдельный bridge/VLAN и один согласованный peer fixture;
- 1 vCPU и до 256 MiB для capture/fixture-процесса;
- IPv4 private /30 без маршрута по умолчанию;
- запрет forwarding/NAT к management и внешним сетям;
- XDP attach только к `opla-test0`, Suricata `af-packet` только к нему;
- before/after `ip -details link`, bridge membership, routes, BPF program/map IDs;
- digest XDP object, Suricata config/rules и EVE receipt.

## Риски и восстановление

Риск — ошибочное назначение management-интерфейса или сохранение bridge после
испытания. До запуска проверяются имя/MAC/namespace и отсутствие default route.
После fixture выполняются detach/stop, удаление только выделенного interface и
bridge, затем сравнивается before/after snapshot. `ens1`, Apache2, PostgreSQL,
Exim4, Greenbone и Zabbix не затрагиваются.

Согласовать нужно: имя интерфейса, bridge/VLAN, /30, владельца VM, допустимый
peer fixture, время окна, rollback operator и evidence location. Без этих
решений live attach не выполняется.
