"""Som de 'Mochi e a porta' (10 s, Sol menor, escala In em Ré). Suave e lento: piano, cordas e baixo.

0-2.0   a porta fecha (0.25, pancada suave) | 2.0-4.4 o Mochi faz de vítima: piano triste, violoncelo | miados 2.4 e 3.6
4.4-6.0 bate à porta (toc toc, pizzicatos graves) | miado 5.4 | 6.0-6.8 a porta abre (rangido)
6.0-9.6 'agora não quero': calmo, presunçoso, celesta | 9.6-10 a porta fecha outra vez (liga ao início)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [2.4, 3.6, 5.4]
m = Mix(TOTAL)

GM9 = [55, 58, 62, 69]
CM = [48, 55, 58, 63]
EBMAJ7 = [51, 55, 58, 62]
DSUS = [50, 55, 57, 62]
ARP_G = [55, 62, 65, 70, 69, 65]
ARP_C = [48, 55, 58, 63, 62, 58]
ARP_EB = [51, 58, 62, 67, 65, 62]
ARP_D = [50, 57, 62, 67, 69, 62]


def creak(dur=0.8):
    """Rangido de porta: serra filtrada com a altura a subir e a tremer."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 180 + 220 * (t / dur) ** 0.8 + 18 * np.sin(2 * np.pi * 11 * t) + RNG.normal(0, 3, n).cumsum() * 0.02
    ph = np.cumsum(f) / SR
    x = 2 * (ph % 1) - 1
    x = lp(x, 1400) * np.sin(np.pi * t / dur) ** 0.7
    return x * 0.6


def knock():
    """Toc na madeira: pizzicato grave com um estalido."""
    p = pizz(midi(40), 0.3) * 0.9
    k = lp(RNG.normal(0, 1, int(0.03 * SR)) * np.linspace(1, 0, int(0.03 * SR)), 900) * 0.3
    p[:len(k)] += k
    return p


# 0-2.0: a porta fecha
m.add(soft_hit(), 0.25, 0.4, "sfx")
m.add(strings([55, 62, 65], 1.8, 1100), 0.0, 0.14)
bed(m, 0.0, 2.0, GM9, 43, ARP_G, step=1.0, gain=0.8)

# 2.0-4.4: a vítima
bed(m, 2.0, 4.4, CM, 36, ARP_C, step=1.2, gain=0.9)
for t, d in [(2.2, 10), (2.9, 8), (3.5, 7), (4.0, 5)]:
    m.add(piano(midi(deg(d)), 1.6, 0.55), t, 0.26)
m.add(cello(midi(51), 1.6), 2.2, 0.18)
m.add(sfx_meow(), MEOWS[0], 0.45, "sfx")
m.add(sfx_meow(), MEOWS[1], 0.5, "sfx")

# 4.4-6.0: toc toc
bed(m, 4.4, 6.0, EBMAJ7, 39, ARP_EB, step=1.0, gain=0.8)
for t in (4.6, 5.0):
    m.add(knock(), t, 0.5, "sfx")
m.add(sfx_meow(), MEOWS[2], 0.55, "sfx")

# 6.0-6.8: a porta abre
m.add(creak(0.8), 6.0, 0.35, "sfx")
m.add(strings([62, 67, 70], 1.0, 1000), 6.0, 0.12)
bed(m, 6.0, 9.6, DSUS, 38, ARP_D, step=2.0, gain=0.75)
for t, d in [(6.9, 12), (7.6, 10), (8.4, 12), (9.0, 8)]:
    m.add(piano(midi(deg(d)), 1.4, 0.55), t, 0.23)
m.add(celesta(midi(deg(15)), 1.2), 7.0, 0.1, "sfx")
m.add(celesta(midi(deg(13)), 1.2), 8.6, 0.09, "sfx")

# 9.6-10: a porta começa a fechar outra vez (a pancada é em 0.25)
bed(m, 9.6, 10.0, GM9, 43, ARP_G, step=1.2, gain=0.7)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_porta.wav")
    render_soft(m, out, TOTAL)
    sr, y = wavfile.read(out)                      # ganho para ~-17 LUFS
    wavfile.write(out, sr, (y * 10 ** (-3.4 / 20)).astype(np.int16))
    print(os.path.abspath(out))
