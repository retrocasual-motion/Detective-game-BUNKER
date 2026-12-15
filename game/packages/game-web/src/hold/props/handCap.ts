import type { IUniform, Material } from 'three';
import { Vector2 } from 'three';

/**
 * Свет рук без пересвета (T-38; `DESK_ROOM_TASK.md`, раздел 8; демо — конец `DSK_LIGHT` в `lite.html`,
 * слова автора 11.12: «светлая, но без пересвета»). Ключ рук — точечный источник в 25 см: на светлом
 * металле и стекле он выбивал грань в белое. Прямой свет вещи мягко ограничен сверху, как у большого
 * мягкого источника: до `HAND_CAP.from` — как было, выше — плавно к `HAND_CAP.to`.
 */
export const HAND_CAP = { from: 0.5, to: 1.3 } as const;

/** Прямой свет после ограничения (то же, что в шейдере) — для тестов. */
export function capLight(
  l: number,
  from: number = HAND_CAP.from,
  to: number = HAND_CAP.to,
): number {
  if (l <= from) return l;
  const c = to - from;
  return from + c * (1 - Math.exp(-(l - from) / c));
}

const U: Record<string, IUniform> = { uHC: { value: new Vector2(HAND_CAP.from, HAND_CAP.to) } };

const CAP = `{ vec3 hD = reflectedLight.directDiffuse + reflectedLight.directSpecular;
#ifdef USE_CLEARCOAT
  hD += clearcoatSpecularDirect;
#endif
  float hL = max( hD.r, max( hD.g, hD.b ) ); if ( hL > uHC.x ) { float hC = uHC.y - uHC.x, hK = ( uHC.x + hC * ( 1.0 - exp( -( hL - uHC.x ) / hC ) ) ) / hL; reflectedLight.directDiffuse *= hK; reflectedLight.directSpecular *= hK;
#ifdef USE_CLEARCOAT
    clearcoatSpecularDirect *= hK;
#endif
  } }`;

/** Надеть ограничение на материал со светом сцены (`MeshStandardMaterial` и родня); один раз. */
export function handCap<M extends Material>(m: M): M {
  if (m.userData.handCap) return m;
  m.userData.handCap = true;
  const prev = m.onBeforeCompile;
  const key = m.customProgramCacheKey?.bind(m);
  m.onBeforeCompile = (sh, r) => {
    prev?.call(m, sh, r);
    if (!sh.fragmentShader.includes('#include <lights_fragment_end>')) {
      console.warn('вещь в руках: шейдер библиотеки изменился, ограничение света не подключено');
      return;
    }
    Object.assign(sh.uniforms, U);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec2 uHC;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>\n${CAP}`);
  };
  m.customProgramCacheKey = () => `${key ? key() : ''}|hcap`;
  m.needsUpdate = true;
  return m;
}
