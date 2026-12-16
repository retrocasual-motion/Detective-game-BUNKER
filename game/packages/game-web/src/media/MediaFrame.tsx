import { isStub, mediaUrl } from '@bunker/shared';
import { useState } from 'react';
import './media.css';

/**
 * Кадр из медиа (T-19): картинка из списка `MEDIA` в рамке своего размера. Настоящего кадра ещё
 * нет — в списке стоит заглушка Z-B (ART-117): лента и подпись уже нарисованы в файле, код ничего
 * не дорисовывает, не подсвечивает и не делает её нажимаемой. Нет и файла (CI, чужая машина) —
 * пустая рамка того же размера с именем файла: механика та же.
 */
export function MediaFrame({
  name,
  width,
  height,
  alt,
  className = '',
}: {
  name: string;
  /** Размер кадра в пикселях файла — рамка держит его пропорции до загрузки и без файла. */
  width: number;
  height: number;
  alt: string;
  className?: string;
}) {
  const [missing, setMissing] = useState(false);
  const stub = isStub(name);
  const cls = `media-frame${stub ? ' media-frame-stub' : ''}${className ? ` ${className}` : ''}`;
  const ratio = { aspectRatio: `${width} / ${height}` };
  if (missing)
    return (
      <div
        className={`${cls} media-frame-missing`}
        style={ratio}
        data-testid="media-frame"
        data-missing=""
      >
        <span>нет файла медиа · {name}</span>
      </div>
    );
  return (
    <img
      className={cls}
      style={ratio}
      src={mediaUrl(name)}
      width={width}
      height={height}
      alt={alt}
      draggable={false}
      data-testid="media-frame"
      data-stub={stub ? '' : undefined}
      onError={() => setMissing(true)}
    />
  );
}
