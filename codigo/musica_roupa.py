"""Som de 'Roupa preta' (10 s, 72 BPM). Guitarra, piano, contrabaixo, violoncelo, cordas, harpa e celesta (mochi_real.py).

0.0 fim do miado do ciclo anterior | 0.85 salto | 1.45 POF na roupa | 1.9-3.3 rebola | 3.5-5.9 motor suave do aspirador, 5.0 suspiro
6.2 transformação (harpa e celesta) | 6.6 miado | 8.2 miado | 9.3 lençol | 9.78 miado (liga ao início)
"""
import os
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import RNG, SR, Mix, hp, lp, midi, sfx_meow, soft_hit
from mochi_real import Real, mix_down

TOTAL = 10.0
MEOWS = [6.6, 8.2, 9.78]
HIT = 1.45
DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, "..", "musica", "musica_roupa.wav")
BEAT = 60 / 72


def noise(d):
    return RNG.normal(0, 1, int(d * SR))


def whoosh(d, cut=1500):
    t = np.arange(int(d * SR)) / SR
    return lp(noise(d), cut) * np.sin(np.pi * t / d) ** 1.5 * 0.5


def cloth(d=0.14):
    """Roçar de tecido."""
    t = np.arange(int(d * SR)) / SR
    return hp(lp(noise(d), 2800), 500) * np.sin(np.pi * t / d) ** 2


def motor(d):
    t = np.arange(int(d * SR)) / SR
    hum = np.sin(2 * np.pi * 98 * t) * 0.35 + np.sin(2 * np.pi * 196 * t) * 0.12
    x = hum * (1 + 0.15 * np.sin(2 * np.pi * 15 * t)) + lp(noise(d), 700) * 0.5
    return x * np.minimum(t / 0.3, 1) * np.clip((d - t) / 0.4, 0, 1)


def sigh(d=0.5):
    """Motor a descair: o suspiro do aspirador."""
    t = np.arange(int(d * SR)) / SR
    f = 330 * np.exp(-t * 1.6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.sin(np.pi * t / d) ** 0.7 * 0.5


def build():
    r = Real(TOTAL)
    m = Mix(TOTAL)
    G = dict(b=43, c=[55, 59, 62], t=[55, 62, 67, 71])
    EM = dict(b=40, c=[52, 55, 59], t=[52, 59, 64, 67])
    C = dict(b=36, c=[55, 60, 64], t=[55, 60, 64, 67])
    D = dict(b=38, c=[54, 57, 62], t=[54, 62, 66, 69])
    bar = 3 * BEAT                                      # 4 acordes = 10 s certos, para o loop
    for i, ch in enumerate((G, EM, C, D)):
        a = i * bar
        r.chord(a, ch["c"], bar + 0.25, "slow", 40)
        r.note(a, ch["b"], bar, "bassbow", 56)
        r.note(a, ch["b"] + 12, bar, "cello", 44)
        r.note(a, ch["b"], 1.6, "piano", 52)
        for j, idx in enumerate((0, 1, 2, 3, 2, 1)):
            r.note(a + j * BEAT / 2, ch["t"][idx], 1.6, "guitar", 54)
    for t, n, d in [(0.0, 74, 0.8), (1.9, 76, 0.4), (2.32, 79, 0.4), (2.73, 76, 0.4), (3.15, 74, 0.6), (5.0, 67, 1.0),
                    (6.3, 71, 0.4), (6.67, 74, 0.4), (7.1, 79, 0.8), (7.9, 78, 0.6), (8.55, 76, 0.5), (9.15, 74, 0.7)]:
        r.note(t, n, d, "piano", 62)
    for i, n in enumerate([55, 62, 67, 69, 74, 79]):
        r.note(0.9 + i * 0.07, n, 0.7, "harp", 58)
        r.note(5.85 + i * 0.07, n + 2, 1.0, "harp", 62)
        r.note(9.3 + i * 0.07, n, 0.6, "harp", 48)
    for i, n in enumerate([86, 91, 95, 98]):
        r.note(6.2 + i * 0.15, n, 0.9, "celesta", 58)
    r.note(1.45, 31, 1.0, "pizz", 92)

    def sfx(x, t, g):
        m.add(x[:max(0, int((TOTAL - t) * SR))], t, g, "sfx")

    meow = sfx_meow()
    cut = int((TOTAL - MEOWS[-1]) * SR)
    sfx(meow[cut:], 0.0, 0.3)                            # o último miado completa-se no início
    for t0 in MEOWS[:-1]:
        sfx(meow, t0, 0.36)
    sfx(meow[:cut], MEOWS[-1], 0.3)
    sfx(whoosh(0.6), 0.85, 0.45)
    sfx(soft_hit(), HIT, 0.34)
    sfx(cloth(0.4), HIT, 0.5)
    for i in range(10):
        sfx(cloth(0.13), 1.9 + i * 0.15, 0.32 + 0.1 * (i % 2))
    sfx(motor(2.5), 3.45, 0.16)
    sfx(sigh(), 4.95, 0.3)
    sfx(whoosh(0.55, 900), 5.7, 0.35)
    sfx(soft_hit(), 6.3, 0.22)
    sfx(whoosh(0.65, 1100), 9.3, 0.8)
    return r, m



def main():
    r, m = build()
    mix_down(r.render(), m.bus["sfx"], OUT, TOTAL, wet=0.2, fade=0.02)

    def lufs():
        e = subprocess.run(["ffmpeg", "-hide_banner", "-i", OUT, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        return float(e.rsplit("I:", 1)[1].split("LUFS")[0])

    sr, y = wavfile.read(OUT)
    y = y.astype(np.float64)
    g = 10 ** ((-17.0 - lufs()) / 20)
    peak = np.max(np.abs(y)) * g
    if peak > 31000:                                     # limitador suave para os picos
        y = np.tanh(y * g / 31000) * 31000
    else:
        y = y * g
    wavfile.write(OUT, sr, y.astype(np.int16))
    print(os.path.abspath(OUT), lufs(), "LUFS")


if __name__ == "__main__":
    main()
