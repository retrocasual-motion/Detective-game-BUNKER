import { useGame } from '../store.ts';
import { useCall } from './call.ts';
import { useRingLight } from './useRingLight.ts';
import './deskphone.css';

/** Под затемнённым фоном листа и вещи отсвет слабее: ≈ 0,45 от силы на стене (фон гасит ещё сам). */
const UNDER_SHEET = 0.83;

/**
 * Красный отсвет у нижнего края справа, пока звонит телефон на столе, а его не видно (ART-118,
 * RG-D; CALL_SIGNAL_TASK, блок B): камера на стене, открыт лист, вещь в руках, экран устройства,
 * блокнот или поиск. У стола и у телефона его нет — там видна сама лампа вызова. Это свет лампы,
 * а не знак интерфейса: ни слов, ни значков. Мигает в такт звону (`ringBeat.ts`), гаснет в тот же
 * кадр, когда трубку сняли или звонок стих.
 *
 * Слой лежит над комнатой и под листом, вещью и экраном устройства (их размытый тёмный фон гасит
 * его сам), кнопки интерфейса — поверх.
 */
export function CallGlow() {
  const ringing = useCall((c) => c.phase === 'incoming');
  const where = useGame((g) => {
    if (!g.state || g.deskPhone) return 'near';
    if (g.viewerId || g.held) return 'under';
    if (g.state.view !== 'desk' || g.computerOpen || g.notebookOpen || g.searchOpen) return 'away';
    return 'near';
  });
  const { level } = useRingLight();
  if (!ringing || where === 'near') return null;
  return (
    <div
      className="call-glow"
      data-testid="call-glow"
      data-lit={level > 0.5 ? 'true' : 'false'}
      aria-hidden="true"
      style={{ opacity: level * (where === 'under' ? UNDER_SHEET : 1) }}
    />
  );
}
