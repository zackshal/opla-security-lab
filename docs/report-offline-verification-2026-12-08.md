# Отчёт о текущей offline-проверке OPLA Security Lab

**Автор:** Шалашов Захар Константинович
**Тема:** «Применение eBPF/XDP для обнаружения и предотвращения сетевых атак»
**Дата проверки:** 10.12.2026
**Режим:** OFFLINE; LIVE-операции не выполнялись.

## 1. Основание и ограничения

Оригинальные PDF технического задания и паспорт проекта отсутствуют в текущем
checkout. Поэтому этот документ фиксирует только проверяемое состояние исходного
кода и производных материалов. Он не заменяет отчёт по отсутствующему заданию и
не подтверждает live-приёмку.

## 2. Проверяемый объект

Проверялась ветка `development/autonomous-offline`, базовая редакция —
`e3a6bee`. Рабочее дерево содержит пользовательские tracked и untracked
изменения; они не откатывались. Проверяемые подсистемы: CLI/lifecycle, XDP,
Suricata/nginx contracts, monitoring/evidence, C4/ADR и offline tests.

## 3. Команды и фактические результаты

| Команда | Результат | Интерпретация |
|---|---:|---|
| `python3 .agent-kit/v2/check.py --repo .` | exit 0 | PASS; structural check, LIVE declaration BLOCKED |
| `make ci-offline` | exit 0 | PASS; 1055 тестов, 14 skips |
| `python3 tools/check-documentation.py` | exit 0 | PASS; 63 Markdown, 188 ссылки, 29 CLI examples, 0 errors |
| `python3 -m unittest tests.test_microservice_architecture_docs tests.test_xdp_staging_security -q` | exit 0 | PASS; 16 тестов |
| `bash -n xdp/deploy.sh` | exit 0 | PASS; shell syntax |
| `python3 bin/opla-acceptance-check.py --check` | exit 2 | BLOCKED; execution_performed=false, live prerequisites absent |
| `git diff --check` | exit 0 | PASS |

Источником числа тестов и skips является фактический вывод `make ci-offline`;
этот документ не воспроизводит результаты, которые не были получены в текущем
проверяемом наборе команд.

## 4. Реализованные offline-контракты

- XDP entrypoints используют root-owned handoff для privileged Python helpers;
  object/source/manifest публикуются complete-tree транзакцией через
  fail-closed `renameat2(RENAME_EXCHANGE)`, а receipt остаётся в per-lab staging.
- `xdp/deploy.sh` отклоняет staging-файлы, являющиеся symlink, hardlink или
  group/world-writable, до установки.
- C4/ADR различают фактический offline service runtime и целевые production
  boundaries.
- Deployment documentation отражает host-side monitoring bridge, SSH collector
  и localhost bindings Zabbix trapper/API.
- Evidence и lifecycle verifier сохраняют fail-closed статусы для неполных или
  неоднозначных данных.

## 5. Матрица соответствия текущей проверке

| Требование текущего offline scope | Реализация | Метод проверки | Evidence | Статус |
|---|---|---|---|---|
| Структура Agent Kit сохранена | `.agent-kit/v2/check.py`, workflow/profile | structural check | command output выше | PASS |
| Регрессии XDP staging покрыты | `tests/test_xdp_staging_security.py` | unittest | 8 XDP/privileged staging tests в targeted run | PASS |
| Архитектура отражает код | `docs/architecture.md`, ADR | architecture tests + link checker | 16 targeted tests, 0 doc errors | PASS |
| Offline lifecycle/evidence contracts | `tests/check.py` и acceptance tests | `make ci-offline` | 1055 tests, 14 skips | PASS |
| Оригинальное ТЗ независимо подтверждено | отсутствует исходный PDF | inventory | `BLOCKERS.md` | BLOCKED |
| Dedicated-host/LIVE acceptance | отсутствует допуск и host evidence | acceptance preflight | exit 2, no execution | BLOCKED |
| Kernel verifier/XDP attach/runtime services | требуют выделенный стенд | live validation | не запускались | NOT TESTED |

## 6. Анализ и вывод

Текущий проект достиг подтверждённого состояния `Offline-ready: PARTIAL`:
статические, контрактные, документационные и offline regression gates проходят.
Это не доказывает корректность live kernel, VM, bridge/TAP/nftables, XDP attach,
Suricata, Zabbix или восстановления на dedicated host.

Остаются ограничения, требующие live-проверки: crash-recovery файловой системы,
гонка с внешним root-writer, kernel verifier, XDP attach и runtime. Они
зафиксированы в `BLOCKERS.md` и не должны быть представлены как проверенные.

## 7. Материалы для последующей сдачи

Для подготовки окончательных отдельных практических отчётов необходимы:

1. оригинальные задания и паспорт проекта;
2. фактические входные данные и идентификатор лаборатории;
3. разрешённый dedicated-host admission;
4. подписанные или хэшированные live evidence;
5. визуальная проверка итогового PDF преподавателем.

До получения этих материалов отдельные практические работы имеют статус
`PARTIAL` или `BLOCKED`, а не `PASS`.

Редактируемая версия этого фактического отчёта экспортируется командой
`python3 tools/export-offline-report-docx.py` в
`release-artifacts/offline/OPLA_Offline_Verification_2026-12-10.docx`.
Это не является подтверждением отсутствующих live-испытаний.

Чёрно-белый PDF этого же источника экспортируется командой
`MPLCONFIGDIR=/tmp/opla-mpl-cache python3 tools/export-offline-report-pdf.py` в
`release-artifacts/offline/OPLA_Offline_Verification_2026-12-10.pdf`.
