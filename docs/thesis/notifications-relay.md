# SMTP relay и оповещения OPLA

## Архитектурное решение

Изолированная VM не подключается напрямую к Gmail. Предусмотрен loopback-only
relay на физическом Debian 13: `127.0.0.1:2525`. Relay принимает только одну
разрешённую пару отправитель/получатель, подавляет повторный `Message-ID` и
передаёт письмо в Gmail через STARTTLS. Exim4 хоста не изменяется.

Связь VM с relay выполняется отдельным согласованным SSH-forward; сетевой
интерфейс `ens1` и изоляция не меняются.

## Методика

Проверяются владельцы listener, режим файла `config.json` (`0600`), отсутствие
внешнего bind, DNS/TCP 587 из контекста relay, synthetic PROBLEM/RECOVERY,
duplicate suppression, SMTP response и latency. Синтетический локальный
receiver не считается доказательством Gmail-доставки.

## Фактический статус

Relay: `PREPARED / NOT DEPLOYED`.

Gmail из VM: `STOPPED`, ранее зафиксирован DNS failure.

Gmail delivery: `NOT TESTED` через relay.

PROBLEM/RECOVERY через relay: `NOT TESTED`.

Операторская процедура и откат: [`deploy/relay/README.md`](../../deploy/relay/README.md).
