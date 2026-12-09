# Task Plan: VOICE — план и принципы документов с голосом персонажа

## Goal
Автор получает: список VOICE и гибридов, сверку правил «есть / где / нет», принципы VOICE (предложение), порядок
работы (51 — первым), план по листу 51 со схемами разрыва и вопросы DV-… — без новых слов персонажей и без правки
канона.

## Current Phase
Phase 8 — skill live-speech сделан; дальше слепая проба голосов (LV-F), затем интервью Ника по «да»

## Phases
### Phase 1: чтение пакета и правил — complete
52 файла v3.5, листание пачек L981–L991, увеличения L940–L956, L565 (полный текст интервью), L562 (журнал печати);
TXT-01…12, арт-библия §8, PAPER_PASSPORT, WEAR, HANDS_BRIEF, document-design §3, ref_doc, `01` §10, `02` E02–E05.
### Phase 2: список VOICE — complete → `design/documents/VOICE_LIST.md`
### Phase 3: сверка и принципы — complete → `design/documents/VOICE_PRINCIPLES.md`
### Phase 4: план по 51 — complete → `design/documents/sheet51/PLAN_51.md`, схемы `.preview/docs-voice-51/`
### Phase 5: PR #178, сдача автору — complete
### Phase 6: поправка автора 09.12 «сначала голоса» — complete
Исследование (humanizer, stop-slop, Wikipedia Signs of AI writing, русские маркеры ИИ-текста, jwynia dialogue,
wordflowlab, haowjy character-sim, советы сценаристов, ложь, речь о травме, Земская, Нора Галь, перевод сленга) →
`design/documents/voice/RESEARCH.md`; принципы → `LIVE_SPEECH.md`; карточки → `CHARACTERS.md`; отношения →
`RELATIONS.md`; вопросы LV-A…LV-G → `VOICE_PLAN.md`. Лист 51 отложен до финального этапа.
### Phase 7: решения автора LV-A…LV-G — complete (A2, B2, C2, D1 с уточнением, E3, G1)
### Phase 8: skill live-speech — complete
`.claude/skills/live-speech/`: SKILL.md, references (ai-markers-ru, genre-texts, blind-test), scripts (speech_check.py,
rules.json). Проверка: на всём пакете v3.5 в режиме «жанр» одна находка (канонное «звучит как» Мики — снимается
`--speaker mika`); текст-приманка ловится по всем группам; сверка чисел работает.
### Phase 9: слепая проба — in_progress
Проба 1 (25 бытовых реплик, 4 сценки): помощник 1 — путал Адама/Эмму, Дэна/Ника, Лею держал исключением; найдены «костюм»
(3–4 маркера в реплике), чувство у Эммы, ошибка со стрелками. Правки: «Слышно сразу» у Адама и Леи, Ник слышит / Дэн мерит,
«нормально» только Дэну, okay Габриэля латиницей, правило «один маркер на реплику». Помощник 2 — почти всё 4–5, остатки
поправлены. Реплики без имён — design/documents/voice/blind/PROBA_1.md; ключ вне репо до ответа автора.

## Next Step
Слепая проба голосов (LV-F, сценки без имён, сначала помощником) → интервью Ника по «да» автора.
Вид листа 51 и 42 (DV-A, B, C, I) — в самом конце. Свериться с DOC_GROUPS.md сессии TECH, когда он появится.

## Decisions Made
| Decision | Rationale |
|---|---|
| Работаю в ветке сессии `claude/docs-voice-73115f` | правило CLAUDE.md: рабочая ветка сессии → PR |
| Схемы 51 — из канонического текста L565, без новых слов | V-10, CLAUDE.md: тексты улик — только по «да» |
| Общие файлы правил не правлю | их владелец — TECH |
| Сначала голоса, потом тексты, вид листа — в конце | поправка автора 09.12 |
| Пробы голосов в карточках — иллюстрация, не улика | автор хочет проверить узнаваемость; V-10 |

## Errors Encountered
| Error | Resolution |
|---|---|
| `python -I` не видит PIL | запуск без `-I`: скрипт свой, в scratchpad, не из чужой папки |
