---
name: playtester-on-windows
description: "Как запускать detective-playtester (playtest.py) на Windows-компьютере автора — три переменные, без правки скрипта"
metadata:
  node_type: memory
  type: reference
  originSessionId: e7336c2d-8b09-4fb8-83cd-626c115d3653
  modified: 2026-11-20T16:15:59.091Z
---

playtest.py писался под Linux (облачный контейнер). На компьютере автора (Windows, VS Code) нужны
три вещи в той же команде Git Bash, систему не трогая:

- `PATH` += папка `claude.exe` из расширения VS Code:
  `/c/Users/USER/.vscode/extensions/anthropic.claude-code-<версия>-win32-x64/resources/native-binary`
  (отдельного `claude` в PATH нет; версия меняется — брать новейшую папку).
- `PYTHONUTF8=1` — иначе ответ дочернего claude не декодируется (cp1251) и `run_child` падает
  на `p.stdout.strip()`.
- `PLAYTEST_SANDBOX_BASE='C:\Users\USER\AppData\Local\Temp\bunker-playtest'` — `/tmp` на Windows нет.

Проверено 20.11.2026: `probe` — канарейка не утекла, своды и CLAUDE.md закрыты (`--restricted`
работает и на Windows). Прогоны — в фоне, `round --rounds 8 --budget-usd 4 --max-total-usd 25`.
