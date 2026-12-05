"""Som de 'Mochi contra o banho' (10 s). Suave e calmo: piano, cordas, pizzicato, celesta, violoncelo.

0-1.9 cambaleio (resto do miado do fim) | 1.9-3.1 suspense | 3.1 salto (harpa) | 4.0 agarra o varão | 5.2 cambalhota, 5.9 aterra
6.0 vitória (celesta) | 7.15 pato salta | 7.55 QUAC | 7.8-9.0 chuveiro, miado triste 8.2 | 9.0 sacode | 9.45 salta (harpa, volta ao início)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [8.2, 9.78]


def quack(dur=0.2):
    """Apito macio de pato de borracha."""
    t = np.arange(int(dur * SR)) / SR
    f = 620 - 220 * (t / dur) + 25 * np.sin(2 * np.pi * 30 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 7))
    return lp(x, 2200) * np.sin(np.pi * t / dur) ** 0.6 * 0.5


def water(dur, low=900, high=6000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = hp(lp(RNG.normal(0, 1, n), high), low)
    return x * np.minimum(t / 0.08, 1) * np.clip((dur - t) / 0.25, 0, 1) * (0.85 + 0.15 * np.sin(2 * np.pi * 13 * t))


def blub(f):
    t = np.arange(int(0.12 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 2.5 * t / 0.12)) / SR) * np.sin(np.pi * t / 0.12) ** 2


def build():
    m = Mix(TOTAL)
    GM9 = [55, 58, 62, 69]
    CM = [48, 55, 58, 63]
    EB = [51, 55, 58, 62]
    DSUS = [50, 55, 57, 62]

    bed(m, 0.0, 1.9, GM9, 43, [55, 62, 67, 69], step=0.4, gain=0.8)
    for i, d in enumerate([8, 7, 8, 7]):
        m.add(pizz(midi(deg(d)), 0.5), 0.4 * i + 0.2, 0.24)
    m.add(sfx_meow()[int(0.22 * SR):], 0.0, 0.4, "sfx")     # resto do miado do fim do ciclo

    m.add(strings([50, 57, 62], 1.25, 900), 1.9, 0.2)
    m.add(cello(midi(38), 1.2), 1.9, 0.2)
    for t, d in [(1.95, 0), (2.3, 1), (2.6, 2), (2.78, 3), (2.93, 4)]:
        m.add(pizz(midi(deg(d)), 0.5), t, 0.32)

    m.add(harp_gliss([55, 62, 67, 69, 74, 79], 0.1, 0.8), 3.1, 0.24)
    m.add(soft_hit(), 4.0, 0.32, "sfx")
    bed(m, 4.0, 5.2, CM, 36, [60, 63, 67, 70], step=0.45, gain=0.7)
    for i in range(4):
        m.add(pizz(midi(deg(5 + i % 2)), 0.3), 4.25 + 0.225 * i, 0.2)

    m.add(harp_gliss([79, 74, 69, 67, 62], 0.12, 0.7), 5.2, 0.2)
    m.add(soft_hit(), 5.9, 0.36, "sfx")
    bed(m, 6.0, 7.1, EB, 39, [63, 67, 70, 74], step=0.35, gain=0.8)
    for i, d in enumerate([10, 12, 13, 15]):
        m.add(celesta(midi(deg(d)), 0.9), 6.05 + 0.16 * i, 0.15, "sfx")

    m.add(strings([50, 57], 0.8, 800), 7.05, 0.15)
    m.add(pizz(midi(deg(3)), 0.4), 7.15, 0.35, "sfx")
    m.add(quack(), 7.55, 0.4, "sfx")
    m.add(pizz(midi(43), 0.3), 7.68, 0.4, "sfx")

    m.add(water(1.35), 7.8, 0.17, "sfx")
    m.add(soft_hit(), 7.95, 0.3, "sfx")
    bed(m, 7.9, 9.0, CM, 36, [60, 63, 67], step=0.55, gain=0.6)
    for t, n, d in [(8.0, 55, 0.4), (8.4, 51, 0.4), (8.75, 50, 0.4)]:
        m.add(cello(midi(n), d), t, 0.3)
    m.add(lp(sfx_meow(), 1800), 8.2, 0.45, "sfx")
    for i in range(6):
        m.add(water(0.1, 1500, 5000), 9.02 + 0.07 * i, 0.15, "sfx")
        m.add(blub(330 + 70 * (i % 3)), 9.04 + 0.07 * i, 0.08, "sfx")

    bed(m, 9.4, 10.0, DSUS, 38, [62, 67], step=0.4, gain=0.65)
    m.add(harp_gliss([62, 67, 69, 74, 79], 0.07, 0.5), 9.45, 0.2)
    m.add(sfx_meow()[:int(0.22 * SR)] * np.linspace(1, 0, int(0.22 * SR)) ** 0.3, 9.78, 0.4, "sfx")

    for t, f in [(0.7, 300), (1.4, 420), (2.8, 260), (3.6, 380), (4.7, 320), (6.7, 440), (9.6, 350)]:
        m.add(blub(f), t, 0.06, "sfx")
    return m


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_banho.wav")
    render_soft(build(), out, TOTAL, fade=0.04)
    sr, y = wavfile.read(out)
    wavfile.write(out, sr, (y * 10 ** (-1.9 / 20)).astype(np.int16))
    print(os.path.abspath(out))
