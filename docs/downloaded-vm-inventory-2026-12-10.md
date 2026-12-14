# Инвентаризация `/home/k3rnel_co0n/Documents/Сгущенка`

Режим: read-only. Архивы не распаковывались, исходные файлы не изменялись.

| Файл | Формат/размер | Содержимое | Завершённость | Совместимость и назначение |
|---|---:|---|---|---|
| `kali-linux-2026.2-virtualbox-amd64.7z` | 3,922,416,160 bytes | `kali-linux-2026.2-virtualbox-amd64.vbox` 3,011 bytes и `kali-linux-2026.2-virtualbox-amd64.vdi` 16,168,322,048 bytes | `7z t`: `Everything is Ok` | VirtualBox VDI; QEMU может работать с VDI только после отдельной проверки/конвертации копии. Kali rolling, 2 CPU/2048 MiB, NAT в VBOX XML. Не OPLA guest: профиль OPLA требует Debian 12/13 x86_64 и отдельную лабораторную сетевую модель. |
| `Lab_VMs.rar` | 16,631,966,154 bytes | 31 файлов, 9 каталогов; DC01 VDI 8,239,710,208 bytes, Win7 VDI 15,327,035,392 bytes, Win10 VDI 10,719,592,448 bytes, snapshots/SAV и `.vbox` | listing успешен; `7z t` не завершает проверку: установленный 7-Zip сообщает `Unsupported Method` для 31 объектов RAR5 | Windows AD/DC учебный стенд для заданий 1–15. Не OPLA guest, не использовать для XDP. Требует совместимого RAR5 extractor и проверки целостности перед распаковкой. Ожидаемый распакованный объём по listing: 40,865,130,878 bytes плюс файловая система. |
| `megasync-Debian_13_amd64.deb` | 54,816,868 bytes | Debian package `megasync` 6.7.1-1.1, amd64; `Installed-Size: 140165` KiB | `dpkg-deb -I/-c` читаются успешно | Не VM и не образ; вспомогательный пакет для Debian-хоста. Установка не выполнялась. |

## Технические детали

Kali archive listing содержит VirtualBox XML с `OSType=Debian_64`, 2 CPU,
2048 MiB RAM и единственным NAT-интерфейсом MAC `0800275A87BC`. Этот NAT-профиль
не соответствует изолированному `audit-lab`; запускать импорт автоматически нельзя.

`Lab_VMs.rar` listing содержит:

- `DC01/DC01.vbox`, `DC01/DC01.vdi`, два snapshot VDI и два SAV;
- `Win 7/Win 7.vbox`, `Win 7/Win 7.vdi`, snapshot VDI/SAV;
- `Win10/Win10.vbox`, `Win10/Win10.vdi`, snapshot VDI/SAV.

Содержимое XML VirtualBox из RAR не извлечено: 7-Zip в этой среде сообщает
`Unsupported Method` для объектов RAR5. Это ограничение инструмента, а не вывод
о повреждении архива. Для проверки на хосте нужен совместимый `unrar`/`unar`:

```bash
unrar t /home/k3rnel_co0n/Documents/Сгущенка/Lab_VMs.rar
unrar p /home/k3rnel_co0n/Documents/Сгущенка/Lab_VMs.rar 'DC01/DC01.vbox'
```

Файл `.crdownload` в текущей папке отсутствует. Если он появится, он не должен
рассматриваться как завершённый образ.

## Сопоставление с заданиями

`Lab_VMs.rar` соответствует Windows/AD-предпосылкам заданий №1–10 и №12–15:
DC01 нужен для AD/Kerberos/Netlogon/SMB-сценариев, Win7 — для старых SMB/локальных
сценариев, Win10 — для ACL/локальной проверки. Это не подтверждает наличие всех
служб и уязвимостей без запуска и гостевой инвентаризации. Kali 2026.2 является
потенциальной операторской VM для этих заданий, но её NAT-конфигурацию нужно
заменить только в отдельном разрешённом Windows-лабораторном scope.

Материалы относятся к отдельным практическим работам и не являются частью OPLA.
Они не используются как OPLA runtime или XDP guest. Для проекта OPLA требуется
отдельно найти/подтвердить Debian 12/13 x86_64 стенд; Kali не заменяет Debian
target, а Windows VM не подходят для проверки Linux kernel/eBPF/XDP.
