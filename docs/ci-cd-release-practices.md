# CI/CD и release practices

По данным GitLab API [pipeline 3012859225](https://gitlab.com/k3rnel_co0n/opla-security-lab/-/pipelines/3012859225)
для `main` на `e4f2f7d` завершился со статусом failed. Задание configuration
прошло, portable завершилось с script_failure, bpf-build и delivery пропущены.
API журнала portable вернул HTTP 401. Причину ошибки по статусу установить нельзя.
Этот запуск предшествует добавлению semester-package.

CI выполняет syntax, unit, documentation и offline acceptance contracts. Live
acceptance должна запускаться отдельным явно авторизованным job с retention
evidence и без неявного cleanup чужих лабораторий.

## Практическая работа с GitLab

1. В GitLab откройте pipeline проверяемой ревизии и сопоставьте SHA с исходниками.
   Сохраните URL pipeline, SHA и журнал каждого задания. Локальный запуск
   команды из YAML подтверждает только её выполнение в локальной среде.
2. Проверьте результаты `portable`, `configuration` и `bpf-build`.
   Из артефактов `delivery` сохраните архив BPF и контрольную сумму.
3. Скачайте артефакты `semester-package`. Из каталога `release-artifacts`
   выполните `sha256sum -c semester.sha256`. Внутри архива поле
   `source_commit` файла `MANIFEST.json` должно совпасть с SHA pipeline.
   Экспорт проверяет состав и байты файлов до замены предыдущего архива.
   Исторические результаты имеют собственную дату и область применимости.
4. Для `live_acceptance` требуется защищённая основная ветка, выделенный
   runner и согласованный полигон. Для зачёта сохраните verification.json,
   manifest.json и полный набор первичных данных одного реального прогона.
   Для `deploy-staging` сохраните отдельную запись о развёртывании, если
   его проведение предусмотрено заданием и разрешено владельцем среды.

Проверка архива и прохождение pipeline без ручных заданий не подтверждают
эксплуатационную приёмку или факт развёртывания.
