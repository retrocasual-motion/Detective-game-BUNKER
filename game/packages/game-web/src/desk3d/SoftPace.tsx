import { useFrame, useThree } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import { skipTick, softGl } from './soft.ts';

/**
 * Без видеокарты (T-56): после тяжёлого кадра — один такт без рисования. Когда кадр считает процессор
 * и считает дольше такта экрана, браузер копит очередь кадров, и каждое движение мыши ждёт её всю:
 * при кадре 60 мс вещь шла за курсором с опозданием в 290 мс (пять кадров), а с пропуском такта — в
 * 70 мс. Движение вещей считается в каждом такте, пропускается только отрисовка; после пропуска
 * кадр рисуется обязательно, так что последнее положение вещи на экран попадает.
 */
export function SoftPace() {
  const gl = useThree((s) => s.gl);
  const soft = useMemo(() => softGl(gl), [gl]);
  return soft ? <Pace /> : null;
}

function Pace() {
  const drew = useRef(0);
  // Порядок 1: после всех, кто двигает вещи; с ним холст сам кадр не рисует — рисуем здесь.
  useFrame((st) => {
    const now = performance.now();
    if (skipTick(drew.current, now)) {
      drew.current = 0;
      // Места вещей в сцене — свежие и без кадра: по ним луч мыши находит вещь (иначе вещь, только
      // что вставшая на место, один такт «не ловилась»).
      st.scene.updateMatrixWorld();
      st.invalidate();
      return;
    }
    drew.current = now;
    st.gl.render(st.scene, st.camera);
  }, 1);
  return null;
}
