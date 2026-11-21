"""Som de 'Mochi e os pássaros' (10 s, Sol menor, escala In em Ré). Suave e lento: piano, cordas e baixo.

0-2.0   pássaro chega à janela (piares) | o Mochi treme, os dentes batem (tec-tec-tec discreto)
2.0-4.5 chegam mais pássaros, o tremor aumenta, cordas em tensão
4.5-6.0 'plano de ataque': pizzicatos | 6.25 salta e bate no vidro (pancada suave + tilintar) | 7.6 miado triste
6.5-9.4 o vidro ganhou: calmo, piares tranquilos | 9.7-10 volta o tremor (liga ao início)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, bell, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
MEOWS = [7.6]
m = Mix(TOTAL)

GM9 = [55, 58, 62, 69]
CM = [48, 55, 58, 63]
EBMAJ7 = [51, 55, 58, 62]
DSUS = [50, 55, 57, 62]
ARP_G = [55, 62, 65, 70, 69, 65]
ARP_C = [48, 55, 58, 63, 62, 58]
ARP_EB = [51, 58, 62, 67, 65, 62]
ARP_D = [50, 57, 62, 67, 69, 62]


def chirp(f0, dur=0.14):
    """Pio curto: seno a subir de tom, com um leve tremor."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.35 * (t / dur) ** 0.7) * (1 + 0.02 * np.sin(2 * np.pi * 40 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 1.2


def tweet(t0, base=deg(15), gain=0.12):
    for i, (dt, d) in enumerate([(0.0, 0), (0.17, 2), (0.34, 1)]):
        m.add(chirp(midi(base) * [1, 1.2, 1.12][i]), t0 + dt, gain, "sfx")


def chatter(t0, t1, g=0.10):
    """Tec-tec-tec dos dentes a 5 Hz (coincide com a abertura da boca no vídeo)."""
    t = t0
    while t < t1:
        n = int(0.025 * SR)
        k = hp(lp(RNG.normal(0, 1, n) * np.linspace(1, 0, n), 4000), 1500)
        m.add(k, t, g, "sfx")
        m.add(pizz(midi(79), 0.08), t, g * 0.6, "sfx")
        t += 0.2


# 0-2.0: um pássaro na janela
bed(m, 0.0, 2.0, GM9, 43, ARP_G, step=0.8, gain=0.8)
tweet(0.55)
chatter(0.05, 2.0)

# 2.0-4.5: mais pássaros, o tremor cresce
bed(m, 2.0, 4.5, CM, 36, ARP_C, step=0.8, gain=0.9)
m.add(strings([60, 67, 70], 2.4, 1200), 2.0, 0.12)
tweet(2.45, deg(14))
tweet(3.1, deg(16), 0.10)
chatter(2.05, 4.5, 0.12)

# 4.5-6.0: plano de ataque
bed(m, 4.5, 6.0, EBMAJ7, 39, ARP_EB, step=0.5, gain=0.9)
m.add(strings([63, 67, 70], 1.8, 1000), 4.5, 0.14)
for t in (5.0, 5.25, 5.5, 5.75):
    m.add(pizz(midi(deg(8) - 12), 0.3), t, 0.2, "sfx")
chatter(4.5, 6.0, 0.12)

# 6.25: bate no vidro
m.add(soft_hit(), 6.25, 0.45, "sfx")
m.add(bell(midi(deg(15)), 0.5, 0.4), 6.27, 0.14, "sfx")
m.add(harp_gliss([79, 74, 70, 67], 0.05, 1.0), 6.35, 0.1)

# 6.5-9.4: o vidro ganhou
bed(m, 6.5, 9.4, DSUS, 38, ARP_D, step=1.5, gain=0.75)
for t, d in [(6.9, 10), (7.8, 8), (8.6, 7)]:
    m.add(piano(midi(deg(d)), 1.4, 0.55), t, 0.22)
m.add(sfx_meow(), MEOWS[0], 0.32, "sfx")
tweet(7.0, deg(15), 0.09)
tweet(8.4, deg(14), 0.09)
m.add(celesta(midi(deg(13)), 1.2), 8.9, 0.09, "sfx")

# 9.4-10: outro pássaro, volta o tremor
bed(m, 9.4, 10.0, GM9, 43, ARP_G, step=1.2, gain=0.7)
chatter(9.65, 10.0)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_passaros.wav")
    render_soft(m, out, TOTAL)
    sr, y = wavfile.read(out)                      # ganho para ~-17 LUFS
    wavfile.write(out, sr, (y * 10 ** (-3.4 / 20)).astype(np.int16))
    print(os.path.abspath(out))
