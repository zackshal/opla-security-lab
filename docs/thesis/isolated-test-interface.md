# Требования к отдельному испытательному интерфейсу

Эксплуатационная проверка XDP/Suricata не выполняется на `ens1` и не меняет
сетевую изоляцию. Для отдельного допуска требуется:

| Требование | Критерий |
|---|---|
| Владелец | интерфейс принадлежит только `opla-runtime` и явно согласован оператором |
| Назначение | отдельный data-path, не management/SSH и не default route |
| Идентичность | имя, MAC, namespace, bridge и адрес зафиксированы в before receipt |
| XDP | verifier/load/attach выполняются только на этом интерфейсе; digest объекта фиксируется |
| Suricata | `suricata -T` и benign PCAP выполняются offline либо на том же data-path |
| Безопасность | нет маршрута к внешним целям, нет атакующих сценариев, rollback обязателен |
| Evidence | before/after link state, counters, EVE, timestamps и SHA-256 |

Текущий статус: `NOT AVAILABLE`. В VM подтверждён только `ens1`; `ens3`
отсутствует. Интерфейс самостоятельно не создаётся и не назначается.

## Безопасные критерии

XDP: build → verifier → attach receipt → bounded benign fixture → detach.
Suricata: config test → сохранённый benign PCAP → EVE JSON parse/hash.
Наличие EVE alert не трактуется как доказательство блокировки трафика.
