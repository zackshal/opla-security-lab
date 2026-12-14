# Руководство пользователя

## Offline

```bash
make check
make acceptance PROFILE=component
python3 tools/check-documentation.py
```

## Existing runtime

```bash
make start
make status
make health
make dashboard
make monitoring-configure
make zabbix-acceptance
```

`monitoring-configure` работает с профилем existing-runtime без старого
`LAB_DIR`. Авторизация вводится интерактивно. `make dashboard` открывает только
подтверждённый Zabbix endpoint; HTTP 200 чужого приложения недостаточен.

## Evidence и экспорт

```bash
make evidence
make report
make thesis-export
make semester-export
```

Перед передачей результата проверьте `git status`, список архива и SHA-256.
Не включайте credentials, `.env`, private keys, Docker image tar и файлы с
паролями без явного назначения. Не выполняйте `make xdp-load` или traffic test
на `ens1`.

## Безопасный порядок работы

1. Проверьте branch, commit и `git status`.
2. Запустите structural check, затем `make check`.
3. Прочитайте `LIVE_SCOPE.json`; declarative-файл не является разрешением.
4. Для offline/component используйте только bounded команды и fixture tests.
5. Для existing-runtime сохраните host identity и timestamps.
6. Не направляйте генератор на `ens1`, management address или публичную цель.
7. Перед operator-run согласуйте VM, data-interface, timeout, rollback и
   каталог evidence.

`PASS` относится только к заявленному scope. `NOT TESTED` означает отсутствие
проверки, а `BLOCKED` — наличие известного препятствия. Если dashboard
показывает старый sample, сначала проверьте last sample, collector status и
host identity. Отсутствующий metric не заменяется нулём.

## Экспорт

`make semester-export` создаёт архив с материалами, исходными фрагментами,
figures, evidence, `MANIFEST.json` и `SHA256SUMS`. Перед передачей проверьте
список файлов и отсутствие private keys, credentials, `.deb`, дисковых образов
и контейнерных tar-архивов.

