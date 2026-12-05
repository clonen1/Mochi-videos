"""Som de 'Brinquedos' (94 s, 63 BPM). Piano, harpa, celesta (caixa de música), cordas, violoncelo, flauta e pizzicato.

Motivos: aspirador (contrabaixo e pizzicato), ursinho sozinho (violoncelo), o par (flauta e violoncelo juntos).
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop, sfx_snore
from mochi_real import Real, mix_down
from tempos_brinquedos import *  # noqa: F401,F403

BEAT = 60 / 63
BAR = 4 * BEAT
F = dict(b=41, c=[57, 60, 65], t=[57, 65, 69, 72])
C = dict(b=36, c=[55, 60, 64], t=[55, 64, 67, 72])
DM = dict(b=38, c=[57, 62, 65], t=[57, 62, 65, 69])
BB = dict(b=34, c=[58, 62, 65], t=[58, 62, 65, 70])
AM = dict(b=45, c=[57, 60, 64], t=[57, 60, 64, 69])
GM = dict(b=43, c=[55, 58, 62], t=[55, 62, 67, 70])
A7 = dict(b=45, c=[55, 61, 64], t=[57, 61, 64, 67])

m = Mix(TOTAL)
r = Real(TOTAL)


def each(t0, t1, chords, bar=BAR):
    t, i = t0, 0
    while t < t1 - 0.3:
        yield t, min(t1, t + bar), chords[i % len(chords)]
        t += bar
        i += 1


def pad(a, b, c, vel=44, inst="slow"):
    r.chord(a, c["c"], b - a + 0.5, inst, vel)


def low(a, b, c, vel=48, cello=False):
    r.note(a, c["b"], b - a + 0.3, "bassbow", vel)
    if cello:
        r.note(a, c["b"] + 12, b - a + 0.3, "cello", vel - 8)


def arp(a, b, c, step=BEAT, vel=44, inst="piano", pat=(0, 1, 2, 3, 2, 1)):
    t, i = a, 0
    while t < b - 0.1:
        r.note(t, c["t"][pat[i % len(pat)]], 2.2, inst, vel)
        t += step
        i += 1


def melody(t, notes, inst="piano", vel=58):
    for n, beats in notes:
        if n:
            r.note(t, n, beats * BEAT * 1.15, inst, vel)
        t += beats * BEAT


def sparkle_run(t, notes=(77, 81, 84, 89), vel=62, step=0.14):
    for i, n in enumerate(notes):
        r.note(t + i * step, n, 1.4, "celesta", vel)


def sfx(x, t, g=0.4):
    m.add(x, t, g, "sfx")


def noise(d):
    return RNG.normal(0, 1, int(d * SR))


def tt(d):
    return np.arange(int(d * SR)) / SR


def thud(f=80):
    t = tt(0.3)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + 0.25 * lp(noise(0.3), 500) * np.exp(-t * 30)


def whoosh(d=0.5):
    return lp(noise(d), 1500) * np.sin(np.pi * tt(d) / d) * 0.45


def click():
    t = tt(0.08)
    return (np.sin(2 * np.pi * 1500 * t) + 0.5 * hp(noise(0.08), 3000)) * np.exp(-t * 90)


def motor(d, f=95, bright=900):
    """Zumbido suave do aspirador."""
    t = tt(d)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5)
    hum = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t + 0.3 * np.sin(2 * np.pi * 7 * t))
    return (0.35 * hum + 0.8 * hp(lp(noise(d), bright), 150)) * env


def sneeze():
    a = hp(lp(noise(0.4), 2500), 600) * (tt(0.4) / 0.4) ** 2 * 0.3
    t = tt(0.35)
    b = hp(lp(noise(0.35), 5000), 700) * np.exp(-t * 12)
    return np.concatenate([a, b])


def bell_ding(f=1318.5):
    t = tt(1.4)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 5)) * np.exp(-t * 3.2)


def chuff():
    t = tt(0.12)
    return hp(lp(noise(0.12), 2200), 400) * np.exp(-t * 35)


def chirp(f=3100):
    t = tt(0.16)
    ff = f + 900 * np.sin(2 * np.pi * 10 * t)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * t / 0.16) ** 2 * 0.35


# caixa de música (tema da loja)
tema = [(77, 1), (81, 1), (84, 1.5), (81, 0.5), (79, 1), (77, 1), (74, 2)]
tema2 = [(81, 1), (84, 1), (86, 1.5), (84, 0.5), (82, 1), (79, 1), (77, 2)]

# 1. fecho
melody(0.3, tema[:4], "celesta", 44)
for a, b, c in each(0, T["brilho"], [F, BB, C]):
    pad(a, b, c, 36)
    arp(a, b, c, BEAT, 36, "harp")
for t0 in (0.5, 2.4):
    sfx(sfx_snore(1.5), t0, 0.15)
sfx(click(), LUZ_OFF, 0.55)
r.note(LUZ_OFF + 0.1, 29, 2.0, "bassbow", 56)
sfx(sfx_meow(), MEOWS[0], 0.25)
sfx(whoosh(0.8), OUT, 0.25)
sfx(thud(90), OUT + 0.9, 0.35)
r.note(9.6, 77, 0.3, "pizz", 80)

# 2. brilho
for a, b, c in each(T["brilho"], T["olhos"], [F, C, DM, BB]):
    pad(a, b, c, 46, "strings")
    low(a, b, c, 48)
    arp(a, b, c, BEAT / 2, 42, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
for i, t0 in enumerate(LAMPS):
    sfx(click(), t0, 0.2)
    sparkle_run(t0 + 0.05, (72 + i * 4, 77 + i * 4, 81 + i * 4), 60, 0.1)
melody(14.2, tema, "celesta", 62)
t_ = TRAIN
while t_ < 22.5:
    sfx(chuff(), t_, 0.07)
    t_ += BEAT / 2
sfx(sfx_meow(), MEOWS[1], 0.25)
for i, b in enumerate(BOUNCE):
    sfx(sfx_pop(), b, 0.18)
    r.note(b, 77 + i * 4, 0.8, "celesta", 70)

# 3. olhos
for a, b, c in each(T["olhos"] + 0.3, CHARGE, [DM, A7], BAR / 2):
    pad(a, b, c, 32)
    r.note(a, c["b"], 1.6, "bassbow", 58)
r.note(EYES, 86, 1.5, "celesta", 46)
for i in range(8):
    r.note(SEE + i * 0.3, 38 + (i % 2), 0.25, "pizz", 56 + i * 5)
sfx(sfx_meow(), MEOWS[2], 0.28)
sfx(motor(HIDE - CHARGE + 0.4, 100, 1300), CHARGE - 0.25, 0.10)
r.chord(CHARGE, [50, 57, 61, 64], 0.8, "strings", 80)
sfx(whoosh(0.8), CHARGE, 0.3)
for i in range(10):
    r.note(CHARGE + 0.15 + i * 0.17, 62 + (i % 3) * 3 + i // 2, 0.2, "pizz", 70)
sfx(thud(85), CHARGE + 0.8, 0.35)
sfx(motor(BACK - HIDE, 80, 600), HIDE, 0.035)
sfx(motor(2.2, 90, 800), BACK, 0.06)
for a, b, c in each(HIDE, T["urso"], [GM, A7], BAR / 2):
    pad(a, b, c, 34, "strings")
    for k in range(2):
        r.note(a + k * BEAT, c["b"] + 12, 0.35, "pizz", 62)
        r.note(a + k * BEAT + BEAT / 2, c["c"][1], 0.3, "pizz", 46)

# 4. ursinho sozinho
for a, b, c in each(T["urso"], T["lugar"], [DM, BB, GM, A7]):
    pad(a, b, c, 36)
    low(a, b, c, 42)
    arp(a, b, c, BEAT, 32)
melody(SEE_BEAR + 1.0, [(62, 1.5), (65, 0.5), (69, 2), (67, 1), (65, 1), (64, 1), (62, 2)], "cello", 66)
melody(SIGH, [(74, 1.5), (73, 2)], "celesta", 42)
sfx(sfx_meow(), MEOWS[3], 0.2)

# 5. o lugar vazio
for a, b, c in each(T["lugar"], FALL, [F, GM, C], BAR / 2):
    pad(a, b, c, 34, "strings")
    r.note(a, c["b"] + 12, 0.5, "pizz", 66)
    arp(a, b, c, BEAT / 2, 46, "pizz", (0, 2, 1, 2))
sfx(whoosh(0.7), JUMP_IN, 0.25)
sfx(thud(110), JUMP_IN + 0.85, 0.3)
melody(49.6, [(77, 0.5), (79, 0.5), (81, 1.5)], "flute", 54)
for i in range(5):
    r.note(51.6 + i * 0.3, 43 + i, 0.4, "bassbow", 60 + i * 4)
sfx(whoosh(0.6), FALL, 0.3)
sfx(thud(70), FALL + 0.8, 0.5)
for i in range(6):
    r.note(FALL + 0.8 + i * 0.16, 72 - i * 3, 0.3, "pizz", 62)
for a, b, c in each(54.5, T["laco"], [DM, A7], 1.5):
    pad(a, b, c, 36)
    low(a, b, c, 42)
melody(55.0, [(69, 1), (65, 1.5)], "cello", 56)

# 6. o laço
for a, b, c in each(T["laco"], LACO, [DM, A7]):
    pad(a, b, c, 30, "strings")
for i in range(8):
    r.note(VOLTA + i * 0.4, 38 + (i % 2) * 7, 0.3, "pizz", 56)
sfx(motor(3.0, 88, 700), VOLTA, 0.055)
sparkle_run(LACO, (77, 81, 84, 89, 93), 66)
r.chord(LACO, [53, 60, 65, 69, 72], 2.6, "harp", 68, roll=0.1)
for a, b, c in each(LACO + 0.5, T["armario"], [F, C, BB]):
    pad(a, b, c, 44, "strings")
    low(a, b, c, 48)
    arp(a, b, c, BEAT / 2, 44, "harp", (0, 1, 2, 3))
sfx(whoosh(0.8), RIDE, 0.25)
sfx(thud(100), RIDE + 0.9, 0.25)
sfx(motor(2.2, 105, 900), GO - 0.1, 0.07)
melody(RIDE, [(72, 0.5), (74, 0.5), (77, 1), (81, 1.5)], "flute", 58)

# 7. debaixo do armário
for a, b, c in each(T["armario"], SUCK[0], [GM, DM]):
    pad(a, b, c, 34)
    low(a, b, c, 44, True)
    arp(a, b, c, BEAT, 30, "harp")
sfx(motor(3.0, 80, 600), 68.0, 0.04)
melody(FOUND, [(62, 1), (65, 1), (69, 1.5)], "cello", 56)
sfx(motor(SUCK[1] - SUCK[0] + 0.3, 130, 2200), SUCK[0], 0.10)
for i in range(11):
    r.note(SUCK[0] + i * 0.2, 55 + i, 0.25, "pizz", 50 + i * 2)
sfx(sneeze(), SNEEZE - 0.4, 0.3)
r.chord(SNEEZE, [55, 61, 64], 0.5, "strings", 70)
r.chord(HAPPY, [53, 60, 65, 69, 72, 77], 1.8, "harp", 74, roll=0.07)
sparkle_run(HAPPY + 0.2, (77, 81, 84, 89), 70)
pad(HAPPY, T["juntos"] + 0.3, F, 48, "strings")

# 8. juntos
for a, b, c in each(T["juntos"], T["manha"], [F, C, DM, BB], BAR):
    pad(a, b, c, 48, "strings")
    low(a, b, c, 50)
    arp(a, b, c, BEAT / 2, 40, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
sfx(motor(2.4, 100, 800), 77.0, 0.05)
sfx(whoosh(1.0), PLACE[0], 0.2)
sfx(thud(120), PLACE[1], 0.2)
sparkle_run(PLACE[1], (81, 84, 89), 62)
par = [(77, 1), (81, 0.5), (82, 0.5), (84, 2), (86, 1), (84, 1)]
melody(HUG, par, "flute", 64)
melody(HUG, [(n - 12, d) for n, d in par], "cello", 62)
sfx(sfx_meow(), MEOWS[4], 0.22)
r.chord(HUG, [53, 57, 60, 65, 69], 2.8, "harp", 66, roll=0.11)

# 9. manhã
for a, b, c in each(T["manha"], T["cartao"], [BB, C, F]):
    pad(a, b, c, 46, "strings")
    low(a, b, c, 46)
    arp(a, b, c, BEAT, 36)
melody(84.6, tema2[:5], "celesta", 54)
for t0, f in ((83.2, 3000), (83.45, 3350), (85.8, 2900), (86.9, 3300), (87.1, 3000)):
    sfx(chirp(f), t0, 0.18)
for t0 in (85.4, 88.9):
    sfx(sfx_snore(1.4), t0, 0.16)
sfx(bell_ding(), BELL, 0.2)
sfx(bell_ding(1046.5), BELL + 0.22, 0.17)
sfx(motor(1.9, 110, 1100), ROLL - 0.1, 0.08)
for i in range(8):
    r.note(ROLL + i * 0.19, 65 + (i % 4) * 4, 0.25, "pizz", 60)

# cartão
for a, b, c in each(T["cartao"], TOTAL, [BB, F], 2.2):
    pad(a, b, c, 48, "strings")
    low(a, b, c, 48)
    arp(a, b, c, BEAT / 2, 40, "harp")
melody(89.8, [(81, 1), (79, 1), (77, 3)], "flute", 60)
melody(89.8, tema[:3], "celesta", 46)
sfx(sfx_meow(), MEOWS[5], 0.28)
r.chord(92.0, [41, 53, 57, 60, 65], 2.0, "piano", 60, roll=0.07)

if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_brinquedos.wav"))
    music = r.render()
    n = int(TOTAL * SR)
    mix_down(music * 2.6, m.bus["sfx"][:n], out, TOTAL, sfx_gain=0.5)
    # acerta o volume para cerca de -17 LUFS, com limitador suave nos picos
    import re
    import subprocess

    def lufs():
        e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])

    for _ in range(2):
        gain = 10 ** ((-17.0 - lufs()) / 20)
        sr, y = wavfile.read(out)
        y = y.astype(np.float64) / 32767 * gain
        knee = 0.7
        over = np.abs(y) > knee
        y[over] = np.sign(y[over]) * (knee + 0.22 * np.tanh((np.abs(y[over]) - knee) / 0.22))
        wavfile.write(out, sr, (y * 32767).astype(np.int16))
    print(out, lufs())
