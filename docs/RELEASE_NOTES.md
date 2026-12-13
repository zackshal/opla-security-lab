# OPLA Security Lab — release notes

## Статус выпуска

Текущая ветка подготовлена к проверке staged changes и последующему commit.
Push и публикация не выполнялись.

Операторский baseline:

- основной offline suite: **1068 PASS, 0 SKIP**;
- service process runtime: **28/28 PASS**;
- ранее падавший lifecycle test: **PASS**;
- moved-adapter repository-root regression: **PASS**;
- YAML syntax: **14 файлов PASS**;
- документация: **74 Markdown, 294 local links, 29 CLI examples, 0 ошибок**;
- demonstration catalog: **20 модулей**;
- `git diff --check`: **PASS**.

## Архитектура и модули

Проект сохраняет изолированную QEMU/KVM-лабораторию с Debian 12/13,
management/data separation, CLI lifecycle, eBPF/XDP policy, Suricata, nginx,
Zabbix, PostgreSQL, telemetry, correlation, reporting, evidence и backup
contracts. Детальная карта модулей находится в
[docs/demonstrations.md](demonstrations.md), а критерии приёмки — в
[MODULE_ACCEPTANCE_MATRIX.md](MODULE_ACCEPTANCE_MATRIX.md).

Telemetry имеет два deployment contexts:

- `monitoring/bridge.py` — host-side collector через `monitoring/manage.sh` и
  management SSH;
- `monitoring/local-bridge.py` — dedicated-node collector через
  `ansible/templates/opla-telemetry.service.j2`.

Они не запускаются одновременно для одного lab. Текущий `ens1` подтверждён как
management/SSH interface и не считается data interface автоматически.

## Исправления и демонстрации

- adapter fixture создаётся во временном owner-controlled каталоге с mode
  `0600`; production ownership validation не ослаблена;
- добавлены проверки для umask `002` и `022` и перемещённого fixture root;
- README содержит таблицу всех 20 демонстрационных модулей;
- `assets/demo/services/` содержит фактический CLI/process transcript с
  synthetic evidence;
- offline, synthetic, operator-verified и live-not-tested результаты разделены
  в отчётах.

## Ограничения

`LIVE_SCOPE.json` остаётся `approved: false`. FULL LIVE PASS не присваивается.
Остаются отдельные operator-owned проверки: provisioning гостевых компонентов,
XDP verifier/attach, Suricata/nginx/Zabbix runtime, management/data isolation,
backup/restore существующего PostgreSQL (`db_customers`, cluster
`online,recovery`) и независимый runtime evidence review. VM, PostgreSQL,
Apache2, сеть и системные разрешения не изменялись.

## Рекомендуемый commit

`release: prepare OPLA demonstration and operator-verified acceptance`

Перед commit оператор должен проверить staged file list и исключить secrets,
private keys, персональные данные, caches, temporary runtime output,
host-specific manifests и duplicate Agent Kit archives.
