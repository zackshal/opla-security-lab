# Ограниченный SMTP relay OPLA

Relay подготовлен, но не развёрнут. Он не изменяет Exim4 и слушает только
`127.0.0.1:2525`; наружный SMTP relay отсутствует. Единственный исходящий
маршрут — Gmail `smtp.gmail.com:587` с STARTTLS. Разрешаются только значения
`sender` и `recipient` из root-owned файла `config.json` (`0600`). App password
не входит в репозиторий, evidence или журналы.

## Согласование и установка

1. Проверить владельцев `127.0.0.1:2525`, отсутствие конфликта с Exim4 и
   доступ DNS/egress к `smtp.gmail.com:587` без изменения firewall.
2. Согласовать локальный SSH reverse-forward из VM к relay. Пример с
   физического хоста: `ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -R 127.0.0.1:2525:127.0.0.1:2525 shalashovzk@192.168.78.10`.
   VM получает только loopback SMTP endpoint, общий интернет не предоставляется.
3. На физическом хосте выполнить из этого каталога:

   `sudo ./install-relay.sh`

4. Создать `/etc/opla-smtp-relay/config.json` с mode `0600`; пароль вводится
   оператором, не через shell history. Unit передаёт файл через `LoadCredential`.
5. Запустить команду, напечатанную installer-ом, затем проверить
   `ss -Hln 'sport = :2525'` и `systemctl status opla-smtp-relay`.
6. В Zabbix Media type указать relay endpoint `127.0.0.1:2525`, sender/recipient allowlist,
   esc_period `1m`, problem и recovery operations. Проверить через
   `make notifications-test` только после согласованного forward. Затем снять
   `make relay-status`, `make relay-test` и `make notifications-status` в evidence.

## Откат

`sudo systemctl disable --now opla-smtp-relay.service`, затем удалить только
файлы relay из `/usr/local/lib/opla`, `/etc/systemd/system` и его каталогов
данных после сохранения evidence. Exim4, Apache2, PostgreSQL, Greenbone и
сетевые интерфейсы не трогаются.

Текущий статус: `NOT DEPLOYED`; Gmail delivery и PROBLEM/RECOVERY остаются
`NOT TESTED`. Синтетические локальные тесты не заменяют реальную доставку.
