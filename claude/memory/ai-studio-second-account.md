---
name: ai-studio-second-account
description: "NB3 в AI Studio — второй аккаунт автора (/u/1/), с 09.12; скачивание при окне Drive — через JS"
metadata:
  node_type: memory
  type: reference
  originSessionId: 2f54ea56-43c1-4051-b9ff-efc472046079
  modified: 2026-12-09T19:10:20.474Z
---

С 09.12.2026 NB3 в Google AI Studio — во втором аккаунте автора: адрес `https://aistudio.google.com/u/1/prompts/new_chat` (`/u/0/` — прежний, с исчерпанным лимитом). Интерактивная карта уже работает так же.

- Окно «Allow Drive access» / «Save your conversations in Google Drive» — не разрешать (это выдача доступа, решает автор): «Close» / «Cancel and use Temporary chat».
- Окно перекрывает кнопку Download, файл не скачивается. Обход: в странице `fetch(img.src)` → blob → `<a download="уникальное_имя.jpg">` → click; файл с уникальным именем в `Downloads`, не путается с «Generated Image…» соседних сессий.

Связано: [[nb3-author-runs-in-ai-studio]]

**Перед словами «лимит кончился» — проверить адрес и аккаунт внизу слева** (09.12: открыл адрес без `/u/1/` — это первый аккаунт, сказал автору «лимит кончился», автор: «не пугай, проверяй сначала»). Второй аккаунт помечен ULTRA.
