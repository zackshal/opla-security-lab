# Соответствие техническому заданию ОПЛКА

## Актуализация operator acceptance 2026-12-13

Последний операторский запуск `make ci-offline` завершился с exit 0:
1068 тестов, 0 skips; service process runtime — 28/28 PASS. Documentation
checker сообщил 74 Markdown-файла, 294 локальных ссылки, 29 CLI-примеров и
0 ошибок. Более ранние значения сохраняются только в исторических отчётах.

| Требование | Реализация | Offline-проверка | Live-проверка | Доказательство | Раздел отчёта |
|---|---|---|---|---|---|
| CLI, lifecycle и evidence contracts | `bin/`, lifecycle verifier, tests | PASS: `make ci-offline`, 1068/0; service runtime 28/28 | BLOCKED: functional guest components absent | текущий операторский вывод; `docs/evidence/` | offline verification / lifecycle |
| XDP build/load/policy/fingerprint | `xdp/`, trusted handoff и receipts | PASS: включено в 1068 тестов; shell/Python syntax PASS | LIVE OBSERVED inventory, functional verifier/attach NOT TESTED | `tests/test_xdp_staging_security.py`, `docs/evidence/live-observed-manifest-20261213.json` | XDP/security limitations |
| Архитектура и документация | C4/ADR, deployment docs | PASS: 0 broken local links | NOT TESTED: production deployment | `tools/check-documentation.py` output | architecture |
| Изоляция VM/data network | dual-NIC contracts, lifecycle guards | PARTIAL: static/fault-case contracts | BLOCKED: QEMU/KVM, bridge/TAP/nft/routes | `docs/task-dual-nic-topology.md`, acceptance tests | platform/live acceptance |
| Suricata/nginx/Zabbix integrations | service contracts and monitoring code | PARTIAL: mocks/contracts only | NOT TESTED: real IDS/HTTP/Zabbix runtime | `docs/practical-work-registry.md` | integrations |
| Исходное ТЗ и паспорт | source materials absent | BLOCKED: cannot revalidate wording/hash | BLOCKED | `BLOCKERS.md` | requirements limitations |

## Детализированная матрица текущего scope

### Backup & Restore LIVE acceptance — закрыто

Финальные operator bundles подтверждают full-disk QCOW2 backup, integrity и
compare, read-only inspection, restore boot/isolation, PostgreSQL restore на
17/restorecheck:55432, 3 таблицы и 15 записей с совпадением row counts, HTTP
200/10703 bytes, остановку кластера и graceful shutdown. SHA256: cold backup
12/12, console logs 2/2, final evidence 4/4. Полное сравнение значений строк и
восстановление исходных ACL/owners не проверялись; это направление закрыто с
этими ограничениями.

| Требование | Реализация | Offline-проверка | Live-проверка | Доказательство | Раздел отчёта |
|---|---|---|---|---|---|
| Допуск dedicated host и границы сети | host-admission/preflight contracts, `LIVE_SCOPE.json` declaration | PASS/fixture; отсутствие допуска корректно блокирует | BLOCKED: нет владельца, scope и rollback approval | `BLOCKERS.md`, live handoff | basis and limitations |
| Bootstrap и подготовка образов | `Makefile`, `images/`, Ansible recipes | PARTIAL: source/contract tests; downloads не выполнялись | NOT TESTED: APT/image build | `docs/deployment.md`, CI definitions | tested object / required live inputs |
| Установка snapshot и CLI | `bin/opla-system-install.py`, installer contracts | PASS: installer/security tests | NOT TESTED: clean host install | installer tests and manifests | offline contracts |
| Create/ready/activate lifecycle | `bin/opla-lab-orchestrator.py`, lifecycle adapters | PASS: 118 lifecycle tests; 31 platform/readiness tests | BLOCKED: QEMU/KVM and guest runtime absent | current command output | offline contracts / lifecycle |
| Scenario, client continuity и HTTP evidence | scenario runner, client probe, evidence verifier | PASS: synthetic fixtures and lifecycle artifact tests | NOT TESTED: real client, nginx and traffic | `docs/practical-work-registry.md` | integrations / limitations |

The offline scenario simulator writes reports to
`~/.local/state/opla-scenarios` by default. In CI or a read-only home, set
`OPLA_SCENARIO_REPORT_DIR` to an explicit writable directory. This changes
only report placement; it does not enable VM, network, eBPF or Suricata
actions.
| Recovery и controlled cleanup | cleanup coordinator, receipts, locks | PASS: fault-injection and cleanup tests | NOT TESTED: interrupted VM/service recovery | lifecycle acceptance evidence | lifecycle / limitations |
| XDP build/load/policy/fingerprint | `xdp/` trusted handoff and receipts | PASS: XDP tests, shell/Python syntax | NOT TESTED: clang BPF, verifier, attach, crash/race | `offline-session-2026-12-10-xdp-atomic.json` | XDP/security limitations |
| Suricata/nginx/Zabbix runtime | monitoring and service contracts | PARTIAL: mocked/contract coverage only | NOT TESTED: real services/API/dashboard | `docs/practical-work-registry.md` | integrations |
| Evidence integrity and provenance | manifests, hashes, bounded readers, fingerprint checks | PASS for structural checks; provenance limitation remains | NOT TESTED: independent archive signing/transfer | evidence manifests; `BLOCKERS.md` | analysis/conclusion |
| Reproducibility and exact versions | `docs/versions.md`, CI and image manifests | PARTIAL: no clean rebuild or external package resolution | NOT TESTED: clean host, RepoDigests, APT versions | versions docs; blocker on floating inputs | required live inputs |
| Open-source licensing | license files and software inventory | PARTIAL: inventory exists; exact built dependency set not confirmed | NOT TESTED: package/license audit on target host | `docs/software.md`, `docs/versions.md` | materials required |
| Five local practical works | `docs/practical-work-registry.md`, FOS/methodology | PARTIAL: offline contracts and source mapping | NOT TESTED: measured experiments | practical-work registry | practical work reports |
| Final report package and acceptance | Markdown/DOCX/PDF exporters, template | PASS: exporter regression; PDF visual/teacher review absent | BLOCKED: original assignment/passport and live evidence absent | `release-artifacts/`, report template | materials required for later submission |

Историческая редакция этой карты ссылается на «Техническое задание на
разработку задания ОПЛКА», PDF из 6 страниц, и приводит SHA-256
`9ca3dd2589a2934904dcb1cd65ef9edf5734672f8882e42d4fae0a05d9a39b55`.
Оригинальный PDF в текущем checkout отсутствует, поэтому хэш и точные формулировки
нельзя независимо перепроверить здесь. Таблицы ниже сохраняют ранее
зафиксированную сверку от 30.10.2026 и не являются новой проверкой исходного ТЗ
или актом приёмки. При получении оригинала нужно сверить каждый пункт и
обновить эту карту.

## 1 Структура учебного комплекта

| Пункт ТЗ | Материал | Проверка/статус |
|---|---|---|
| 1.1–1.2 Цель, тема, завершённое учебное задание | [Методичка](methodology.md), раздел 1 | Тема сформулирована; согласование с преподавателем и апробация требуют его записи. |
| 2.1 Титульный лист | PDF exporter, титульная страница | Собирается отдельно от README. |
| 2.2 Аннотация | Методичка, раздел 1 | Цель, задачи, предпосылки, границы опыта. |
| 2.3, 3.1 Теория | Методичка, раздел 2 | SYN flood, scan, XDP, IDS/IPS, наблюдение и восстановление; две схемы. |
| 2.4, 3.2 Программные средства | [Software](software.md), [versions](versions.md) | Есть роли/лицензии/источники/установка; точные manifests всех текущих сборок ещё нужны. |
| 2.5, 3.3 Порядок работы | Методичка, разделы 4–5 | Действие, команды и ожидаемый результат; типовые ошибки в разделе 8. |
| 2.6 Отчёт | [Шаблон](report-template.md), методичка, раздел 6 | Шаблон и evidence каждого опыта; фактический итоговый отчёт ещё не выполнен. |
| 2.7, 3.4 ФОС | [ФОС](fos.md) | Пять практических заданий, включая базовое, параметры, анализ и творческое; пятнадцать вопросов теста. |
| 2.8 Контрольные вопросы | ФОС, раздел 2 | Двенадцать вопросов; ключ и рубрика отдельно у преподавателя. |
| 2.9 Приложения | Методичка, раздел 9 | Конфигурации, исходники, tests, recipes; реальные PCAP/VM образы передаются отдельно с hashes. |
| 4 Linux и свободный гипервизор | QEMU/KVM и Debian | Исторические наблюдения есть; чистая повторная апробация текущего дерева NOT TESTED. |
| 4 Изоляция | [Dual NIC](task-dual-nic-topology.md), host policy и lifecycle guards | Offline-проверки; фактические bridge/TAP/nft/routes и изоляционный опыт требуют отдельного хоста. |
| 4 Версионирование | Role hashes/manifests, Git commit, [versions](versions.md) | Нужен единый manifest фактического чистого прогона, включая Docker RepoDigests. |
| 5 Оформление | tools/export-pdf-gost.py | A4, основной текст/таблицы/listings 12 pt, leading 18, поля 30/15/20/20 мм; подписи и номера; окончательная визуальная проверка преподавателем. |

## 2 Что требуется для окончательной приёмки

1. Записать согласование темы и допустимого диапазона учебной сети.
2. Проверить лицензии точных пакетов и зависимостей, особенно дополнительных
   инструментов attacker, включая версию Nmap. До этого критерий «все средства
   open-source» не помечается PASS. Gmail факультативен и не нужен обязательной работе.
3. На отдельно разрешённом чистом хосте выполнить установку зависимостей,
   bootstrap, images, установку snapshot, create, ready, activate, scenario,
   IDS marker, client coverage, Zabbix evidence, восстановление и удаление.
4. Записать команды, версии, source/image hashes, UTC, exit statuses, независимые
   observations и скриншоты. Каждый отсутствующий шаг — NOT TESTED, ошибка —
   FAILED/BLOCKED; результаты нескольких lab не объединять.
5. Оформить итоговый отчёт, отдельный ключ, проверить подписи рисунков,
   таблиц и листингов, читаемость PDF и требования кафедры к ГОСТ 7.32.

Для создания/удаления VM, запуска контейнеров, изменения host networking и
живой почтовой отправки нужно явное разрешение на отдельный тестовый хост.
Текущий Debian-хост разработчика для этой приёмки не используется.

## 3 Навигация

- [README и быстрый старт](../README.md), [оператор](operator-guide.md).
- [Установка/обновление](local-system-install.md), [Ansible/удалённый профиль](deployment.md).
- [Почта и API token](../README.md#после-создания-api-token-в-zabbix), [метрики](metrics-catalog.md).
- [Удаление и данные](data-lifecycle.md), [приёмка](acceptance.md), [протокол](run-protocol.md).

## 4 Сборка документов

```bash
make docs
make docs-teacher DOCS_PRIVATE_DIR=/tmp/opla-teacher
```

Нужны уже установленные локальные reportlab/Pillow из tools/requirements-docs.txt.
`make docs-deps` требует отдельного сетевого доступа. Публичный PDF экспортируется
в release-artifacts/public/OPLA_Lab_Manual.pdf. Локальный docs/teacher-key.md
исключён из Git и system snapshot; его нужно передать преподавателю отдельно
или восстановить из приватного backup перед сборкой ключа. Проверяйте отсутствие
ключа в распространяемом архиве. Старые PDF/DOCX в каталоге docs являются
историческими файлами и не заменяют свежий экспорт этой редакции.

## 5 Последовательная проверка критериев приёмки

Повторная сверка 30.10.2026 выполнена по шести критериям раздела 6 исходного
PDF, а не по оформлению README. Статус «подготовлено» подтверждает наличие
материалов; PASS полной приёмки может выставить только преподаватель после
проверки фактических результатов.

| Критерий раздела 6 ТЗ | Что проверено в репозитории | Что осталось |
|---|---|---|
| 1. Все средства open-source, лицензии подтверждены | software.md, LICENSING.md, открытый QEMU/KVM; внешняя почта факультативна | **НЕ ЗАКРЫТ:** copyright точных сборок/зависимостей и проверка применимости лицензии установленной версии Nmap. |
| 2. Полное воспроизведение на чистой системе | bootstrap/images, trusted install, create/ready/activate, конечный scenario, recovery и delete описаны | **NOT TESTED:** единый чистый live-прогон текущего commit на выделенном допущенном хосте. |
| 3. Теория: содержание, объём и оригинальность | TCP SYN/scan, XDP/verifier, IDS/IPS, HTTP, наблюдаемость; две схемы и первичные источники | **ПОДГОТОВЛЕНО:** проверка технического изложения и оригинальности преподавателем ещё нужна; числовой минимум объёма в PDF ТЗ не задан. |
| 4. Три блока ФОС, ≥8 вопросов теста и отдельный ключ | 5 практических заданий, 12 вопросов самопроверки, 15 тестовых вопросов с четырьмя вариантами; 15 ответов и рубрика в отдельном приватном ключе | **ПОДГОТОВЛЕНО:** передать ключ преподавателю отдельно. Из чистого public clone приватный ключ не восстанавливается автоматически. |
| 5. Изоляция стенда | Две /29, отдельный management NIC, scoped nft policy, ownership/host-key/lifecycle guards и offline fault cases | **NOT TESTED LIVE:** сохранить bridge/TAP/routes/nft evidence и изоляционный опыт для конкретного запуска. |
| 6. Оформление и приложения | PDF exporter: A4, 12 pt/18 pt leading, моноширинные команды, подписи/номера; исходники правил, конфигураций и тестов приложены | **ЧАСТИЧНО:** окончательная визуальная проверка; реальные PCAP, образы и полный manifest чистого опыта передаются отдельно с hashes. |

GIF и карточки README строятся из сохранённых пользовательских наблюдений.
Их редакционное оформление не является новым экспериментом. Метрики текущего
каталога Zabbix проверяются по коду отдельно от исторических чисел.

Машиночитаемые локальные audit-записи не входят в публичный набор документов.
Исторические offline-проверки не изменяют незакрытые live-критерии таблицы выше.
