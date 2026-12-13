# Инвентаризация 15 лабораторных работ

Источник: `/home/k3rnel_co0n/Downloads/Telegram Desktop/1-15`.
Это учебные задания, а не оригинальное ТЗ `opla-security-lab`.

Обнаружено 17 файлов: работы №1–10 и №12–15; №11 не найден; №3 имеет три
варианта, которые следует нормализовать перед использованием.

| № | Содержание | Платформа/предпосылка | План безопасной подготовки | Связь с OPLA |
|---|---|---|---|---|
| 1 | Nmap-разведка | Windows AD/DC, изолированная сеть | только inventory явно назначенной VM и hashes отчёта | частичное совпадение по inventory |
| 2 | SMB/null session | Windows/AD, SMB | контракт/fixture; live только отдельный scope | не установлена |
| 3 | LLMNR/NBT-NS poisoning | Windows L2 | mock/PCAP; live poisoning запрещён без отдельного допуска | не установлена |
| 4 | EternalBlue | непатченная Windows 7 | только документирование предпосылок и fixture | не установлена |
| 5 | GPP/MS14-025 | SYSVOL/AD | offline parser/fixture | не установлена |
| 6 | Kerberoasting/AS-REP | AD/Kerberos | offline artifact schema | не установлена |
| 7 | Windows local privilege escalation | Windows 7/10 | defensive audit fixture | не установлена |
| 8 | Hash dump/Pass-the-Hash | Windows + privileges | evidence schema only | не установлена |
| 9 | ACL/BloodHound | AD/Neo4j | graph fixture | не установлена |
| 10 | DCSync/Golden Ticket | Domain Admin/DC | no execution; report preparation only | не установлена |
| 11 | файл отсутствует | неизвестно | получить оригинал | неподтверждена |
| 12 | ZeroLogon/DCSync | vulnerable Windows DC | snapshot/rollback design only | не установлена |
| 13 | PrintNightmare | Windows Print Spooler/RPC | defensive inventory only | не установлена |
| 14 | Remote Registry | Windows/AD | parser/evidence only | не установлена |
| 15 | ARP spoofing/Telnet MITM | common L2/Telnet | synthetic traffic/PCAP only | частичное совпадение по сетевым артефактам |

Не переносить эксплуатационные команды этих работ в OPLA. Совпадение №1 и №15
ограничено подготовкой сетевого inventory/PCAP и не подтверждает eBPF/XDP scope.
