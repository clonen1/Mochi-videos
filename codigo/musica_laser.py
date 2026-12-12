"""Som de 'Mochi e o ponto vermelho' (10 s). Lento e suave: piano, cordas, contrabaixo, violoncelo, pizzicato e celesta.

0-1.8 caça (passinhos em pizzicato) | 1.8 salto (harpa) | 2.25 escorrega | 3.1 TUM (parede) | 3.45 miado queixoso
3.9-5.0 o ponto aproxima-se | 5.0 pousa no nariz (celesta, silêncio tenso) | 6.2 PLAF | 6.7 revelação
7.05-8.9 o pombo ri (arrulhos) | 8.45 miado | 9.3-10 volta à caça (liga ao início)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [3.45, 8.45]

GM9 = [55, 58, 62, 69]
CM = [48, 55, 58, 63]
EB = [51, 55, 58, 62]
DSUS = [50, 55, 57, 62]


def coo(dur=0.3, base=50):
    """Arrulho curto: serve de gargalhada do pombo."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = midi(base) * 2 * (1 + 0.14 * np.sin(np.pi * u) - 0.07 * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    trem = 1 - 0.5 * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t))
    return lp(x, 1500) * trem * np.sin(np.pi * u) ** 0.8 * 0.6


def swish(dur, low=300, high=2600):
    """Sopro macio (salto, escorregadela)."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    return hp(lp(RNG.normal(0, 1, n), high), low) * np.sin(np.pi * t / dur) ** 2 * 0.5


def build():
    m = Mix(TOTAL)

    bed(m, 0.0, 1.8, GM9, 43, [55, 62, 65, 69], step=0.9, gain=0.85)
    for i, t in enumerate([0.02, 0.5, 1.0, 1.25, 1.45, 1.62]):     # passinhos
        m.add(pizz(midi([55, 58, 55, 62, 63, 65][i]), 0.45), t, 0.34)
    for i in range(6):                                             # abanar o rabo
        m.add(swish(0.1, 700, 2400), 1.1 + 0.1 * i, 0.09, "sfx")

    m.add(harp_gliss([55, 62, 67, 69, 74, 79], 0.06, 0.7), 1.8, 0.23)
    m.add(celesta(midi(deg(13)), 0.6), 2.0, 0.12, "sfx")
    m.add(soft_hit(), 2.25, 0.25, "sfx")
    m.add(swish(0.45), 2.25, 0.3, "sfx")
    m.add(strings([48, 55, 58], 1.0, 900), 2.2, 0.16)
    m.add(swish(0.45, 400, 3000), 2.65, 0.25, "sfx")
    for i, t in enumerate([2.65, 2.8, 2.94]):
        m.add(pizz(midi([60, 63, 67][i]), 0.4), t, 0.3)

    m.add(soft_hit(), 3.1, 0.5, "sfx")
    m.add(cello(midi(38), 0.8), 3.1, 0.3)
    for i in range(4):
        m.add(celesta(midi(deg([13, 12, 11, 10][i])), 0.6), 3.2 + 0.11 * i, 0.09, "sfx")
    m.add(lp(sfx_meow(), 2000), MEOWS[0], 0.4, "sfx")

    bed(m, 3.9, 5.0, CM, 36, [60, 63, 67, 70], step=0.55, gain=0.75)
    for i, t in enumerate([4.0, 4.3, 4.6, 4.8]):
        m.add(pizz(midi(deg(5 + i)), 0.4), t, 0.24)

    m.add(celesta(midi(deg(15)), 1.4), 5.0, 0.17, "sfx")           # pousa no nariz
    m.add(strings([50, 57, 62, 63], 1.35, 1000), 5.0, 0.18)
    m.add(cello(midi(38), 1.3), 5.0, 0.2)
    for i, t in enumerate([5.4, 5.7, 5.9]):
        m.add(pizz(midi(62 + i), 0.3), t, 0.2)

    m.add(swish(0.18, 600, 3500), 6.02, 0.3, "sfx")
    m.add(soft_hit(), 6.2, 0.45, "sfx")
    m.add(pizz(midi(43), 0.6), 6.2, 0.4, "sfx")

    m.add(harp_gliss([62, 67, 69, 74, 79, 81], 0.055, 0.8), 6.68, 0.24)
    bed(m, 6.95, 8.1, EB, 39, [63, 67, 70, 74], step=0.55, gain=0.85)
    for i, t in enumerate([7.1, 7.3, 7.48, 7.66]):
        m.add(coo(0.19, 52 - i), t, 0.42, "sfx")
    m.add(coo(0.4, 49), 7.86, 0.36, "sfx")

    bed(m, 8.1, 9.25, CM, 36, [60, 63, 67], step=0.55, gain=0.75)
    m.add(coo(0.25, 50), 8.15, 0.25, "sfx")
    m.add(lp(sfx_meow(), 1800), MEOWS[1], 0.42, "sfx")
    m.add(celesta(midi(deg(13)), 1.0), 8.2, 0.09, "sfx")

    bed(m, 9.25, 10.0, DSUS, 38, [62, 67], step=0.5, gain=0.65)
    for t, n in [(9.3, 62), (9.55, 58), (9.8, 57)]:
        m.add(pizz(midi(n), 0.45), t, 0.28)
    return m


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_laser.wav")
    render_soft(build(), out, TOTAL, fade=0.04)
    sr, y = wavfile.read(out)
    wavfile.write(out, sr, (y * 10 ** (-0.9 / 20)).astype(np.int16))
    print(os.path.abspath(out))
