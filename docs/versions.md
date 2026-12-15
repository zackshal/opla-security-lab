# Версии и воспроизводимость

Снимок версий собирается `bin/versions.sh`. Для acceptance сохраняются commit,
hash образов, версии host/guest и Docker RepoDigests. Mutable image source
принимается только через проверенный pin в `bootstrap.sh`.

Для текущего checkout актуальны следующие идентификаторы:

- Git branch: `development/autonomous-offline`;
- last committed source: `a938f122acf3705e7b6bbc0eb9d0d62bc85ac931`;
- runtime kernel: `6.12.90+deb13.1-amd64`;
- Zabbix API: `7.0.19`.

Эти значения не заменяют полный version receipt. Для нового запуска сохраняйте
вывод `bin/versions.sh`, `MANIFEST.json` и SHA-256 рядом с evidence.

Исторические значения без привязки к текущему commit имеют статус `NOT TESTED`.
