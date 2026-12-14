# Ограничения и незавершённые испытания

1. Полный многомашинный clean live-прогон текущей редакции не подтверждён.
2. `ens1` запрещён как испытательный интерфейс; отдельный data-interface не
   предоставлен в составе текущего доказательства.
3. `ens3` отсутствует/не разрешён, поэтому соответствующие сетевые метрики
   имеют `UNAVAILABLE`.
4. XDP verifier/fixture подтверждены, но эксплуатационный attach и counters не
   подтверждены в текущем комплекте.
5. Suricata ruleset/config fixture подтверждены; live service/EVE traffic test
   остаются отдельным этапом.
6. Zabbix API, dashboard и history подтверждены; автоматическое выполнение
   action и два SMTP receiver receipts не подтверждены.
   Последний notifications harness получил PROBLEM/RECOVERY, но receiver wait
   истёк, а его cleanup завершился `BLOCKED:RuntimeError`; persistent media
   baseline был восстановлен.
7. Gmail STARTTLS заблокирован внешним маршрутом и повторно не проверяется.
8. Системные capabilities, sudoers, docker.sock и сторонние службы не изменялись.

Ограничения являются частью результата: они показывают, какие выводы можно
делать из текущего эксперимента и какие требуют согласованного внешнего
изменения.

## Условия закрытия блокеров

Для XDP нужен отдельный разрешённый data-interface, подтверждённые kernel
capabilities, точный object fingerprint и сценарий rollback. Для Suricata
нужны benign fixture и EVE receipt с однозначным временем; alert нельзя
принимать за drop. Для action delivery нужны два receiver receipt, относящиеся
к текущему `run_id`. Для full-live нужны preflight, before/after snapshots,
client-continuity и cleanup evidence. Пока они не предоставлены, корректный
вывод — `FULL_LIVE_ACCEPTANCE=BLOCKED`.

