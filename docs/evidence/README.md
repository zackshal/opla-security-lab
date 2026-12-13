# Evidence index

Evidence хранит manifest, preflight, host/guest snapshots, reports и hashes.
Verifier принимает только output-local regular files, полные mandatory records и
согласованные SHA-256. Неполный bundle получает `BLOCKED`.

Файлы с датой 2026-12-08 являются историческим снимком соответствующей
редакции и не должны сверяться с изменённым dirty checkout. Для текущего
состояния используется `offline-session-2026-12-10-xdp-atomic.json`, включая
актуальные hashes DOCX/PDF и явный статус `live_status: NOT TESTED`.

Предварительный read-only осмотр доступных qcow2 зафиксирован в
`image-inventory-2026-12-10.json`; он не выбирает образ для запуска и не
заменяет host-preflight.
