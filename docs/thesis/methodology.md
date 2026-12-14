# Методика испытаний

1. Проверить API Zabbix через `apiinfo.version`.
2. Проверить nginx marker `OPLA_NGINX_HEALTH=1`.
3. Снять три последовательных telemetry snapshot с интервалом 5 секунд.
4. Сверить timestamps и историю Zabbix; отсутствие прав доступа или истории
   фиксируется как BLOCKED.
5. Проверять Suricata только конфигурацией и сохранённым benign PCAP.
6. Не подключать XDP и Suricata к `ens1` и не запускать атакующие сценарии.
