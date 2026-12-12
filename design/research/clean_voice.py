"""Звук ролика из кусков Flow: у каждого куска свой фон (гул 35-70 Гц, тон 228 Гц, местами тишина) — он снимается
по образцу из пауз этого же куска. Остаётся чистый голос; фон комнаты — отдельно, при озвучке (или ROOM_DB).

clean(x, bounds) — x: моно float32 48 кГц, bounds: границы кусков в секундах [0, ..., конец]."""
import numpy as np
from scipy.signal import stft, istft
from scipy.ndimage import gaussian_filter, gaussian_filter1d
SR = 48000; N = 4096; HOP = 1024
ROOM_DB = None                                   # фон комнаты, дБ; None — чистый голос (автор 13.12: фон добавим потом)


def denoise(x):
    pad = np.concatenate([np.zeros(N), x, np.zeros(N)])
    f, _, Z = stft(pad, SR, nperseg=N, noverlap=N - HOP); P = np.abs(Z) ** 2
    sp = 10 * np.log10(P[(f > 300) & (f < 5000)].sum(0) + 1e-14)
    quiet = sp < np.percentile(sp, 99) - 28          # паузы: без речи и вдохов
    k = int(.12 * SR / HOP); far = np.convolve(~quiet, np.ones(2 * k + 1), "same") == 0
    live = P.sum(0) > 1e-13
    pick = far & live if (far & live).sum() >= 8 else quiet & live
    prof = gaussian_filter1d(np.percentile(P[:, pick], 90, axis=1), 1)
    g = np.clip(1 - 4.0 * prof[:, None] / (P + 1e-20), 0, 1) ** .5
    g = np.maximum(gaussian_filter(g, (1.0, 1.0)), .004)
    # одиночные щелчки и стуки в паузах: короче 0,25 с и отдельно от речи
    on = 10 * np.log10((P * g ** 2)[(f > 120) & (f < 9000)].sum(0) + 1e-14) > sp.max() - 62; i = 0
    while i < len(on):
        j = i
        while j < len(on) and on[j] == on[i]: j += 1
        m = int(.12 * SR / HOP)
        if on[i] and (j - i) * HOP / SR < .25 and not on[max(0, i - m):i].any() and not on[j:j + m].any():
            g[:, max(0, i - 3):j + 3] = .004
        i = j
    hp = np.clip((f - 85) / 35, 0, 1); hp = hp * hp * (3 - 2 * hp)      # ниже голоса Леи (130+ Гц) ничего нет
    _, y = istft(Z * g * hp[:, None], SR, nperseg=N, noverlap=N - HOP)
    return y[N:N + len(x)].astype(np.float32), float(pick.mean())


def room(n):
    r = np.fft.rfft(np.random.default_rng(5).standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    r *= np.clip((f - 90) / 60, 0, 1) / np.sqrt(1 + (f / 350) ** 2) / np.sqrt(1 + (f / 4000) ** 4)
    y = np.fft.irfft(r, n); return (y / np.sqrt(np.mean(y ** 2)) * 10 ** (ROOM_DB / 20)).astype(np.float32)


def clean(x, bounds):
    out = np.zeros_like(x)
    for a, b in zip(bounds[:-1], bounds[1:]):
        i, j = int(a * SR), min(int(b * SR), len(x))
        y, q = denoise(x[i:j]); w = np.ones(len(y), np.float32); m = int(.012 * SR)
        w[:m] = np.linspace(0, 1, m); w[-m:] = np.linspace(1, 0, m); out[i:j] = y * w
        print(f"звук {a:5.2f}-{b:5.2f}: пауз под образец {q:.0%}")
    return np.clip(out if ROOM_DB is None else out + room(len(x)), -1, 1)
