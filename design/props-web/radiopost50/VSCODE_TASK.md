# Задание для VS Code: стойка радиопоста 50 из `design/props-web/radiopost50` — в игру

**Статус:** черновик, в работу не брать. Первая проба ждёт приёма автора; решения в `design/DECISIONS.md` не записаны.
`game/` правится только в VS Code; здесь — задание. Образец вида и поведения: `index.html` рядом, снимки —
`bunker-media/probes/3d/50_radiopost_web/send2/`.

## Что есть
- `radiopost50.js` — модуль `buildRadiopost50(THREE, opts) → THREE.Group`, без React, единицы — метры.
  Размер 478 × 390 × 298 мм. Оси: X — вправо, Y — вверх, +Z — перед; центр — в середине стойки.
  `userData`: `ready`, `loadMapSet(set)`, `keys`, `setKeyPressed`, `pressKey`, `keyDepth`, `keyFromHit`, `partFromHit`,
  `setTuning`, `tuning`, `turnKnob`, `setMode`, `mode`, `turnJog`, `jogAngle`, `setAntenna`, `antennaOpen`, `setPower`,
  `power`, `setSignal`, `screenCanvas`, `screenChanged`, `setEnv`, `stats`, `dims`, `dispose`.
- Карты — `bunker-media/probes/3d/50_radiopost_web/textures/pbr/{pack,pack_low}/`, по 34 файла. Медиа вне git.

## Сделать
1. **Модуль в игру.** `radiopost50.js` → `game/packages/game-web/src/hold/radiopost50/`, подключить вместо сборки из
   примитивов в `hold/radioStand.tsx`: `<primitive object={…} />`, создание в `useMemo`, `dispose()` при размонтировании.
   Рамки «вплотную» (`RADIO_FOCUS`) — по новым размерам: приёмник — верхние 200 мм, регистратор — 64 мм под ним.
2. **Экран регистратора.** Нынешняя разметка экрана RL-2 остаётся; плоскость экрана — меш `screen` (150 × 42 мм, та же
   пропорция 3,6 : 1). Либо разметка поверх плоскости, как сейчас (`useScreenAnchor`), либо рисовать в
   `userData.screenCanvas` и звать `screenChanged()`.
3. **Клавиши.** `keyFromHit(hit)` → `btn_prev`, `btn_play`, `btn_next`, `btn_mark` = «звук ⏮ / пуск / звук ⏭ / метка».
   Пока указатель на клавише — `setKeyPressed(name, true)`; действие — при отпускании на месте; сдвиг больше 7 пикселей —
   поворот вещи.
4. **Приёмник.** `partFromHit(hit) === 'knob_tune'` — ручка идёт за указателем по кругу: угол указателя вокруг середины
   лица ручки на экране, приращение угла → `turnKnob(dv)` (образец — `dialAt` и `dialTurn` в `index.html`); стрелка — `tuning()` (та же доля
   шкалы, что `needle` в `radio/recorder.ts`; при изъятии 0,38). `'sw_mode'` — `setMode(...)`. Пока ведут ручку или
   колесо, вещь не вращается. Запись от этого не меняется (T-4-A).
5. **Колесо масштаба** (`'jog'`) — тоже по кругу; второй вход к масштабу шкалы записи: `turnJog(a)` и то же действие, что у колеса
   мыши над экраном. Ждёт слова автора (ZM-B).
6. **Антенна** (`'antenna'`) — `setAntenna(!antennaOpen())`. **Табличка** (`'plate_installer'`) и **ярлык**
   (`'label_bureau'`) — щелчок подводит камеру вплотную.
7. **Питание.** `setPower(true | false)` — автор решит, включена ли стойка в игре.
8. **Свет.** Алюминиевой окантовке и хрому нужно окружение (ART-110): `userData.setEnv(карта PMREM, множитель)`.
9. **Медиа и плотность.** В `shared/src/media.ts` — карты (`radiopost-50/pack/…`, `pack_low/…`). На столе — `low`
   (3,3 МБ, 72 МБ видеопамяти), в руках — `full` (11,4 МБ, 282 МБ без сжатия; сжатие карт — после приёма вида, KTX2 обязателен). Нет файлов (CI) —
   `pbr: false`.

## Проверка (автор)
- Стойка выглядит как на снимках `send2/`, в том числе сзади; шкала и метки читаются, стрелка — у «гражд.», переключатель — «ПОИСК».
- Ручка ведёт стрелку, вещь при этом не вращается; переключатель щёлкает; клавиши уходят и возвращаются.
- Антенна складывается и выдвигается. В покое холст не рисует; e2e full-case проходит.
