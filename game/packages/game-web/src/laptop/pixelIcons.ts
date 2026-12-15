/**
 * Пиксельные значки ОС (ART-93; значки A2-32, браузер — глобус, сервер — компакт-диск, I-C): сетка 16 × 14 точек,
 * на экране — ровно ×2 (32 × 28) или ×1. Перенесены из `bunker-media/design_ui/pc/icons/*.svg` точка в точку:
 * палитра и строки, «.» — пусто. Картинка собирается один раз (`pixelIconUrl`).
 */
const ICONS: Record<string, { pal: string[]; rows: string[] }> = {
  folder: {
    pal: ['#2b3038', '#c99a35', '#f6dc8a', '#e8c25a', '#b88f2c'],
    rows: [
      '................',
      '.aaaaa..........',
      'abbbbbaaaaaaaaa.',
      'abbbbbbbbbbbbba.',
      'aaaaaaaaaaaaaaa.',
      'accccccccccccca.',
      'addddddddddddda.',
      'addddddddddddda.',
      'addddddddddddda.',
      'addddddddddddda.',
      'addddddddddddda.',
      'aeeeeeeeeeeeeee.',
      'aaaaaaaaaaaaaaa.',
      '................',
    ],
  },
  mail: {
    pal: ['#2b3038', '#ffffff', '#b8453a', '#f4f1e8', '#b9b5aa'],
    rows: [
      '................',
      '................',
      'aaaaaaaaaaaaaaaa',
      'abbbbbbbbbbbccba',
      'aabdddddddddccaa',
      'adabddddddddbada',
      'addabddddddbadda',
      'adddaaddddaaddda',
      'adddddaaaaddddda',
      'adddddddddddddda',
      'aeeeeeeeeeeeeeea',
      'aaaaaaaaaaaaaaaa',
      '................',
      '................',
    ],
  },
  browser: {
    pal: ['#2b3038', '#3f74b8', '#a9cdee', '#6fae62'],
    rows: [
      '.....aaaaa......',
      '...aabbbbcaa....',
      '..aacbbbbcbaa...',
      '..accbbbbddba...',
      '.abdddbbbdddba..',
      '.abddddbbbddba..',
      '.accddcccccdca..',
      '.abbbdbbbbcbba..',
      '.abbbddbbddbba..',
      '..abbbdbbbdda...',
      '..aabbbbbcdaa...',
      '...aabbbbcaa....',
      '.....aaaaa......',
      '................',
    ],
  },
  server: {
    pal: ['#2b3038', '#a9cdee', '#f4f1e8', '#d9dde2', '#a3abb3'],
    rows: [
      '.....aaaaa......',
      '...aabccccaa....',
      '..aabbcccccaa...',
      '..abbbcccccca...',
      '.accbbdddcccca..',
      '.acccdeeedccca..',
      '.acccde.edccca..',
      '.acccdeeedccca..',
      '.accccdddbbcca..',
      '..accccccbbba...',
      '..aacccccbbaa...',
      '...aaccccbaa....',
      '.....aaaaa......',
      '................',
    ],
  },
  video: {
    pal: ['#2b3038', '#f4f1e8', '#d9dde2', '#4a5563', '#b9b5aa'],
    rows: [
      '..aaaaaaaaa.....',
      '..abbbbbbbaa....',
      '..abbbbbbbaca...',
      '..abbbbbbbaaaa..',
      '..abbbbbbbbbba..',
      '..abddddddddba..',
      '..abddbddddeba..',
      '..abddbbdddeba..',
      '..abddbbbddeba..',
      '..abddbbdddeba..',
      '..abddbddddeba..',
      '..abddddddddba..',
      '..aeeeeeeeeeeaa.',
      '..aaaaaaaaaaaa..',
    ],
  },
  doc: {
    pal: ['#2b3038', '#f4f1e8', '#d9dde2', '#4a5563', '#b9b5aa'],
    rows: [
      '..aaaaaaaaa.....',
      '..abbbbbbbaa....',
      '..abbbbbbbaca...',
      '..abbbbbbbaaaa..',
      '..abbbbbbbbbba..',
      '..abddddddbbba..',
      '..abbbbbbbbbba..',
      '..abddddddddba..',
      '..abbbbbbbbbba..',
      '..abddddddddba..',
      '..abbbbbbbbbba..',
      '..abddddbbbbba..',
      '..aeeeeeeeeeeaa.',
      '..aaaaaaaaaaaa..',
    ],
  },
  audio: {
    pal: ['#2b3038', '#f4f1e8', '#d9dde2', '#3f74b8', '#b9b5aa'],
    rows: [
      '..aaaaaaaaa.....',
      '..abbbbbbbaa....',
      '..abbbbbbbaca...',
      '..abbbbbbbaaaa..',
      '..abbbbbbbbbba..',
      '..abbbbdbbbbba..',
      '..abbdbdbdbbba..',
      '..abddbdbdbdba..',
      '..abbdbdbdbbba..',
      '..abbbbdbbbbba..',
      '..abbbbbbbbbba..',
      '..abbbbbbbbbba..',
      '..aeeeeeeeeeeaa.',
      '..aaaaaaaaaaaa..',
    ],
  },
  printer: {
    pal: ['#2b3038', '#f4f1e8', '#d9dde2', '#a3abb3', '#7fd07a', '#4a5563'],
    rows: [
      '....aaaaaaaa....',
      '....abbbbbba....',
      '....abbbbbba....',
      '.aaaaaaaaaaaaaa.',
      '.acccccccccccca.',
      '.addddddddddeda.',
      '.adddddddddddda.',
      '.aaaaaaaaaaaaaa.',
      '...abbbbbbbba...',
      '...abffffffba...',
      '...abbbbbbbba...',
      '...aaaaaaaaaa...',
      '................',
      '................',
    ],
  },
  trash: {
    pal: ['#2b3038', '#d9dde2', '#a3abb3', '#b9b5aa'],
    rows: [
      '......aaaa......',
      '..aaaaaaaaaaaa..',
      '..abbbbbbbbbba..',
      '...acacacacaa...',
      '...acacacacaa...',
      '...acacacacaa...',
      '...acacacacaa...',
      '...acacacacaa...',
      '...acacacacaa...',
      '...acacacacaa...',
      '...adddddddda...',
      '...aaaaaaaaaa...',
      '................',
      '................',
    ],
  },
};

/** Сетка значка, точки. */
export const PIX = { w: 16, h: 14 } as const;

/** Какой пиксельный значок рисует тип файла или программы; нет в списке — прежний рисованный. */
const ALIAS: Record<string, string> = {
  folder: 'folder',
  mail: 'mail',
  browser: 'browser',
  server: 'server',
  video: 'video',
  mov: 'video',
  doc: 'doc',
  txt: 'doc',
  // Таблица и сохранённая страница — как в образцах ART-103 (свои значки не рисуем).
  xls: 'doc',
  htm: 'browser',
  audio: 'audio',
  wav: 'audio',
  printer: 'printer',
  trash: 'trash',
};

const cache = new Map<string, string>();

/** SVG значка: подряд идущие точки одного цвета — одним прямоугольником. */
export function pixelIconSvg(name: string): string | null {
  const icon = ICONS[name];
  if (!icon) return null;
  let rects = '';
  icon.rows.forEach((row, y) => {
    let x = 0;
    while (x < row.length) {
      const c = row[x] ?? '.';
      let n = 1;
      while (row[x + n] === c) n += 1;
      if (c !== '.') {
        const fill = icon.pal[c.charCodeAt(0) - 97] ?? '#000';
        rects += `<rect x="${x}" y="${y}" width="${n}" height="1" fill="${fill}"/>`;
      }
      x += n;
    }
  });
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${PIX.w} ${PIX.h}" shape-rendering="crispEdges">${rects}</svg>`;
}

/** Адрес картинки значка (`url(...)` для CSS) или null, если пиксельного значка у типа нет. */
export function pixelIconUrl(type: string): string | null {
  const name = ALIAS[type];
  if (!name) return null;
  let url = cache.get(name);
  if (!url) {
    const svg = pixelIconSvg(name);
    if (!svg) return null;
    url = `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
    cache.set(name, url);
  }
  return url;
}

/**
 * Размер пиксельного значка на экране: целое число точек экрана на точку значка (×1, ×2, ×3) — иначе
 * точки расплываются. 36 → 32, 24 и 20 → 16, 48 → 48.
 */
export const pixelSize = (size: number) => Math.max(1, Math.floor(size / PIX.w)) * PIX.w;

/** Курсор над экраном — пиксельная стрелка 11 × 17 точек, ×2 (ART-93; `ARROW` из макета `s7_os_a.py`). */
const ARROW =
  '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="34" viewBox="0 0 11 17" shape-rendering="crispEdges"><path d="M0 0h1v1h1v1h1v1h1v1h1v1h1v1h1v1h1v1h1v1h1v1h-4v1h1v1h1v2h-1v1h-2v-1h-1v-2h-1v-1h-1v1h-1v1h-1z" fill="#ffffff" stroke="#000000" stroke-width=".5"/></svg>';
export const PIXEL_CURSOR = `url("data:image/svg+xml,${encodeURIComponent(ARROW)}") 1 1, default`;
