"""Som de 'Tem um gato estranho na minha casa!' (10 s). Instrumentos reais (mochi_real): piano, cordas, contrabaixo,
violoncelo, pizzicato, harpa, celesta e flauta; miados e efeitos do mochi_audio. Lento, suave, em Sol.

9.5-1.6 susto (cordas graves, FSSS, miado) | 1.6-2.35 pé ante pé | 2.8 e 3.12 patadas no vidro
3.3-5.25 procura (pizzicato, flauta) | 5.55 piscadela, 5.72 carinho | 6.4-9.5 testas encostadas, ronrom | 9.5 salto
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import RNG, SR, Mix, hp, lp, sfx_meow, soft_hit
from mochi_real import Real, mix_down

TOTAL = 10.0
BACK = 9.5
HITS = [2.8, 3.12]
MEOWS = [9.76, 4.3, 7.5]


def hiss(d=0.55):
    t = np.arange(int(d * SR)) / SR
    x = hp(lp(RNG.normal(0, 1, len(t)), 7000), 2200)
    return x * np.minimum(t / 0.04, 1) * np.clip((d - t) / 0.35, 0, 1)


def tap():
    """Pata no vidro: toque surdo com um tinir leve."""
    t = np.arange(int(0.35 * SR)) / SR
    return (np.sin(2 * np.pi * 180 * t) * np.exp(-t * 35) + 0.25 * np.sin(2 * np.pi * 1568 * t) * np.exp(-t * 18)
            + 0.15 * np.sin(2 * np.pi * 2349 * t) * np.exp(-t * 24)) * np.minimum(t / 0.002, 1)


def purr(d):
    t = np.arange(int(d * SR)) / SR
    am = (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) ** 2
    return lp(RNG.normal(0, 1, len(t)), 320, 3) * am * np.minimum(t / 0.4, 1) * np.clip((d - t) / 0.5, 0, 1)


def build():
    m, r = Mix(TOTAL), Real(TOTAL, humanize=0.008)

    # susto (0-1.6)
    r.chord(0.0, [43, 50, 58], 1.7, "strings", 66)
    r.note(0.0, 31, 1.6, "bassbow", 70)
    r.note(0.0, 43, 1.4, "piano", 74)
    for i, tt in enumerate((0.18, 0.55, 0.9, 1.22)):
        r.note(tt, [62, 63, 62, 63][i], 0.3, "pizz", 62 + 4 * i)

    # pé ante pé (1.6-3.3)
    r.chord(1.6, [48, 55, 63], 1.8, "slow", 50)
    r.note(1.6, 36, 1.8, "bassbow", 62)
    for tt, n in ((1.65, 55), (1.95, 58), (2.2, 60), (2.42, 63), (2.62, 66)):
        r.note(tt, n, 0.35, "pizz", 72)
    for tt, n in zip(HITS, (67, 70)):
        r.note(tt, n, 0.5, "piano", 76)
        r.note(tt, n - 24, 0.7, "cello", 66)

    # procura (3.3-5.3)
    r.chord(3.3, [51, 55, 58], 2.1, "slow", 48)
    r.note(3.3, 39, 2.0, "bassbow", 60)
    for i, (tt, n) in enumerate(((3.35, 63), (3.55, 60), (3.75, 58), (4.95, 58), (5.1, 62))):
        r.note(tt, n, 0.4, "pizz", 66)
    for tt, n, d in ((4.05, 74, 0.35), (4.4, 70, 0.3), (4.65, 69, 0.5)):
        r.note(tt, n, d, "flute", 60)

    # o reflexo age sozinho (5.3-6.4)
    r.chord(5.3, [50, 57, 62], 1.2, "slow", 40)
    r.note(5.3, 38, 1.2, "bassbow", 54)
    r.note(5.57, 86, 0.6, "celesta", 80)
    r.note(5.67, 91, 0.8, "celesta", 68)
    for i, n in enumerate((67, 71, 74, 79, 83)):
        r.note(5.74 + 0.1 * i, n, 1.0, "harp", 66 + 2 * i)

    # testas encostadas (6.4-9.5): tema calmo em Sol maior
    for t0, t1, chord, root in ((6.4, 7.45, [55, 59, 62], 43), (7.45, 8.45, [52, 55, 59], 40), (8.45, 9.5, [52, 55, 60], 36)):
        r.chord(t0, chord, t1 - t0 + 0.4, "strings", 56)
        r.note(t0, root, t1 - t0 + 0.2, "bassbow", 64)
        r.note(t0, root + 12, t1 - t0 + 0.2, "cello", 50)
        for i in range(3):
            r.note(t0 + i * (t1 - t0) / 3, chord[i] + 12, 1.4, "piano", 58)
    for tt, n, d in ((6.9, 74, 0.55), (7.45, 76, 0.5), (7.95, 79, 0.5), (8.45, 76, 0.4), (8.85, 74, 0.65)):
        r.note(tt, n, d, "flute", 62)
    r.note(8.8, 91, 0.7, "celesta", 66)

    # salto de volta (9.5-10)
    for i, n in enumerate((62, 67, 70, 74, 79)):
        r.note(BACK + 0.05 * i, n, 0.5, "harp", 70)
    r.note(BACK, 38, 0.5, "bassbow", 62)

    def sfx(x, t, g):
        m.add(x, t, g, "sfx")

    meow = sfx_meow()
    cut = int((TOTAL - MEOWS[0]) * SR)                   # miado que atravessa o loop
    sfx(meow[:cut], MEOWS[0], 0.42)
    sfx(meow[cut:], 0.0, 0.42)
    sfx(hiss(), 0.06, 0.13)
    sfx(soft_hit(), 0.33, 0.22)
    for tt in HITS:
        sfx(tap(), tt, 0.55)
    sfx(soft_hit(), 3.9, 0.14)
    sfx(lp(meow, 1800), MEOWS[1], 0.3)
    sfx(soft_hit(), 5.3, 0.18)
    sfx(purr(2.7), 6.75, 0.5)
    sfx(lp(meow, 1500), MEOWS[2], 0.2)
    return m, r


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_espelho.wav")
    m, r = build()
    music = r.render()
    mix_down(music * 2.6, m.bus["sfx"], out, TOTAL, fade=0.04, sfx_gain=0.5)
    for _ in range(2):                                   # ganho para ~-17 LUFS, com limitador
        gain = -17.0 - loudness(out)
        tmp = out + ".tmp.wav"
        os.replace(out, tmp)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af",
                        f"volume={gain:.2f}dB,alimiter=limit=0.89:attack=5:release=60:level=false", "-ar", str(SR), out], check=True)
        os.remove(tmp)
    print(os.path.abspath(out), loudness(out))
