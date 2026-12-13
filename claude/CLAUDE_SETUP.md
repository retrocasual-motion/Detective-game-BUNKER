# Настройка среды Claude для БУНКЕРА

Снято 03.12.2026, дополнено 14.12.2026 с компьютера автора. Нужно, чтобы на новом компьютере или в новом аккаунте повторить среду: что
поставить, куда вставить, где что лежит. Ключи и токены здесь не пишутся: только где они должны быть.

## Где идёт работа

| Что | Где |
|---|---|
| Дизайн, сюжет, генерации, задания | приложение Claude (Windows), вкладка Code, папка `E:\Projects\Detective-game-BUNKER` |
| Код игры | VS Code с расширением Claude Code |
| Репозиторий | GitHub `retrocasual-motion/Detective-game-BUNKER`, основная ветка `main` |
| Медиа (картинки, видео, звук, 3D, `.blend`) | `E:\Projects\bunker-media\` — вне git (ART-10), синхронизация с облаком; структура — `design/README.md`, раздел «Папка медиа» |
| Превью картинок для чата | `E:\Projects\Detective-game-BUNKER\.preview\<тема>\` — вне git |
| Рабочие копии сессий | `.claude\worktrees\` внутри проекта; отдельные копии для веток — `E:\Projects\BUNKER-*` (удалять через `git worktree remove`, когда ветка слита) |
| Черновики и резервные копии игры | `E:\Projects\_BUNKER-archive\` (кадры большой проверки `BUNKER-review-raw`, `BUNKER-backups` и др.) |

### Папка `E:\Projects` (порядок с 03.12.2026)

```
E:\Projects\
  Detective-game-BUNKER\   репозиторий игры (путь не менять: на нём память Claude, сессии, VS Code)
  bunker-media\            медиа игры (рядом с репозиторием: игра ищет её как ../../bunker-media)
  BUNKER-pack\, BUNKER-review\   рабочие копии веток открытых PR
  _BUNKER-archive\         черновики и резервные копии игры
  Studio\                  работы вне игры: davinci\ (подкаст), aftereffects\, c4d\
  БУНКЕР-проверка.cmd      запуск проверочной копии игры (BUNKER-review)
```

Задачи вне игры (подкаст, After Effects, Cinema 4D) открываются в `E:\Projects` — их память Claude привязана к этой
папке и в репозиторий игры не попадает.

| Что ещё | Где |
|---|---|
| Память Claude (локальная) | `C:\Users\USER\.claude\projects\E--Projects-Detective-game-BUNKER\memory\`; полная копия — `claude/memory/` (снята 09.12, процедура `claude/SAVE_ALL.md`); правила словами — `claude/RULES_FROM_MEMORY.md` |
| Память проектов Studio (подкаст, AE, C4D) | `C:\Users\USER\.claude\projects\E--Projects\memory\`; копия — `E:\Projects\claude-sessions\<дата>\memory-E-Projects-Studio\` |
| Полные переписки сессий | `E:\Projects\claude-sessions\<дата>\raw-projects\` — копия папок `C:\Users\USER\.claude\projects\…` (jsonl), вне git |
| Локальные модели картинок | ComfyUI portable `D:\AI\ComfyUI_windows_portable\` (H3-Image, Qwen-Image, SeedVR2 7B), сервер `http://127.0.0.1:8188`, запускать с `PYTHONUTF8=1`; скрипты — `design/tools/comfy/` |
| Nano Banana 3 (NB3) | Google AI Studio в **Chrome Beta** (`C:\Program Files\Google\Chrome Beta\Application\chrome.exe`) с расширением Claude in Chrome. **С 12.12 — отдельный профиль Chrome Beta, только под второй аккаунт автора** (тот, что раньше был `/u/1/`); все сессии работают с AI Studio там. В этом профиле аккаунт может стоять под другим номером в адресе (`/u/0/`) — аккаунт сверять по кнопке «Google Account» / метке ULTRA, не по номеру. Если Claude in Chrome видит несколько браузеров — выбрать этот профиль (`list_connected_browsers` / `select_browser`). Первый аккаунт (запас при лимите) — в прежнем профиле. Входит в аккаунт только автор |

Без `bunker-media` Claude видит только тексты: в облаке или на другом компьютере картинок, моделей и карт не будет.

## Ключи и переменные Windows

| Переменная | Для чего | Как поставить |
|---|---|---|
| `KIE_API_KEY` | генерации Nano Banana через kie.ai (`design/tools/kie/kie_batch.ps1`) | в PowerShell пользователя, ключ вставить самому, Claude его не показывать |

```powershell
[Environment]::SetEnvironmentVariable("KIE_API_KEY", "<ключ>", "User")
```

Скрипт берёт ключ из окружения процесса, а если там пусто — из переменной пользователя. Если в процессе остался
старый ключ (ошибка 401), перед запуском:

```powershell
$env:KIE_API_KEY = [Environment]::GetEnvironmentVariable('KIE_API_KEY','User')
```

Ключи MCP (context7, Cinema 4D) хранятся в их собственных настройках, не в репозитории.

## Файлы настроек

### `C:\Users\USER\.claude\settings.json` (пользователь)

```json
{
  "model": "fable",
  "modelSettings": {
    "claude-opus-5-5": { "effortLevel": "high" },
    "claude-fable-5-2": { "effortLevel": "high" }
  },
  "remoteControlAtStartup": true,
  "extraKnownMarketplaces": {
    "planning-with-files": { "source": { "source": "github", "repo": "OthmanAdi/planning-with-files" } },
    "claude-plugins-official": { "source": { "source": "github", "repo": "anthropics/claude-plugins-official" } }
  }
}
```

### `.claude/settings.json` (проект, уже в репозитории)

Подключает плагины `planning-with-files` и `superpowers`. Отдельно ставить не нужно: они подтянутся при первом запуске
в этой папке.

### Skills

Лежат в репозитории: `.claude/skills/` (описание — корневой `README.md` и `.claude/skills/SOURCES.md`).
Встроенные skills Anthropic (`anthropic-skills:*`) приходят с приложением.

### `.git/info/exclude` (локально, в git не попадает)

```
.claude/worktrees/
.preview/
```

## MCP-серверы (в `C:\Users\USER\.claude.json`, раздел `mcpServers`)

| Имя | Для чего | Как подключён |
|---|---|---|
| `DaVinci Resolve` | монтаж, цвет, LUT | `C:\Program Files\Blackmagic Design\DaVinci Resolve\ResolveMCP.exe`, без аргументов |
| `cinema4d` | 3D в Cinema 4D 2027 | Python из Cinema 4D + `mcp_adapter\scripts\stdio_relay.py`, адрес `http://127.0.0.1:5556/mcp`, токен из файла в профиле Maxon; работает, только когда Cinema 4D запущен |
| `context7` | свежая документация библиотек | HTTP `https://mcp.context7.com/mcp`, ключ в заголовке `CONTEXT7_API_KEY` |

Добавить заново — командой `claude mcp add` в терминале или через настройки приложения. Ключ вводит автор.

Кроме них в сессиях видны `DaVinci Resolve Studio` и `aftereffects` — они подключены не через `.claude.json`, а как
расширения самого приложения (Settings → Extensions/Connectors); после переустановки включить там же.

### Подключения claude.ai (connectors)

- **Higgsfield** — генерации картинок и видео (через чат claude.ai и в Code).
- **Claude Docs** — документы.
- **Claude in Chrome** — расширение браузера: Claude сам вставляет промпты в чат claude.ai.

## Настройки приложения (Settings → Code)

| Настройка | Значение |
|---|---|
| Модель по умолчанию | Opus (Opus 5.5), усилие high |
| Remote Control для новых сессий | включено (автор работает и с телефона) |
| Автоархив после слияния PR | выкл. |
| Архив неактивных сессий | никогда |
| Префикс веток | `claude` |
| Не давать компьютеру спать, пока Claude работает | вкл., и от батареи тоже |
| Подсказки следующего сообщения | вкл. |
| Рабочие копии сессий | внутри проекта (`<repo>/.claude/worktrees`) |
| Встроенный браузер | вкл. |
| Итог и следующие шаги | вкл. |
| Несвязанная задача | «Спросить меня» |
| Режим разрешений по умолчанию | не задан (Auto разрешён) |
| Уведомления | баннеры, системный звук |
| Сжатие контекста | `/autocompact auto all`: автоматически, около 400k для моделей с 1M |

## Программы для Claude и игры (14.12.2026)

| Программа | Версия | Зачем |
|---|---|---|
| Git, GitHub CLI | 2.56, 2.103 | ветки и PR; вход `gh auth login`, хранится в Windows |
| Node.js, pnpm | 26.13, 12.18.0 (`npm install -g pnpm`) | игра; браузеры Playwright ставятся отдельно в `%LOCALAPPDATA%\ms-playwright` |
| Python 3.12 | `%LOCALAPPDATA%\Programs\Python\Python312` | скрипты `design/tools/`; пакеты — `claude/restore/python-packages.txt`; на эту папку ссылаются `venv` в `D:\AI` |
| VS Code | расширение `anthropic.claude-code` | код игры |
| Chrome Beta | два профиля: ULTRA и PRO | AI Studio |

Навыки Cinema 4D (`c4d`, `c4d-core`, `c4d-plan`, `c4d-windows-maxon`) лежат в `C:\Users\USER\.claude\skills\`, не в
репозитории; источник — `C:\Users\USER\c4d-skills`. MCP `aftereffects` (`npx @kumoproductions/mcp-aftereffects`) записан в
`claude_desktop_config.json` приложения, `DaVinci Resolve Studio` — расширение приложения.

## Чистая Windows

Порядок для автора — `claude/restore/ИНСТРУКЦИЯ_ВОССТАНОВЛЕНИЕ.md`. Что важно помнить Claude:

- Имя пользователя Windows — `USER`, буквы дисков D:, E:, G: прежние: на этих путях держатся переписки, память, MCP и
  рабочие копии git.
- Список сессий приложения — `%LOCALAPPDATA%\Claude-Data\claude_pzs8sxrjxfjjc\claude-code-sessions\`, сами переписки —
  `~/.claude/projects/`. Возвращать нужно оба. Файлы входа (`.credentials.json`, `config.json`, `Local State`, `Cookies`, `*.enc`)
  не переносить: на новой Windows войти заново.
- Временные папки сессий — `%LOCALAPPDATA%\Temp\claude\`: там бывают рабочие скрипты.
- Диски с прежней Windows принадлежат старому пользователю: нужен `git config --global --add safe.directory "E:/Projects/*"`.

## Чистый старт: что сделать

1. Клонировать репозиторий в `E:\Projects\Detective-game-BUNKER`, открыть папку во вкладке Code.
2. Вставить `settings.json` пользователя (выше), поставить `KIE_API_KEY`, вписать `.git/info/exclude`.
3. Подключить MCP и connectors из списков выше, если нужны.
4. Положить или синхронизировать `E:\Projects\bunker-media\`.
5. Вернуть память: скопировать `claude/memory/*` в папку памяти нового Claude
   (`C:\Users\USER\.claude\projects\E--Projects-Detective-game-BUNKER\memory\`).
6. Первое сообщение Claude: **«продолжаем по WHERE_WE_STOPPED»** (полная процедура — `claude/SAVE_ALL.md`, раздел
   «Как восстановить»). Он прочитает `README.md`, `CLAUDE.md`, `claude/WHERE_WE_STOPPED.md` (раздел «Сессии») и
   `claude/RULES_FROM_MEMORY.md` и перезапустит сессии с их заданиями.

## ComfyUI: апскейл SeedVR2 (09.12)

- Узел `ComfyUI-SeedVR2_VideoUpscaler` в `D:/AI/ComfyUI_windows_portable/ComfyUI/custom_nodes/`, модель
  `models/SEEDVR2/seedvr2_ema_7b_fp16.safetensors` (16,5 ГБ) + `ema_vae_fp16.safetensors`.
- ComfyUI запускать с `PYTHONUTF8=1 PYTHONIOENCODING=utf-8`, иначе падает на эмодзи в журнале узла (cp1251).
- Апскейл без ComfyUI: `inference_cli.py` узла (см. `design/places/nb3/N3-21_upscale.md`); перед этим остановить
  ComfyUI — 7B не помещается рядом с загруженной моделью.
