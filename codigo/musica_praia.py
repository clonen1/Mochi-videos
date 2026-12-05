"""Som de 'Praia' (92 s, 66 BPM). Guitarra, piano, cordas, harpa, flauta e celesta (mochi_real.py); vento, mar e efeitos discretos.

Motivo do castelo (flauta): aparece no sonho, parte-se com o vento e o mar, e volta inteiro ao pôr do sol.
"""
import os
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop
from mochi_real import Real, mix_down
from tempos_praia import *  # noqa: F401,F403

BEAT = 60 / 66
BAR = 4 * BEAT
G = dict(b=43, c=[55, 59, 62], t=[55, 62, 67, 71])
D = dict(b=38, c=[54, 57, 62], t=[54, 62, 66, 69])
EM = dict(b=40, c=[52, 55, 59], t=[52, 59, 64, 67])
C = dict(b=36, c=[55, 60, 64], t=[55, 60, 64, 67])
AM = dict(b=45, c=[57, 60, 64], t=[57, 60, 64, 69])
BM = dict(b=47, c=[54, 59, 62], t=[54, 59, 62, 66])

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


def low(a, b, c, vel=50, cello=True):
    r.note(a, c["b"], b - a + 0.3, "bassbow", vel)
    if cello:
        r.note(a, c["b"] + 12, b - a + 0.3, "cello", vel - 8)


def arp(a, b, c, step=BEAT, vel=48, inst="guitar", pat=(0, 1, 2, 3, 2, 1)):
    t, i = a, 0
    while t < b - 0.1:
        r.note(t, c["t"][pat[i % len(pat)]], 2.2, inst, vel)
        t += step
        i += 1


def melody(t, notes, inst="flute", vel=58):
    for n, beats in notes:
        if n:
            r.note(t, n, beats * BEAT * 1.12, inst, vel)
        t += beats * BEAT


def sfx(x, t, g=0.4):
    m.add(x[:max(0, int((TOTAL - t) * SR))], t, g, "sfx")


def noise(d):
    return RNG.normal(0, 1, int(d * SR))


def thud(f=80):
    t = np.arange(int(0.3 * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + 0.25 * lp(noise(0.3), 500) * np.exp(-t * 30)


def pat_():
    t = np.arange(int(0.3 * SR)) / SR
    return thud(110) * 0.6 + 0.5 * hp(lp(noise(0.3), 3000), 600) * np.exp(-t * 18)


def whoosh(d=0.6, cut=1400):
    t = np.arange(int(d * SR)) / SR
    return lp(noise(d), cut) * np.sin(np.pi * t / d) ** 1.5 * 0.5


def surf(d=3.0, peak=0.55, cut=2600):
    """Onda: cresce, rebenta e desfaz-se."""
    t = np.arange(int(d * SR)) / SR
    p = peak * d
    env = np.where(t < p, (t / p) ** 2.2, np.exp(-(t - p) * 2.4)) * np.clip((d - t) * 4, 0, 1)
    return (lp(noise(d), 600) * 0.8 + hp(lp(noise(d), cut), 900) * 0.6 * np.clip(t / p, 0, 1)) * env


def coo():
    """Arrulho do pombo."""
    d = 0.7
    t = np.arange(int(d * SR)) / SR
    f = 390 + 70 * np.sin(np.pi * t / d) + 16 * np.sin(2 * np.pi * 19 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.sin(np.pi * np.clip(t / 0.24, 0, 1)) + np.where(t > 0.28, np.sin(np.pi * np.clip((t - 0.28) / 0.42, 0, 1)), 0)
    return (np.sin(ph) + 0.2 * np.sin(2 * ph)) * env * 0.5


def flaps(n=9):
    out = np.zeros(int(1.8 * SR))
    for i in range(n):
        w = whoosh(0.11, 2200) * (1 - i / (n + 2))
        a = int(i * 0.17 * SR)
        out[a:a + len(w)] += w
    return out


# ---------- vento e mar ao fundo ----------
tt = np.arange(int(TOTAL * SR)) / SR
wl = np.interp(tt, [0, 1, 23, 24.5, 26.2, 27.6, 29.8, 31, 47, 58, 70, 78, TOTAL], [0, 0.55, 0.55, 2.4, 1.4, 2.5, 1.7, 0.55, 0.65, 0.4, 0.2, 0.08, 0.0])
wind = lp(RNG.normal(0, 1, len(tt)), 520) * (1 + 0.35 * np.sin(2 * np.pi * 0.19 * tt) + 0.2 * np.sin(2 * np.pi * 0.47 * tt)) * wl
sfx(wind * 0.055, 0.0, 1.0)
sea_l = np.interp(tt, [0, 1.5, 35, 47, 60, 86, TOTAL - 0.2], [0, 1.0, 1.35, 0.9, 0.75, 0.8, 0.2])
sea = lp(RNG.normal(0, 1, len(tt)), 900) * (0.25 + 0.75 * np.sin(np.pi * tt / 6.4) ** 4) * sea_l
sfx(sea * 0.042, 0.0, 1.0)

# 1. chegada
for a, b, c in each(0, T["castelo"], [G, EM, C]):
    pad(a, b, c, 40)
    low(a, b, c, 44, cello=False)
    arp(a, b, c, BEAT, 52)
tema = [(74, 1), (79, 1), (78, 0.5), (79, 0.5), (83, 1.5)]
melody(A_DREAM[0] + 0.2, tema, "flute", 60)
for i, n in enumerate((79, 83, 86, 91)):
    r.note(A_DREAM[0] + i * 0.18, n, 1.2, "celesta", 56)
sfx(thud(130), A_IN + 0.4, 0.2)

# 2. castelo (pizzicato alegre)
for a, b, c in each(T["castelo"], C_FLAG - 0.9, [G, C, D, EM], BAR / 2):
    pad(a, b, c, 34, "strings")
    r.note(a, c["b"] + 12, 0.5, "pizz", 68)
    arp(a, b, c, BEAT / 2, 46, "guitar", (0, 2, 1, 3))
for p in C_PATS:
    sfx(pat_(), p, 0.34)
for i, b_ in enumerate(C_BUCKET):
    sfx(pat_(), b_ + 0.1, 0.4)
    r.note(b_ + 0.65, 74 + i * 4, 1.2, "celesta", 74)
    r.note(b_ + 0.65, 62 + i * 4, 0.4, "pizz", 66)
for a, b, c in each(C_FLAG - 0.9, T["vento"], [C, G], 1.9):
    pad(a, b, c, 44)
    low(a, b, c, 48)
r.chord(C_FLAG, [55, 62, 67, 71, 74, 79], 2.4, "harp", 68, roll=0.09)
melody(C_FLAG + 0.1, [(79, 0.5), (83, 0.5), (86, 1.5)], "flute", 62)

# 3. vento
for a, b, c in each(T["vento"], 30.4, [EM, C, AM, BM], BAR / 2):
    pad(a, b, c, 38, "strings")
    low(a, b, c, 46)
    arp(a, b, c, BEAT / 2, 48, "pizz", (0, 1, 2, 3))
for g in V_GUST:
    sfx(whoosh(2.0, 900), g - 0.3, 0.42)
    melody(g, [(81, 0.5), (79, 0.5), (76, 0.5), (74, 1)], "flute", 50)
sfx(whoosh(0.5, 3500), V_FACE - 0.1, 0.4)
sfx(thud(100), V_FACE, 0.3)
r.chord(V_FACE, [57, 60, 63, 69], 0.9, "strings", 70)
for i in range(6):
    sfx(whoosh(0.1, 3000), 29.8 + i * 0.12, 0.2)
for a, b, c in each(30.6, T["mar"], [G, C]):
    pad(a, b, c, 40)
    low(a, b, c, 44, cello=False)
    arp(a, b, c, BEAT, 46)
for i, p in enumerate(V_FIX):
    sfx(pat_(), p, 0.32)
    r.note(p + 0.15, 71 + i * 4, 1.0, "celesta", 60)

# 4. mar
for a, b, c in each(T["mar"], S_SEE, [G]):
    pad(a, b, c, 42)
    arp(a, b, c, BEAT / 2, 46)
sfx(surf(2.2, 0.6), S_SEE - 0.9, 0.2)
for i in range(10):
    r.note(S_SEE + i * 0.27, 40 + (i % 2) + i // 3, 0.4, "bassbow", 56 + i * 4)
pad(S_SEE, S_HIT, AM, 46, "strings")
sfx(surf(3.6, 0.4, 3800), S_HIT - 1.2, 0.55)
r.chord(S_HIT, [45, 52, 60, 63, 69], 1.2, "strings", 80)
for a, b, c in each(42.6, T["pombo"], [EM, AM]):
    pad(a, b, c, 40)
    low(a, b, c, 44)
    arp(a, b, c, BEAT, 38, "harp")
melody(43.2, [(74, 1), (79, 1), (78, 0.5), (76, 2)], "cello", 60)

# 5. pombo (marcha marota em pizzicato)
for a, b, c in each(T["pombo"], 54.6, [D, EM, AM, BM], BAR / 2):
    pad(a, b, c, 30, "strings")
    for k in range(2):
        r.note(a + k * BEAT, c["b"] + 12, 0.35, "pizz", 70)
        r.note(a + k * BEAT + BEAT / 2, c["c"][1] + 12, 0.3, "pizz", 52)
sfx(flaps(7), P_LAND - 1.1, 0.25)
r.note(P_GRAB, 86, 0.8, "celesta", 74)
sfx(sfx_pop(), P_GRAB, 0.18)
sfx(flaps(10), P_FLY, 0.32)
for i in range(10):
    r.note(P_FLY + i * 0.2, 60 + i * 2, 0.22, "pizz", 62)

# 6. nada (quase silêncio, piano sozinho)
for a, b, c in each(54.8, N_GIVE, [EM, C]):
    pad(a, b, c, 36)
    low(a, b, c, 40, cello=False)
melody(55.8, [(71, 1.5), (69, 1), (67, 2), (None, 0.5), (64, 2)], "piano", 54)
sfx(flaps(8), N_BACK, 0.2)
r.chord(N_GIVE + 0.4, [55, 60, 64, 67, 72], 2.6, "harp", 62, roll=0.12)
r.note(N_GIVE + 0.9, 79, 1.4, "celesta", 62)
pad(N_GIVE, T["juntos"], C, 40)

# 7. juntos
for a, b, c in each(T["juntos"], T["sol"], [G, D, EM, C]):
    pad(a, b, c, 42, "strings")
    low(a, b, c, 48)
    arp(a, b, c, BEAT / 2, 48, "guitar", (0, 1, 2, 3, 2, 1, 2, 3))
melody(66.2, [(71, 1), (74, 1), (76, 1), (74, 1), (79, 2), (78, 1), (74, 1), (76, 2)], "piano", 54)
for p in J_PATS:
    sfx(pat_(), p, 0.24)
r.note(J_SHELL + 0.5, 91, 1.2, "celesta", 66)
sfx(sfx_pop(), J_SHELL + 0.5, 0.14)
r.chord(J_FLAG, [55, 62, 67, 71, 74], 2.6, "harp", 66, roll=0.1)
melody(J_DONE, [(79, 0.5), (83, 0.5), (86, 1.5)], "flute", 58)

# 8. pôr do sol: o tema inteiro
for a, b, c in each(T["sol"], T["cartao"], [C, G, AM, D], BAR * 0.7):
    pad(a, b, c, 50, "strings")
    low(a, b, c, 50)
    arp(a, b, c, BEAT / 2, 40, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
melody(76.5, [(76, 1), (74, 1), (72, 1)], "flute", 56)
sfx(surf(3.2, 0.5, 2000), E_WAVE[0] - 0.3, 0.22)
melody(E_MSG, tema, "flute", 66)
melody(E_MSG, [(n - 12, d) for n, d in tema], "piano", 54)

# cartão
for a, b, c in each(T["cartao"], TOTAL, [C, G], 2.8):
    pad(a, b, c, 48, "strings")
    low(a, b, c, 46, cello=False)
    arp(a, b, c, BEAT / 2, 44, "guitar")
melody(86.4, [(76, 1), (74, 1), (71, 1), (67, 2.5)], "flute", 60)
r.chord(89.2, [43, 50, 55, 59, 67], 2.7, "piano", 62, roll=0.07)

for t0 in MEOWS:
    sfx(sfx_meow(), t0, 0.22)
for t0 in COOS:
    sfx(coo(), t0, 0.17)


def lufs(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.rsplit("Integrated loudness:", 1)[1].split("I:")[1].split("LUFS")[0])


if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_praia.wav"))
    music = r.render()
    n = int(TOTAL * SR)
    mix_down(music * 2.6, m.bus["sfx"][:n], out, TOTAL, sfx_gain=0.5)
    # acerta o loudness em -17 LUFS (limitador suave só nos picos)
    for _ in range(2):
        sr, y = wavfile.read(out)
        y = y / 32767 * 10 ** ((-17.0 - lufs(out)) / 20)
        knee = 0.7
        y = np.where(np.abs(y) > knee, np.sign(y) * (knee + 0.19 * np.tanh((np.abs(y) - knee) / 0.19)), y)
        wavfile.write(out, sr, (y * 32767).astype(np.int16))
    print(out, lufs(out))
