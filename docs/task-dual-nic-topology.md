# Dual-NIC topology

В шаблонной трёхгостевой лаборатории `ens3` — management path, `ens4` — isolated
lab/data path. Это не утверждение о текущем `opla-runtime`: оператор сообщил
текущий гостевой management interface `ens1` на `192.168.78.10/24`; data-интерфейс
для этого runtime не подтверждён. Гостевые роли имеют
отдельные management и data интерфейсы; management SSH не должен использовать
экспериментальный data-маршрут. nftables допускает только явно описанные
направления, а ресурсы создаются с ownership receipt и удаляются fail-closed.

Это статический контракт. Live bridge/TAP/routes/nft evidence остаётся
`NOT TESTED`, пока не выполнен dedicated-host acceptance.
