import type { WebGLRenderer } from 'three';

/**
 * Программная отрисовка (T-38): видеокарты нет — CI, удалённый рабочий стол, драйвер в чёрном списке
 * браузера. Пять моделей устройств на столе там дают кадр 0,1–0,5 с вместо 17 мс (замер прогона, этап
 * 6: дороги и материалы, и сами сетки — 317 тыс. треугольников), поэтому на таких машинах устройства
 * лежат простыми формами (`DeviceBox`), как до T-38; в руках вещь — модель, как у всех.
 */
export const isSoftwareRenderer = (name: string): boolean =>
  /swiftshader|llvmpipe|softpipe|software|basic render/i.test(name);

const KEY = 'bunker.deskModels';
const seen = new WeakMap<WebGLRenderer, boolean>();

/** Устройства на столе — простыми формами? В разработке `bunker.deskModels` = 1 / 0 решает сам. */
export function softDesk(gl: WebGLRenderer): boolean {
  if (import.meta.env.DEV) {
    const forced = localStorage.getItem(KEY);
    if (forced === '1') return false;
    if (forced === '0') return true;
  }
  return softGl(gl);
}

/**
 * Кадр считает процессор? От этого зависит и вещь в руках (T-54): без видеокарты снимок окружения
 * собирается маленьким (`stage.tsx`), а модель — облегчённой (`useProp`); у стола окружения нет
 * вовсе (T-51, `Occluders`).
 */
export function softGl(gl: WebGLRenderer): boolean {
  let soft = seen.get(gl);
  if (soft === undefined) {
    const c = gl.getContext();
    const ext = c.getExtension('WEBGL_debug_renderer_info');
    soft = isSoftwareRenderer(
      String(c.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : c.RENDERER) ?? ''),
    );
    seen.set(gl, soft);
  }
  return soft;
}

let page: boolean | undefined;

/**
 * Кадр на этой странице считает процессор? Нужно знать до создания холста: сглаживание краёв
 * задаётся при его создании (T-55). Спрашивает пробный холст, один раз на страницу.
 */
export function softPage(): boolean {
  if (page === undefined) {
    page = false;
    try {
      const c = document.createElement('canvas');
      const gl = c.getContext('webgl2') ?? c.getContext('webgl');
      if (gl) {
        const ext = gl.getExtension('WEBGL_debug_renderer_info');
        page = isSoftwareRenderer(
          String(gl.getParameter(ext ? ext.UNMASKED_RENDERER_WEBGL : gl.RENDERER) ?? ''),
        );
        gl.getExtension('WEBGL_lose_context')?.loseContext();
      }
    } catch {
      page = false;
    }
  }
  return page;
}
