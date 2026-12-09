# Task Plan: VOICE — план и принципы документов с голосом персонажа

## Goal
Автор получает: список VOICE и гибридов, сверку правил «есть / где / нет», принципы VOICE (предложение), порядок
работы (51 — первым), план по листу 51 со схемами разрыва и вопросы DV-… — без новых слов персонажей и без правки
канона.

## Current Phase
Phase 5 — сдано автору, ждём ответов DV-A…DV-I и «мержим?»

## Phases
### Phase 1: чтение пакета и правил — complete
52 файла v3.5, листание пачек L981–L991, увеличения L940–L956, L565 (полный текст интервью), L562 (журнал печати);
TXT-01…12, арт-библия §8, PAPER_PASSPORT, WEAR, HANDS_BRIEF, document-design §3, ref_doc, `01` §10, `02` E02–E05.
### Phase 2: список VOICE — complete → `design/documents/VOICE_LIST.md`
### Phase 3: сверка и принципы — complete → `design/documents/VOICE_PRINCIPLES.md`
### Phase 4: план по 51 — complete → `design/documents/sheet51/PLAN_51.md`, схемы `.preview/docs-voice-51/`
### Phase 5: PR, сдача автору — in_progress

## Next Step
Ответы автора DV-A…DV-I. После DV-A/B/C — сетка листа 51 в мм, линия разрыва, карта сгорания 42 (дешёвые схемы
кодом), передача месту и 3D. Свериться с DOC_GROUPS.md сессии TECH, когда он появится.

## Decisions Made
| Decision | Rationale |
|---|---|
| Работаю в ветке сессии `claude/docs-voice-73115f` | правило CLAUDE.md: рабочая ветка сессии → PR |
| Схемы 51 — из канонического текста L565, без новых слов | V-10, CLAUDE.md: тексты улик — только по «да» |
| Общие файлы правил не правлю | их владелец — TECH |

## Errors Encountered
| Error | Resolution |
|---|---|
| `python -I` не видит PIL | запуск без `-I`: скрипт свой, в scratchpad, не из чужой папки |
