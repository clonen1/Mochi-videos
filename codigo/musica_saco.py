"""Som de 'Mochi e o saco' (10 s, Sol menor, escala In em Ré). Suave e lento: piano, cordas e baixo.

0-2.0   o saco amachuca (CRRR) e o Mochi levanta as orelhas: cordas em tensão
2.0     corre para o saco (harpa) | 2.6 miado | 3.4 o saco vai para a cabeça (pizzicato)
3.8-5.8 anda às cegas com o saco (restolhar suave) | 5.0 bate no vaso (pancada macia)
5.8     o saco desce, cara feliz (harpa + celesta) | 6.2-9.4 'paz total' (calmo) | 7.2 miado
9.5     outro saco amachuca (liga ao início, loop)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [2.6, 7.2]
m = Mix(TOTAL)

GM9 = [55, 58, 62, 69]
EBMAJ7 = [51, 55, 58, 62]
DSUS = [50, 55, 57, 62]
CM = [48, 55, 58, 63]
ARP_G = [55, 62, 65, 70, 69, 65]
ARP_EB = [51, 58, 62, 67, 65, 62]
ARP_D = [50, 57, 62, 67, 69, 62]
ARP_C = [48, 55, 58, 63, 62, 58]


def crinkle(dur=1.0, dens=1.0):
    """Saco de papel a amachucar: estalidos curtos filtrados."""
    n = int(dur * SR)
    x = np.zeros(n)
    t = 0.0
    while t < dur - 0.05:
        i = int(t * SR)
        L = int(RNG.uniform(0.004, 0.02) * SR)
        x[i:i + L] += RNG.normal(0, 1, L) * np.linspace(1, 0, L) * RNG.uniform(0.3, 1.0)
        t += RNG.uniform(0.012, 0.07) / dens
    env = np.sin(np.pi * np.arange(n) / n) ** 0.6
    return hp(lp(x, 7000), 1800) * env * 0.9


# 0-2.0: CRRR, orelhas em pé
m.add(crinkle(0.9), 0.0, 0.55, "sfx")
m.add(strings([55, 62, 70], 2.0, 1300), 0.0, 0.15)
m.add(cello(midi(43), 2.0), 0.0, 0.2)
bed(m, 0.0, 2.0, GM9, 43, ARP_G, step=1.0, gain=0.85)

# 2.0: corre para o saco
m.add(harp_gliss([67, 70, 74, 79], 0.05, 1.0), 2.05, 0.2)
m.add(crinkle(0.5, 0.8), 2.1, 0.3, "sfx")
bed(m, 2.0, 3.8, CM, 36, ARP_C, step=0.9, gain=0.9)
m.add(sfx_meow(), MEOWS[0], 0.45, "sfx")
m.add(pizz(midi(deg(12)), 0.3), 3.45, 0.25, "sfx")     # o saco vai para a cabeça
m.add(crinkle(0.5), 3.4, 0.5, "sfx")

# 3.8-5.8: às cegas
bed(m, 3.8, 5.8, EBMAJ7, 39, ARP_EB, step=1.0, gain=0.9)
for t in (4.1, 4.6, 5.3):
    m.add(crinkle(0.35, 0.6), t, 0.22, "sfx")
m.add(soft_hit(), 5.0, 0.3, "sfx")                      # bate no vaso
m.add(pizz(midi(deg(9)), 0.3), 5.05, 0.2, "sfx")

# 5.8: cara à mostra, paz total
m.add(crinkle(0.4, 0.7), 5.8, 0.3, "sfx")
m.add(harp_gliss([67, 70, 74, 79], 0.05, 1.0), 5.85, 0.17)
bed(m, 5.8, 9.4, DSUS, 38, ARP_D, step=2.0, gain=0.8)
for t, d in [(6.3, 12), (7.0, 10), (7.8, 8), (8.6, 10)]:
    m.add(piano(midi(deg(d)), 1.4, 0.6), t, 0.24)
m.add(celesta(midi(deg(15)), 1.2), 6.0, 0.09, "sfx")
m.add(sfx_meow(), MEOWS[1], 0.3, "sfx")

# 9.4-10: outro saco, volta ao início
bed(m, 9.4, 10.0, GM9, 43, ARP_G, step=1.2, gain=0.7)
m.add(crinkle(0.5), 9.5, 0.45, "sfx")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_saco.wav")
    render_soft(m, out, TOTAL)
    sr, y = wavfile.read(out)                      # ganho para ~-17 LUFS
    wavfile.write(out, sr, (y * 10 ** (-3.4 / 20)).astype(np.int16))
    print(os.path.abspath(out))
