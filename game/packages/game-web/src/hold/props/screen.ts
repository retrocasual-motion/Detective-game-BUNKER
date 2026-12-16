import { Color, type Mesh, type MeshPhysicalMaterial, type Texture } from 'three';

/**
 * Горящий экран вещи-модели (ноутбук, телефон, камера): у модуля экран погашен — стекло с
 * отпечатками. Включённый экран светит сам: картинка идёт в свечение, цвет стекла — чёрный (свет
 * комнаты картинку не выбеливает), блик и следы на стекле остаются. Тональная кривая сцены к
 * экрану не применяется — картинка совпадает с живой разметкой, которая ложится поверх вплотную.
 * Возвращает «погасить» — как было у модуля.
 */
export function lightScreen(screen: Mesh, face: Texture): () => void {
  const m = screen.material as MeshPhysicalMaterial;
  const was = {
    map: m.map,
    color: m.color.clone(),
    emissive: m.emissive.clone(),
    emissiveMap: m.emissiveMap,
    emissiveIntensity: m.emissiveIntensity,
    toneMapped: m.toneMapped,
  };
  m.map = null;
  m.color = new Color(0x000000);
  m.emissive = new Color(0xffffff);
  m.emissiveMap = face;
  m.emissiveIntensity = 1;
  m.toneMapped = false;
  m.needsUpdate = true;
  return () => {
    m.map = was.map;
    m.color = was.color;
    m.emissive = was.emissive;
    m.emissiveMap = was.emissiveMap;
    m.emissiveIntensity = was.emissiveIntensity;
    m.toneMapped = was.toneMapped;
    m.needsUpdate = true;
  };
}
