---
name: higgsfield-via-chrome-chat
description: "Генерация Higgsfield по безлимиту — через чат claude.ai; автор хочет, чтобы Claude сам вставлял промпт через Claude in Chrome"
metadata:
  node_type: memory
  type: project
  originSessionId: 52eb0999-0906-4b78-8635-f97b9ef08916
  modified: 2026-11-23T09:06:55.490Z
---

Безлимит Higgsfield (до 25.11.2026 15:53 UTC, ART-43) работает только из чата claude.ai, не из Claude Code. Автор 23.11 решил: когда он у компьютера, подключаем расширение Claude in Chrome (вариант C-A), и Claude сам открывает claude.ai в новой вкладке, вставляет промпт-файл (например `design/references/CHAT_PASTE_GEN1.txt`) и читает ответ. Готовность и файлы Claude Code проверяет сам через `show_generations`.

**Why:** автор не хочет вручную копировать промпты между чатами.
**How to apply:** когда автор у компьютера и нужна генерация по безлимиту — предложить Chrome-путь; без компьютера — дать текст для вставки (см. [[remote-control-no-local-files]]).
