/**
 * Настройки сборки вещей-моделей, общие для вещи в руках и той же вещи на столе (T-38): у одной вещи
 * одни наклейки и один блеск, где бы она ни лежала.
 */

/** Ноутбук 47: модуль строит наклейку и её блеск из двух файлов рядом с папкой карт (T-37). */
const STICKER = '/api/prop/laptop-47/sticker/sticker_47_v4_';
export const LAPTOP_OPTS = {
  lidAngle: 0,
  stickerScale: 0.8,
  stickerUrl: `${STICKER}rgba.png`,
  stickerUrlLow: `${STICKER}rgba_low.png`,
  stickerRoughUrl: `${STICKER}rough.png`,
  stickerRoughUrlLow: `${STICKER}rough_low.png`,
};

/** Ручка 49: сколько хром и лак берут от окружения — числа страницы вещи. */
export const PEN_OPTS = { chromeEnv: 1.4, lacquerEnv: 0.55 };
