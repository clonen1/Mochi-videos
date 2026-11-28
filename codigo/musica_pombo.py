"""Som de 'Mochi e o pombo' (10 s, Sol menor, escala In em Ré). Suave: piano, cordas, violoncelo e pizzicato.

0-2.0 susto e rivalidade | 2.0-4.0 ameaças (miados 2.4 e 3.2, bocejo) | 4.0-5.0 balanço, salto e asas
5.0-6.4 vitória calma, celesta | 6.4-7.25 o pombo volta | 7.25-9.3 triunfo do pombo | 9.3-10 volta ao início
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [0.15, 2.4, 3.2, 8.75]
m = Mix(TOTAL)

GM9 = [55, 58, 62, 69]
CM = [48, 55, 58, 63]
EBMAJ7 = [51, 55, 58, 62]
DSUS = [50, 55, 57, 62]
ARP_G = [55, 62, 65, 70, 69, 65]
ARP_C = [48, 55, 58, 63, 62, 58]
ARP_EB = [51, 58, 62, 67, 65, 62]
ARP_D = [50, 57, 62, 67, 69, 62]


def coo(dur=0.55, base=50):
    """Arrulho: voz redonda e grave com um 'r' a tremer."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = midi(base) * 2 * (1 + 0.10 * np.sin(np.pi * u) - 0.05 * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.28 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    trem = 1 - 0.55 * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) * np.clip(1 - u * 1.6, 0, 1)
    return lp(x, 1500) * trem * np.sin(np.pi * u) ** 0.8 * 0.6


def flaps(dur, rate=6.4):
    """Bater de asas: sopros curtos de ruído filtrado."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.clip(np.sin(2 * np.pi * rate / 2 * t) ** 2, 0, 1) ** 3
    x = lp(hp(RNG.normal(0, 1, n), 250), 1900)
    return x * env * np.minimum(t / 0.04, 1) * np.clip((dur - t) / 0.15, 0, 1) * 0.55


def phrase(notes, gain=0.25, vel=0.55):
    for t, d in notes:
        m.add(piano(midi(deg(d)), 1.4, vel), t, gain)


# 0-2.0: quem é este no meu lugar?
bed(m, 0.0, 2.0, GM9, 43, ARP_G, step=1.0, gain=0.85)
for t, nt in [(0.05, 67), (0.3, 63), (0.55, 62)]:
    m.add(pizz(midi(nt), 0.7), t, 0.3)
m.add(sfx_meow(), MEOWS[0], 0.4, "sfx")
m.add(coo(0.6), 1.2, 0.4, "sfx")

# 2.0-4.0: ameaças
bed(m, 2.0, 4.0, CM, 36, ARP_C, step=1.0, gain=0.85)
for i, t in enumerate([2.1, 2.6, 3.05]):
    m.add(cello(midi(48 + 2 * i + (i == 2)), 0.5), t, 0.2)
m.add(sfx_meow(), MEOWS[1], 0.5, "sfx")
m.add(sfx_meow(), MEOWS[2], 0.55, "sfx")
phrase([(3.45, 8), (3.75, 5)], 0.2)

# 4.0-5.0: balanço, salto, asas
bed(m, 4.0, 5.0, EBMAJ7, 39, ARP_EB, step=1.0, gain=0.75)
for i, t in enumerate([4.05, 4.18, 4.3, 4.4]):
    m.add(pizz(midi([51, 55, 58, 62][i]), 0.4), t, 0.3)
m.add(harp_gliss([55, 58, 62, 67, 69, 70, 74], 0.045, 0.9), 4.45, 0.2)
m.add(flaps(1.0), 4.55, 0.5, "sfx")
m.add(soft_hit(), 4.85, 0.3, "sfx")

# 5.0-6.4: vitória
bed(m, 5.0, 6.4, GM9, 43, ARP_G, step=0.7, gain=0.85)
phrase([(5.1, 10), (5.55, 12), (6.0, 13)], 0.22)
m.add(celesta(midi(deg(15)), 1.2), 5.15, 0.11, "sfx")
m.add(celesta(midi(deg(13)), 1.0), 5.8, 0.09, "sfx")

# 6.4-7.25: o pombo volta
bed(m, 6.4, 7.25, DSUS, 38, ARP_D, step=1.0, gain=0.65)
m.add(flaps(0.9), 6.4, 0.5, "sfx")
for i, t in enumerate([6.45, 6.7, 6.93]):
    m.add(pizz(midi([69, 67, 63][i]), 0.5), t, 0.25)

# 7.25-9.3: triunfo do pombo
m.add(soft_hit(), 7.22, 0.38, "sfx")
bed(m, 7.25, 9.3, EBMAJ7, 39, ARP_EB, step=1.0, gain=0.85)
m.add(coo(0.4), 7.65, 0.3, "sfx")
m.add(coo(0.7, 52), 8.3, 0.45, "sfx")
phrase([(7.7, 8), (8.15, 10), (8.6, 12)], 0.2)
m.add(celesta(midi(deg(15)), 1.2), 8.35, 0.1, "sfx")
m.add(sfx_meow(), MEOWS[3], 0.35, "sfx")

# 9.3-10: volta tudo ao início
bed(m, 9.3, 10.0, DSUS, 38, ARP_D, step=1.2, gain=0.65)
m.add(flaps(0.5), 9.32, 0.45, "sfx")
for t, nt in [(9.35, 62), (9.55, 65), (9.78, 67)]:
    m.add(pizz(midi(nt), 0.5), t, 0.24)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_pombo.wav")
    render_soft(m, out, TOTAL)
    sr, y = wavfile.read(out)                      # ganho para ~-17 LUFS
    wavfile.write(out, sr, (y * 10 ** (-3.4 / 20)).astype(np.int16))
    print(os.path.abspath(out))
