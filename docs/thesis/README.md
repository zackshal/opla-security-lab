# Материалы практической части ВКР OPLA

Автор: Шалашов Захар.

Материалы основаны на фактических evidence-run. `FULL_LIVE_ACCEPTANCE` не
повышается при отсутствии подтверждённых данных.

## Воспроизведение

```bash
make dashboard
make health
make evidence
make export
make report
```

Zabbix dashboard импортируется через **Dashboards → Import** из
[`monitoring/dashboard-opla-security-lab.json`](../../monitoring/dashboard-opla-security-lab.json).
API tokens и пароли в репозитории не хранятся.

## Состав

- [architecture.md](architecture.md) — контуры OPLA и границы безопасности;
- [methodology.md](methodology.md) — методика безопасных испытаний;
- [results.md](results.md) — фактические результаты и ограничения;
- [user-guide.md](user-guide.md) — пользовательский сценарий;
- [таблица измерений](../../reports/runtime-measurements/measurements.csv);
- [JSON измерений](../../reports/runtime-measurements/measurements.json);
- [график HTTP](../../reports/runtime-measurements/http-latency.svg);
- [evidence bundle](../../release-artifacts/evidence/runs/).
