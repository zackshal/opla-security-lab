# OPLA Security Lab

Я изучаю виртуализацию и eBPF/XDP на изолированном стенде из трёх временных KVM-гостей. Этот репозиторий оставляет основной маршрут опыта коротким: собрать программу, запустить стенд, сопоставить HTTP-ответы, счётчики XDP и событие Suricata.

![Одноразовый опыт из трёх гостей и отдельный режим постоянных Debian VM](docs/figures/topology.svg)

## Состав стенда

| Роль | Что делает |
|---|---|
| Сервер | BusyBox HTTP, Suricata и XDP |
| Клиент 1 | Запрашивает обычную страницу и контрольный путь |
| Клиент 2 | Запрашивает обычную страницу |

Гости запускаются из временных initramfs. Сценарий не создаёт постоянные VM-диски. Запись измерений и журналов находится в `release-artifacts/`.

## Быстрый старт

Склонируй репозиторий и перейди в его каталог. На Debian/Ubuntu установи зависимости, собери BPF-объект и выполни одноразовый трёхгостевой эксперимент:

```sh
git clone --branch semester/core-small --single-branch https://github.com/zackshal/opla-security-lab.git
# Либо GitLab:
# git clone --branch semester/core-small --single-branch https://gitlab.com/k3rnel_co0n/opla-security-lab.git
cd opla-security-lab
make deps-install
make check
make bpf
make three-vm
```

Для полной bounded LIVE-приёмки запусти `make full-live`. Команда поднимает только изолированные временные QEMU-гостевые системы, выполняет 11 проверок XDP/Suricata/HTTP/SYN и сохраняет `acceptance.json` вместе с serial-журналами в `release-artifacts/three-*`. Итог `full_live: PASS` выдаётся только при успешном прохождении всех gate’ов.

Потребуются Debian/Ubuntu x86_64, доступный `/dev/kvm` и права пользователя на KVM. `make deps-install` ставит объявленные инструменты на хост через sudo и настроенные APT-репозитории, включая QEMU, Ansible и компиляторы. `make three-vm` запускает временных гостей и сохраняет журналы в `release-artifacts/`; этот сценарий не создаёт постоянные машины. `make check` запускает C-модуль в локальном packet harness, а `make bpf` компилирует BPF-объект: эти проверки сами по себе не доказывают загрузку программы ядром.

## Постоянные Debian VM

Для автоматической проверки нового стенда используй одну команду:

```sh
make vm-accept
```

Она создаёт lab-ключ, загружает и проверяет Debian image, генерирует профиль, запускает три VM, ждёт SSH и выполняет Ansible `ping`. Успешный результат заканчивается строкой `OPLA_VM_ACCEPT PASS`. Установка пакетов через APT выполняется отдельно, поскольку требует разрешённого доступа к репозиториям или локального кэша.

Для собственных постоянных VM с дисками, именами, SSH и Ansible нужен Debian 13 amd64 cloud qcow2 image с cloud-init и OpenSSH, его проверенный SHA-256 и пара SSH-ключей. Образ и ключи пользователь подготавливает сам; проект их не скачивает и не подменяет digest. Затем:

```sh
make vm-check
make ansible-check
make vm-init
# Отредактировать ~/.config/opla-security-lab/vms.toml:
# путь и SHA-256 образа, SSH-ключи, имена, роли, ресурсы и адреса VM
make vm-up
make vm-status
make vm-ssh VM=sensor
make vm-inventory
ansible -i "$(make -s vm-inventory)" all_opla_vms -m ansible.builtin.ping
make vm-configure APPLY=1
make vm-unconfigure APPLY=1
make vm-stop
make vm-destroy
make vm-profile-remove
```

`make deps-install` включает `ansible-core`; он требует sudo и доступа к настроенным APT-репозиториям. Перед запуском гостей `make ansible-check` проверяет синтаксис встроенных playbook’ов без подключения к VM. Профиль позволяет менять состав и параметры гостей; адреса, имена и SSH-порты должны быть уникальны. SSH доступен только через loopback `127.0.0.1`, исходящий доступ гостям выключен по умолчанию. `make vm-check` запускает offline-тесты профиля и генерации конфигурации без загрузки VM; фактическое первое подключение подтверждается только после `vm-up` и успешного Ansible ping. Встроенный `ansible/site.yml` устанавливает небольшие пакеты инструментов по роли гостя и записывает системную квитанцию о новых пакетах. Установка в гостях требует доступа гостевых VM к настроенным APT-репозиториям: включи `internet_access = true` в профиле до `vm-up` или используй собственный playbook с локальным источником пакетов. Свою настройку можно передать как `make vm-configure APPLY=1 PLAYBOOK=ansible/my-setup.yml`; для неё пользователь сам готовит парный cleanup playbook. `make vm-unconfigure APPLY=1` снимает только пакеты, указанные в квитанции встроенного playbook, и отказывается, если APT планирует затронуть чужие пакеты. `make vm-stop` останавливает гостей с сохранением дисков, `make vm-destroy` удаляет принадлежащие проекту VM-файлы после точного подтверждения. Подробности и ограничения — в [руководстве](docs/GUIDE.md#постоянные-vm).

После удаления всех VM можно удалить созданный профиль командой `make vm-profile-remove`; она требует фразу `DELETE OPLA PROFILE <lab_name>`, сохраняет родительский каталог конфигурации и блокируется при оставшихся файлах VM. Базовый образ, SSH-ключи, установленные вручную зависимости, пользовательские Ansible-изменения и неизвестные файлы этой командой не удаляются.

## Удаление результатов и зависимостей

```sh
make purge       # удалить только помеченные результаты запусков и BPF-объект
make deps-remove # удалить только пакеты, установленные через make deps-install
make uninstall   # выполнить оба шага последовательно
```

Операции требуют отдельной точной фразы подтверждения. Каталоги запусков помечаются файлом `.opla-owned`; очистка откажется удалять каталог, если в нём есть неизвестные файлы, ссылки или файлы с неожиданным владельцем. Пакетный установщик сохраняет список новых пакетов в пользовательском состоянии. Если зависимости ставились вручную или другой командой, этот проект не считает их своими и автоматически не удаляет.

## Что показал сохранённый запуск

Для запуска `d80d1d7` сохранены serial-журналы трёх гостей и проверочный итог. В этом запуске обычные запросы завершились ответами HTTP 200, контрольный путь появился в EVE с SID 9001100, а привязка XDP была снята при завершении.

![Фрагменты журналов трёх гостей](assets/runs/d80d1d7/guests.png)

![Поля EVE и дельта счётчиков XDP](assets/runs/d80d1d7/sensor.png)

Эти наблюдения подтверждают прохождение данного сценария. Они не показывают эффективность защиты от произвольной атаки и не являются полной LIVE-приёмкой.

## Снимок служб отдельной VM

В отдельном наблюдении `opla-runtime` 16 декабря сохранён выборочный вывод `systemctl show`: `suricata.service`, `nginx.service`, `ssh.service` и `apache2.service` имели состояние `active/running`. У `postgresql.service` было `active/exited`, а экземпляр `postgresql@17-main.service` был `active/running`; отдельно зафиксирован ответ `accepting connections`. В том же наборе записаны `nginx HTTP 200`, строка `OPLA_NGINX_HEALTH=1` и ответ Zabbix API `7.0.19` с HTTP 200. Временный `opla-measure-http.service` на момент снимка был `inactive/dead`.

![Оформленный снимок сохранённого вывода systemctl и проверок nginx/Zabbix](assets/runs/d80d1d7/runtime.png)

Это оформленное изображение сохранённой записи, а не новый снимок трёх KVM-гостей. Доступны [исходная HTML-запись](assets/runs/d80d1d7/runtime.html), [проверка nginx и Zabbix](assets/runs/d80d1d7/services.txt) и отдельное [изображение HTTP-страницы nginx](assets/runs/d80d1d7/nginx.png). Данные относятся к выбранным моментам наблюдения; они не подтверждают непрерывное состояние служб вне этих измерений.

## Код и материалы

- [Презентация для защиты (PDF)](docs/defense/OPLA-defense.pdf) · [исходник XeLaTeX](docs/defense/defense.tex)
- [Технический отчёт DOCX (29 страниц)](docs/semester-work.docx) · [его PDF (29 страниц)](docs/semester-work.pdf)
- [Исходник LaTeX](docs/semester-work.tex) · [сборка LaTeX (44 страницы)](docs/semester-work-latex.pdf) · [SHA-256 файлов отчёта](docs/semester-work.sha256)
- [C-программа XDP](xdp/xdp_ddos_protect.c)
- [Сценарий трёх VM](deploy/three-vm/run.py)
- [Проверка журналов](deploy/three-vm/verify.py)
- [Карта исходных наблюдений](docs/REFERENCE.md)
- [Учебные пояснения](docs/COURSE.md)

Автор семестровой работы — Шалашов Захар.
