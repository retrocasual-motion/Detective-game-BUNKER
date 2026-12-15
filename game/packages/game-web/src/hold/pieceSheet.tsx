import { A4_W, mediaUrl, PIECE_MAPS, PIECES, pieceItemId, pieceMedia } from '@bunker/shared';
import { useThree } from '@react-three/fiber';
import { useEffect, useMemo, useState } from 'react';
import {
  BackSide,
  Color,
  type Material,
  MeshStandardMaterial,
  NoColorSpace,
  SRGBColorSpace,
  type Texture,
  TextureLoader,
} from 'three';
import { useGame } from '../store.ts';
import Held3D, { afterLeaving } from './Held3D.tsx';
import type { PropFrame } from './props/frame.ts';
import { handCap } from './props/handCap.ts';
import { useActive, useTexture } from './shapes.tsx';
import { paintTexture } from './texture.ts';

/**
 * Обрывок в руках (T-38; решение автора 10.12, R2-A — как в ART-83): обгоревшая половина листа из
 * пакета 42 — вещь, её вертят. Вид — из лёгкой страницы демо (`sheetThing` в `lite.html`): лицо —
 * картинка листа с рельефом бумаги, край — по прозрачности картинки (рваный и обгоревший); оборот —
 * ровный тон бумаги с тем же вырезом (оборот листов не рисуем, автор 10.12). Щелчок по листу — его
 * текст в просмотрщике, закрыли — лист снова в руках. Нет картинки (CI, чужая машина) — лист бумаги
 * того же размера, нарисованный кодом.
 */

interface Look {
  map: Texture;
  normal: Texture | null;
  /** Тон оборота — средний цвет бумаги листа. */
  back: Color;
}

const cache = new Map<string, Promise<Look | null>>();

function load(name: string, srgb: boolean): Promise<Texture | null> {
  return new Promise((done) => {
    new TextureLoader().load(
      mediaUrl(name),
      (t) => {
        t.colorSpace = srgb ? SRGBColorSpace : NoColorSpace;
        t.anisotropy = 16;
        done(t);
      },
      undefined,
      () => done(null),
    );
  });
}

/** Средний цвет непрозрачных точек картинки — тон бумаги для оборота. */
function paperTone(t: Texture): Color {
  const n = 64;
  const cv = document.createElement('canvas');
  cv.width = cv.height = n;
  const cx = cv.getContext('2d', { willReadFrequently: true });
  const tone = new Color('#d9d2c2');
  if (!cx) return tone;
  cx.drawImage(t.image as CanvasImageSource, 0, 0, n, n);
  const px = cx.getImageData(0, 0, n, n).data;
  let r = 0;
  let g = 0;
  let b = 0;
  let k = 0;
  for (let i = 0; i < px.length; i += 4) {
    if ((px[i + 3] ?? 0) <= 200) continue;
    r += px[i] ?? 0;
    g += px[i + 1] ?? 0;
    b += px[i + 2] ?? 0;
    k += 1;
  }
  return k ? tone.setRGB(r / k / 255, g / k / 255, b / k / 255, SRGBColorSpace) : tone;
}

function pieceLook(key: string): Promise<Look | null> {
  let p = cache.get(key);
  if (!p) {
    const names = pieceMedia(key);
    p = names
      ? Promise.all([
          load(names.color, true),
          names.normal ? load(names.normal, false) : null,
        ]).then(([map, normal]) => (map ? { map, normal, back: paperTone(map) } : null))
      : Promise.resolve(null);
    cache.set(key, p);
  }
  return p;
}

/** Размер бумаги обрывка, м: ширина и высота. */
function pieceSize(key: string): [number, number] {
  const s = PIECE_MAPS[key];
  if (!s) return [A4_W, A4_W * 0.7];
  const w = A4_W * s.wk;
  return [w, (w * s.px[1]) / s.px[0]];
}

/** У оборота от картинки берётся только вырез бумаги — цвет ровный. */
function alphaOnly(m: MeshStandardMaterial): MeshStandardMaterial {
  m.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace(
      '#include <map_fragment>',
      '#ifdef USE_MAP\n\tdiffuseColor.a *= texture2D( map, vMapUv ).a;\n#endif',
    );
  };
  m.customProgramCacheKey = () => 'piece-back';
  return m;
}

function Sheet({ pieceKey, onOpen }: { pieceKey: string; onOpen: () => void }) {
  const piece = PIECES.find((p) => p.key === pieceKey);
  const [look, setLook] = useState<Look | null | undefined>(undefined);
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    let live = true;
    void pieceLook(pieceKey).then((l) => {
      if (!live) return;
      setLook(l);
      gl.domElement.dataset.piece = l ? 'picture' : 'code';
      invalidate();
    });
    return () => {
      live = false;
      delete gl.domElement.dataset.piece;
    };
  }, [pieceKey, gl, invalidate]);
  const [w, h] = pieceSize(pieceKey);
  const open = useActive('piece', `Прочитать: ${piece?.title ?? ''}`, 'piece-open', onOpen);
  // Запасной вид: бумага с обгоревшим правым краем, без текста (текст — в просмотрщике).
  const plain = useTexture(
    () =>
      paintTexture(w * 10, h * 10, '#d9d2c2', ({ ctx, w: cw, h: ch }) => {
        const burn = ctx.createLinearGradient(cw * 0.6, 0, cw, 0);
        burn.addColorStop(0, 'rgb(60 40 20 / 0%)');
        burn.addColorStop(1, 'rgb(30 20 12 / 75%)');
        ctx.fillStyle = burn;
        ctx.fillRect(0, 0, cw, ch);
      }),
    [w, h],
  );
  const mats = useMemo(() => {
    if (!look) return null;
    const face = new MeshStandardMaterial({
      map: look.map,
      normalMap: look.normal,
      roughness: 0.9,
      metalness: 0,
      alphaTest: 0.5,
      alphaToCoverage: true,
    });
    // Ось y у карты рельефа — вниз по картинке.
    face.normalScale.set(1, -1);
    const back = alphaOnly(
      new MeshStandardMaterial({
        map: look.map,
        color: look.back,
        roughness: 0.92,
        metalness: 0,
        alphaTest: 0.5,
        alphaToCoverage: true,
        side: BackSide,
      }),
    );
    for (const m of [face, back] as Material[]) handCap(m);
    return { face, back };
  }, [look]);
  useEffect(
    () => () => {
      mats?.face.dispose();
      mats?.back.dispose();
    },
    [mats],
  );
  if (look === undefined) return null;
  return (
    <group ref={open.anchor}>
      {mats ? (
        <>
          <mesh material={mats.face} {...open.handlers}>
            <planeGeometry args={[w, h]} />
          </mesh>
          <mesh material={mats.back}>
            <planeGeometry args={[w, h]} />
          </mesh>
        </>
      ) : (
        <>
          <mesh {...open.handlers}>
            <planeGeometry args={[w, h]} />
            <meshStandardMaterial map={plain} roughness={0.92} />
          </mesh>
          <mesh rotation={[0, Math.PI, 0]}>
            <planeGeometry args={[w, h]} />
            <meshStandardMaterial color="#d9d2c2" roughness={0.92} />
          </mesh>
        </>
      )}
    </group>
  );
}

export function PieceHeld({ id }: { id: string }) {
  const piece = PIECES.find((p) => pieceItemId(p.key) === id);
  const frame = useMemo<PropFrame | null>(() => {
    if (!piece) return null;
    const [w, h] = pieceSize(piece.key);
    // Свет рук — вдвое дальше обычного: лист шире диктофона, близкий источник дал бы пятно (демо, `shls`).
    return { size: [h, w], ls: 2 };
  }, [piece]);
  if (!piece || !frame) return null;
  const g = useGame.getState;
  return (
    <Held3D
      mode="free"
      half={[1.2, 1.2]}
      prop={frame}
      label={piece.title}
      onClose={() => g().hold(null)}
    >
      <Sheet
        pieceKey={piece.key}
        onOpen={() =>
          afterLeaving(() =>
            g().readFrom(
              piece.from,
              { type: 'piece', id },
              { title: piece.title, from: 0, to: 0, section: piece.section },
            ),
          )
        }
      />
    </Held3D>
  );
}
