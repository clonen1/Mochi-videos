"""Som de 'Mochi contra a neve' (10 s, Sol menor, escala In em Ré). Suave e lento: piano, cordas, pizzicato, celesta.

0-2.0 exige sair (miados 9.8 e 1.0) | 2.0-3.55 suspense: pizzicatos da patinha | 3.6 choque (neve a ranger)
4.2 salta | 4.55-5.3 sacode o corpo | 5.3-7.0 'cancelado' (violoncelo digno) | 7.35 porta fecha | 7.75 miado atrás da porta
8.2 porta abre (rangido e harpa) | 8.9 celesta com esperança | 9.8 miado que continua no início (loop)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [1.0, 7.75, 9.8]


def creak(dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 190 + 200 * (t / dur) ** 0.8 + 16 * np.sin(2 * np.pi * 11 * t)
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return lp(x, 1200) * np.sin(np.pi * t / dur) ** 0.7 * 0.5


def crunch(dur=0.35):
    """Neve a ranger: grãos de ruído filtrado."""
    n = int(dur * SR)
    out = np.zeros(n)
    g = int(0.018 * SR)
    for i in range(26):
        a = int(RNG.uniform(0, 1) ** 1.3 * (n - g))
        out[a:a + g] += RNG.normal(0, 1, g) * np.hanning(g) * RNG.uniform(0.4, 1.0)
    return hp(lp(out, 4200), 700) * 0.5


def build():
    m = Mix(TOTAL)
    GM9 = [55, 58, 62, 69]
    CM = [48, 55, 58, 63]
    EB = [51, 55, 58, 62]
    DSUS = [50, 55, 57, 62]

    # 0-2.0: exige sair
    bed(m, 0.0, 2.0, GM9, 43, [55, 62, 67, 69], step=0.5, gain=0.8)
    for i, d in enumerate([5, 7, 8, 10]):
        m.add(pizz(midi(deg(d)), 0.5), 0.25 + 0.5 * i, 0.2)
    m.add(sfx_meow(), 1.0, 0.45, "sfx")
    m.add(sfx_meow()[int(0.2 * SR):], 0.0, 0.45, "sfx")      # resto do miado do fim do ciclo

    # 2.0-3.55: suspense
    m.add(strings([50, 57, 62], 1.65, 900), 2.0, 0.2)
    m.add(cello(midi(38), 1.6), 2.0, 0.18)
    for t, d in [(2.05, 0), (2.45, 1), (2.85, 2), (3.1, 3), (3.3, 4)]:
        m.add(pizz(midi(deg(d)), 0.5), t, 0.32)

    # 3.6: choque
    m.add(crunch(), 3.5, 0.6, "sfx")
    m.add(soft_hit(), 3.6, 0.4, "sfx")
    m.add(strings([67, 68, 74], 0.9, 1800), 3.6, 0.2)
    bed(m, 3.6, 5.3, CM, 36, [60, 63, 67, 70], step=0.85, gain=0.6)

    # 4.2-5.3: salto e sacudidela
    for i in range(7):
        m.add(pizz(midi(deg(10 + (i % 2) * 2)), 0.25), 4.57 + i * 0.105, 0.24, "sfx")
    m.add(crunch(0.18), 4.22, 0.4, "sfx")

    # 5.3-7.0: cancelado
    bed(m, 5.3, 7.3, EB, 39, [51, 58, 62, 67], step=0.8, gain=0.8)
    for t, d, du in [(5.45, 3, 0.5), (5.95, 2, 0.5), (6.45, 0, 1.0)]:
        m.add(cello(midi(deg(d, 50)), du), t, 0.34)
        m.add(piano(midi(deg(d)), 1.2, 0.6), t, 0.26)
    for t in (6.32, 6.57, 6.82):
        m.add(pizz(midi(43), 0.25), t, 0.3, "sfx")

    # 7.0-8.2: porta fecha, silêncio, miado
    m.add(creak(0.4), 6.98, 0.25, "sfx")
    m.add(soft_hit(), 7.38, 0.45, "sfx")
    m.add(strings([55, 62], 0.9, 700), 7.4, 0.12)
    m.add(lp(sfx_meow(), 900), 7.75, 0.6, "sfx")             # abafado pela porta

    # 8.2-9.4: abre com esperança
    m.add(creak(0.5), 8.2, 0.3, "sfx")
    m.add(harp_gliss([62, 67, 69, 74, 79, 81], 0.07, 0.9), 8.35, 0.2)
    bed(m, 8.4, 9.45, DSUS, 38, [62, 67, 69, 74], step=0.5, gain=0.7)
    for i, d in enumerate([10, 12, 13, 15]):
        m.add(celesta(midi(deg(d)), 0.9), 8.85 + 0.15 * i, 0.13, "sfx")

    # 9.5-10: continua a nevar, exige sair outra vez
    bed(m, 9.5, 10.0, GM9, 43, [55, 62], step=0.5, gain=0.7)
    m.add(sfx_meow(), 9.8, 0.45, "sfx")

    # vento suave, em ciclo
    n = int(TOTAL * SR)
    t = np.arange(n) / SR
    wind = lp(RNG.normal(0, 1, n), 500) * (0.7 + 0.3 * np.sin(2 * np.pi * t / TOTAL * 2))
    ramp = int(0.03 * SR)
    wind[:ramp] *= np.linspace(0, 1, ramp)
    wind[-ramp:] *= np.linspace(1, 0, ramp)
    m.add(wind, 0.0, 0.07, "sfx")
    return m


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_neve.wav")
    render_soft(build(), out, TOTAL, fade=0.04)
    sr, y = wavfile.read(out)                      # ganho para ~-17 LUFS
    wavfile.write(out, sr, (y * 10 ** (-1.9 / 20)).astype(np.int16))
    print(os.path.abspath(out))
