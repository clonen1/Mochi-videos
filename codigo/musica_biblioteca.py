"""Som de 'O espirro na biblioteca' (10 s, Sol menor, escala In em Ré). Suave: piano, cordas, pizzicato, celesta.

0.55 e 3.65 'chiu' | 0-4.4 o espirro sobe (inspirações) | 4.65-5.35 tensão presa | 5.5 alívio (harpa e suspiro)
7.2-7.75 o pombo inspira | 7.8 ATCHIM e folhas | 8.5 'chiu' do Mochi | 9.0-10 pena a descer (liga ao início)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         soft_hit, strings)

TOTAL = 10.0
SNEEZE = 7.8
GAIN_DB = 2.8


def shush(dur=0.55):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.minimum(t / 0.06, 1) * np.clip((dur - t) / 0.22, 0, 1)
    return hp(lp(RNG.normal(0, 1, n), 6500), 2200) * env * 0.5


def inhale(dur=0.4, f0=380, f1=680):
    """'Ah...': voz suave a subir, com ar."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = lp(sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 6)), 1500) * 0.6 + hp(lp(RNG.normal(0, 1, n), 2800), 600) * 0.2
    return x * np.sin(np.pi * (t / dur) ** 0.8) ** 1.2


def sneeze():
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    noise = hp(lp(RNG.normal(0, 1, n), 5200), 350) * np.minimum(t / 0.008, 1) * np.exp(-t * 7)
    f = 640 * np.exp(-t * 2.6) + 190
    ph = 2 * np.pi * np.cumsum(f) / SR
    voice = lp(sum(np.sin(k * ph) / k for k in range(1, 7)), 1900) * np.minimum(t / 0.03, 1) * np.exp(-t * 6)
    return noise * 0.8 + voice * 0.55


def rustle(dur=1.9):
    """Folhas a esvoaçar: pequenos grãos de ruído."""
    n = int(dur * SR)
    out = np.zeros(n)
    g = int(0.045 * SR)
    for _ in range(70):
        a = int(RNG.uniform(0, 1) ** 1.5 * (n - g))
        out[a:a + g] += RNG.normal(0, 1, g) * np.hanning(g) * RNG.uniform(0.2, 1.0) * (1 - a / n)
    return hp(lp(out, 5500), 1200) * 0.5


def build():
    m = Mix(TOTAL)
    GM9 = [55, 58, 62, 69]
    CM = [48, 55, 58, 63]
    EB = [51, 55, 58, 62]
    DSUS = [50, 55, 57, 62]

    # 0-1.7: o espirro chega
    bed(m, 0.0, 1.7, GM9, 43, [55, 62, 67, 69], step=0.55, gain=0.75)
    m.add(inhale(0.42, 400, 640), 0.02, 0.28, "sfx")
    m.add(shush(), 0.55, 0.5, "sfx")
    m.add(pizz(midi(43), 0.5), 0.55, 0.3, "sfx")
    m.add(inhale(0.55, 430, 760), 1.05, 0.32, "sfx")

    # 1.7-3.35: aguenta
    bed(m, 1.7, 3.35, CM, 36, [60, 63, 67, 70], step=0.8, gain=0.65)
    for i, t in enumerate((1.75, 2.1, 2.42, 2.7, 2.95, 3.17)):
        m.add(pizz(midi(deg(i)), 0.4), t, 0.3)

    # 3.35-5.4: quase, quase
    m.add(strings([50, 57, 62], 2.05, 1000), 3.35, 0.2)
    m.add(cello(midi(38), 2.0), 3.35, 0.2)
    m.add(shush(0.65), 3.65, 0.6, "sfx")
    m.add(inhale(0.3, 420, 600), 3.68, 0.2, "sfx")
    m.add(inhale(0.5, 480, 900), 4.02, 0.36, "sfx")
    m.add(strings([67, 68, 74], 0.8, 1700), 4.62, 0.17)
    for i in range(8):
        m.add(pizz(midi(deg(5 + i // 2)), 0.2), 4.65 + i * 0.088, 0.17 + 0.015 * i)

    # 5.5-7.0: conseguiu
    m.add(harp_gliss([55, 62, 67, 69, 74, 79], 0.06, 1.0), 5.45, 0.24)
    m.add(lp(inhale(0.55, 520, 300), 1000), 5.55, 0.22, "sfx")
    bed(m, 5.55, 7.0, EB, 39, [63, 67, 70, 74], step=0.45, gain=0.7)
    for i, d in enumerate([10, 12, 13, 12, 15]):
        m.add(celesta(midi(deg(d)), 0.9), 5.85 + 0.23 * i, 0.12, "sfx")

    # 7.0-7.8: o pombo
    m.add(strings([50, 56, 62], 0.8, 1200), 7.0, 0.17)
    for t, d in ((7.02, 0), (7.22, 1)):
        m.add(pizz(midi(deg(d)), 0.4), t, 0.32)
    m.add(inhale(0.52, 330, 820), 7.24, 0.38, "sfx")

    # 7.8: ATCHIM
    m.add(sneeze(), SNEEZE, 0.95, "sfx")
    m.add(soft_hit(), SNEEZE, 0.55, "sfx")
    m.add(rustle(), 7.95, 0.55, "sfx")
    bed(m, 8.2, 9.2, DSUS, 38, [62, 67, 69, 74], step=0.5, gain=0.65)
    m.add(shush(0.5), 8.52, 0.42, "sfx")

    # 9.0-10: a pena desce
    for i, d in enumerate([15, 13, 12, 10, 8]):
        m.add(celesta(midi(deg(d)), 0.8), 8.95 + 0.16 * i, 0.11, "sfx")
    bed(m, 9.2, 10.0, GM9, 43, [55, 62], step=0.55, gain=0.65)
    m.add(inhale(0.45, 280, 400), 9.55, 0.2, "sfx")
    return m


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_biblioteca.wav")
    render_soft(build(), out, TOTAL, fade=0.04)
    sr, y = wavfile.read(out)                      # ganho final para ~-17 LUFS
    x = y / 32767 * 10 ** (GAIN_DB / 20)
    knee, top = 0.6, 0.84                          # limitador suave só nos picos (o espirro)
    over = np.maximum(np.abs(x) - knee, 0)
    x = np.sign(x) * np.where(over > 0, knee + (top - knee) * np.tanh(over / (top - knee)), np.abs(x))
    wavfile.write(out, sr, (x * 32767).astype(np.int16))
    print(os.path.abspath(out))
