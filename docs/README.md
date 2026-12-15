# Документация OPLA

Начать с [README](../README.md). Канонический фактический статус текущего
цикла находится в [итоге реализации и приёмки](IMPLEMENTATION_AND_ACCEPTANCE.md).
Для завершения работы используйте
[чек-лист сдачи](completion-checklist.md): что уже готово и какие проверки ещё нужны.

## Учебный комплект по ТЗ

- [Единая лабораторная работа](LAB_ASSIGNMENT.md): тема, теория, стенд,
  воспроизводимые шаги, отчёт, ФОС и фактические ограничения.
- [Семестровая работа](semester-work/README.md): структурированный комплект
  материалов, схемы, результаты, evidence-index и экспорт.
- [Руководство преподавателя](teacher-guide.md): демонстрация, вопросы и проверка результатов.

- [Методические указания](methodology.md): теория, две схемы, подготовка и девять разделов работы.
- [ФОС](fos.md): практические задания, вопросы, тест, ключ и рубрика.
- [Шаблон отчёта](report-template.md), [средства/лицензии](software.md), [версии](versions.md).
- [Реестр практических работ](practical-work-registry.md) и текущие статусы offline/LIVE.
- [Соответствие ТЗ и критерии приёмки](requirements-traceability.md).
- [Матрица модульной приёмки](MODULE_ACCEPTANCE_MATRIX.md) и
  [отчёт демонстрации](DEMONSTRATION_REPORT.md) фиксируют различия
  host-side и guest-local telemetry.

## Профили запуска и структура репозитория

Проект поддерживает два независимых режима:

| Профиль | Назначение | Основные команды |
|---|---|---|
| `offline` / `component` | локальные контракты, fixtures и регрессионные тесты | `make check`, `make acceptance PROFILE=component` |
| `existing-runtime` | управление уже существующей VM `opla-runtime` без создания новой лаборатории | `make start`, `make status`, `make health`, `make dashboard`, `make monitoring-configure`, `make zabbix-acceptance` |

Основные каталоги: `bin/` (CLI, lifecycle, evidence и harness),
`monitoring/` (bridge, collector и Zabbix), `xdp/` (eBPF/XDP),
`security/` (Suricata/nginx), `deploy/` и `ansible/` (deployment), `tests/`,
`docs/` и `release-artifacts/`.

`make semester-export` создаёт
`release-artifacts/opla-semester-work-materials.tar.gz` с manifest и SHA-256.
Секреты, credentials и тяжёлые локальные образы в архив не входят.

Каноническая агентная инфраструктура проекта находится в `.agent-kit/`,
`.agents/` и `.codex/`. Распакованные `agent-kit*` и архивы Agent Kit являются
локальными distribution-копиями и исключены из будущего staging через
`.gitignore`; они не являются отдельной runtime-инфраструктурой проекта.
- Публичный PDF: `make docs`; преподавательская версия: `make docs-teacher`.
- Фактический offline DOCX/PDF: `make docs-offline-report` (не выполняет LIVE-действия).

## Пользователю

1. [Установка и обновление](local-system-install.md): checkout, root-owned code и wrapper.
2. [Руководство оператора](operator-guide.md): create/start/ready/stop, права и статусы.
3. [Справочник команд](user-guide/commands.md) и [VM](user-guide/virtual-machines.md).
4. [Демонстрации](demonstrations.md): реальные recordings и их ограничения.
   [Матрица модулей](MODULE_ACCEPTANCE_MATRIX.md), [runbook демонстрации](DEMONSTRATION_RUNBOOK.md)
   и [текущий отчёт](DEMONSTRATION_REPORT.md) разделяют OFFLINE, SYNTHETIC,
   OPERATOR VERIFIED и LIVE NOT TESTED.
5. [Диагностика](operations.md), [backup/restore](backup-restore.md), [данные и удаление](data-lifecycle.md).

## Архитектура и подтверждение

- Текущий статус и результаты проверок смотрите через `make check`; сохранённые результаты находятся в `docs/evidence/` и `release-artifacts/evidence/`.


- [Архитектура и C4-схемы](architecture.md), [сервисное управление](service-management-architecture.md), [ADR сервисных границ](adr-microservice-architecture.md), [реестр решений ADR для отчёта](adr-project-architecture.md).
- [Ресурсы и обычный пользователь](resource-and-user-operation.md), [модель доверия](security-model.md).
- [Платформы](platform-compatibility.md), [multiarch](multiarch-support.md), [host specification](test-host-spec.md).
- [Evidence index](evidence/README.md), [матрица приёмки](acceptance.md), [протокол](run-protocol.md).
- [Фактический offline-отчёт](report-offline-verification-2026-12-08.md) и
  текущий [semester export](semester-work/README.md) перечислены в реестре
  практических работ. Датированные отчёты сохраняют историю и не заменяют
  текущий acceptance receipt.
- [Runtime readiness](runtime-readiness.md): фактический граф P14–P21, статический отчёт и protocol для FD/process evidence.
- [Host Admission](host-admission.md): как собрать физические read-only evidence вне sandbox и воспроизводимо импортировать оценку без запуска системных команд.
- [LIVE acceptance handoff](live-acceptance-handoff-2026-12-08.md): обязательные входы, stop criteria и границы последующей приёмки.
- [ADR по каталогам хранения](adr-opla-storage-layout.md): целевое разделение состояния, VM-дисков и артефактов без автоматической миграции существующих лабораторий.
- [Метрики](metrics-catalog.md), [XDP](user-guide/xdp.md), [Zabbix](zabbix-guide.md).

## Разработка и поставка

- [Engineering workflow](engineering-workflow.md), [offline lifecycle](offline-lifecycle.md).
- [Ansible deployment](deployment.md), [релиз](release.md), [CI/CD](ci-cd-release-practices.md).
- [CHANGELOG](CHANGELOG.md).

## Как читать документы

Операционные руководства описывают текущий код. Файлы `task-*.md`, датированные
протоколы и старые CHANGELOG entries сохраняют историю конкретных изменений;
их числа тестов и промежуточные ограничения не являются статусом текущего HEAD.
Учебные материалы methodology/fos/portfolio не заменяют руководство установки.

При расхождении документа и кода результат не считается PASS: воспроизведите
проверку, сохраните команду, exit status, scope и source hashes. Новый GIF/SVG
или health сервиса не доказывает работу VM, XDP/IDS или production deployment.

Проверить local links и literal CLI examples без исполнения операций:

```bash
python3 tools/check-documentation.py
```
