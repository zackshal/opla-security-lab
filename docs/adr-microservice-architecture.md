# ADR: целевые сервисные границы

Сейчас OPLA — модульный монолит с целевыми сервисными границами; независимый production runtime ещё не заявлен.
Реализованный offline service runtime
использует `ServiceServer`, `AsyncServiceRouter` и transport worker в
`bin/opla_service_runtime.py`/`bin/opla_service_transport.py`; это не означает,
что каждый компонент уже развёрнут отдельным production-сервисом. Границы:

- `opla-control` — единственный владелец состояния операции;
- `opla-host-backend` — host admission и QEMU/lifecycle adapter;
- `opla-guest-agent` — guest configure/health/scenario;
- `opla-evidence` — telemetry/report и immutable evidence;
- `opla-monitoring` — publish в monitoring backend.

Каждый запрос содержит exact `operation_id`, `lab_id`, timestamp и envelope.
Контракт допускает будущий allowlisted Unix socket через `UnixServiceRouter`
и `JsonLineServiceWorker`;
текущий runtime использует
реальные классы `ServiceServer`/`AsyncServiceRouter` и transport adapter.
Сервисная декомпозиция не отменяет текущие ownership и cleanup guards.
