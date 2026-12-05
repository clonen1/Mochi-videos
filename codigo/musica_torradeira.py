"""Som de 'Mochi contra a torradeira' (10 s, Sol menor, escala In em Ré). Suave: piano, cordas, pizzicato, celesta.

9.45-2.2 vigia: pizzicatos como um relógio, a apertar | 2.2 salta + miado | 3.55 aterra
3.9-6.2 jura digna (violoncelo e piano), alavanca desce (5.6) | 6.3 salta outra vez | celesta a subir
7.0-7.45 silêncio | 7.45-8.0 celesta a descer | 8.0 aterra na cabeça | 8.65 susto + miado | 9.4 clac, volta a vigia (loop)
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import (RNG, SR, Mix, bed, celesta, cello, deg, harp_gliss, hp, lp, midi, piano, pizz, render_soft,
                         sfx_meow, soft_hit, strings)

TOTAL = 10.0
POP1, POP2, LAND, SCARE2 = 2.2, 6.3, 8.0, 8.65
MEOWS = [POP1 + 0.08, SCARE2 + 0.03]


def clack(dur=0.09):
    """Mola da torradeira: clique de madeira e metal, discreto."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (hp(lp(RNG.normal(0, 1, n), 3800), 900) * np.exp(-t * 70) * 0.7
            + np.sin(2 * np.pi * midi(74) * t) * np.exp(-t * 45) * 0.5)


def crunch(dur=0.22):
    n = int(dur * SR)
    out = np.zeros(n)
    g = int(0.014 * SR)
    for _ in range(20):
        a = int(RNG.uniform(0, 1) ** 1.3 * (n - g))
        out[a:a + g] += RNG.normal(0, 1, g) * np.hanning(g) * RNG.uniform(0.4, 1.0)
    return hp(lp(out, 4800), 800) * 0.5


def build():
    m = Mix(TOTAL)
    GM = [55, 58, 62, 69]
    CM = [48, 55, 58, 63]
    EB = [51, 55, 58, 62]
    DS = [50, 55, 57, 62]

    # vigia (0-2.2): relógio de pizzicatos cada vez mais perto
    m.add(strings([50, 57, 62], 2.3, 900), 0.0, 0.17)
    m.add(cello(midi(38), 2.2), 0.0, 0.22)
    m.add(piano(midi(43), 2.0, 0.7), 0.05, 0.28)
    for i, t in enumerate([0.12, 0.5, 0.86, 1.18, 1.46, 1.68, 1.86, 2.02]):
        m.add(pizz(midi(deg([0, 1][i % 2] + (2 if i > 4 else 0))), 0.4), t, 0.24 + 0.02 * i)

    # 2.2: salta
    m.add(clack(), POP1, 0.55, "sfx")
    m.add(soft_hit(), POP1 + 0.02, 0.42, "sfx")
    m.add(harp_gliss([62, 67, 69, 74, 79, 81, 86], 0.04, 0.8), POP1 + 0.04, 0.22)
    m.add(sfx_meow(), MEOWS[0], 0.55, "sfx")
    bed(m, 2.4, 3.8, CM, 36, [60, 63, 67], step=0.7, gain=0.6)
    m.add(soft_hit(), 3.55, 0.3, "sfx")

    # 3.9-6.2: a jura
    bed(m, 3.85, 6.25, EB, 39, [51, 58, 62, 67], step=0.6, gain=0.8)
    for t, d, du in [(4.5, 3, 0.45), (4.95, 4, 0.45), (5.4, 5, 0.8)]:
        m.add(cello(midi(deg(d, 50)), du), t, 0.3)
        m.add(piano(midi(deg(d)), 1.2, 0.6), t, 0.24)
    m.add(clack(), 5.62, 0.35, "sfx")
    for t in (5.9, 6.05, 6.18):
        m.add(pizz(midi(deg(0)), 0.2), t, 0.24)

    # 6.3: salta outra vez, ele nem se mexe
    m.add(clack(), POP2, 0.55, "sfx")
    for i, d in enumerate([5, 7, 8, 10, 12, 13]):
        m.add(celesta(midi(deg(d)), 0.6), POP2 + 0.08 + 0.1 * i, 0.12, "sfx")
    bed(m, 6.4, 7.15, GM, 43, [67, 70], step=0.4, gain=0.55)

    # 7.45-8.0: a fatia cai
    for i, d in enumerate([15, 13, 12, 10, 8, 7]):
        m.add(celesta(midi(deg(d)), 0.4), 7.45 + 0.09 * i, 0.12, "sfx")
    m.add(soft_hit(), LAND, 0.42, "sfx")
    m.add(crunch(), LAND, 0.55, "sfx")
    m.add(cello(midi(39), 0.65), LAND + 0.05, 0.24)

    # 8.65-9.4: novo susto, a fatia volta à ranhura
    m.add(sfx_meow(), MEOWS[1], 0.55, "sfx")
    m.add(harp_gliss([62, 69, 74, 79, 81], 0.05, 0.7), SCARE2, 0.2)
    bed(m, SCARE2, 9.4, DS, 38, [62, 67, 69], step=0.35, gain=0.6)
    m.add(crunch(0.1), 9.28, 0.3, "sfx")
    m.add(clack(), 9.37, 0.55, "sfx")

    # 9.45-10: volta a vigia
    m.add(strings([50, 57, 62], 0.55, 900), 9.45, 0.15)
    m.add(cello(midi(38), 0.55), 9.45, 0.2)
    m.add(pizz(midi(deg(0)), 0.2), 9.56, 0.24)
    m.add(pizz(midi(deg(1)), 0.2), 9.8, 0.3)
    return m


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_torradeira.wav")
    render_soft(build(), out, TOTAL, fade=0.04)
    gain = -17.0 - loudness(out)                   # ganho para ~-17 LUFS
    sr, y = wavfile.read(out)
    wavfile.write(out, sr, np.clip(y * 10 ** (gain / 20), -32767, 32767).astype(np.int16))
    print(os.path.abspath(out), loudness(out))
