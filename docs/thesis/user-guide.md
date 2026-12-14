# Руководство пользователя

```bash
make start
make dashboard
make health
make evidence
make export
make report
```

Если dashboard сообщает `BLOCKED`, проверяется владелец SSH-туннеля и
идентичность приложений. Для обновления deployment package оператор запускает
ровно команду, напечатанную `make deploy-runtime`.

## Демонстрация

```bash
make acceptance PROFILE=component
make acceptance PROFILE=existing-runtime
make dashboard
make health
make evidence
make export
make thesis-export
```

Для авторизованной настройки dashboard и проверки истории оператор запускает
`make monitoring-configure`, вводит пароль Zabbix интерактивно и затем проверяет
в Web UI: host `shalashovzk`, Latest data и dashboard `OPLA`. Пароль не
сохраняется в репозитории.

PROBLEM/RECOVERY проверяются только на loopback synthetic receiver. Внешняя
Gmail-доставка остаётся отдельным эксплуатационным критерием и не заменяется
fixture-результатом.

Требования к будущему отдельному data-интерфейсу XDP/Suricata приведены в
[isolated-test-interface.md](isolated-test-interface.md). `ens1` для испытаний
не используется.
