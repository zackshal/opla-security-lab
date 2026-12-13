# Реестр практических работ текущей редакции

Этот реестр составлен по локальному ФОС и методическим указаниям. Оригинальные
задания и паспорт проекта отсутствуют, поэтому номера и формулировки ниже не
выдаются за независимо проверенные требования ТЗ.

| ID локального ФОС | Содержание локального задания | Реализация/исходники | Offline evidence | Статус |
|---|---|---|---|---|
| PW-01 | Базовый стенд, изоляция, HTTP, XDP pass/drop | lifecycle, XDP, client/evidence pipeline | `make ci-offline`; live runtime absent | PARTIAL / NOT TESTED |
| PW-02 | Сравнение THRESHOLD=100 и 200 | XDP threshold parameters, packet harness | packet harness and unit contracts | PARTIAL; live measurement absent |
| PW-03 | Остановка и восстановление сборщика | monitoring bridge, stale-data/evidence contracts | monitoring and lifecycle tests | PARTIAL; live recovery absent |
| PW-04 | Ограничение только TCP-порта 80 | XDP parser/policy extension point, packet tests | source and packet contracts | NOT TESTED as a new experiment |
| PW-05 | HTTP keepalive, limit_req, 200/429 | nginx/HTTP scenario and client evidence | scenario/report unit contracts | PARTIAL; live HTTP absent |

## Общий комплект доказательств

- [offline verification report](report-offline-verification-2026-12-08.md);
- [DOCX report](../release-artifacts/offline/OPLA_Offline_Verification_2026-12-10.docx);
- [PDF report](../release-artifacts/offline/OPLA_Offline_Verification_2026-12-10.pdf);
- [offline evidence manifest](evidence/offline-session-2026-12-08.json);
- [методические указания](methodology.md) и [ФОС](fos.md);
- [матрица требований](requirements-traceability.md).

Для перевода отдельной работы в `PASS` необходимы оригинальное задание,
фактические входные данные, воспроизводимый запуск, evidence с provenance,
независимое ревью и отчёт именно по соответствующему заданию. Наличие unit или
mock-тестов не заменяет live acceptance.
