"""Som de 'O Mochi e a estrela que faltava' (98 s, 66 BPM, Sol maior).

Piano, guitarra, harpa, cordas, violoncelo, contrabaixo, flauta, celesta e pizzicato (amostras reais, mochi_real.py).
O tema da estrela fica sem a última nota enquanto falta a estrela e só resolve quando ela acende.
"""
import os
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop
from mochi_real import Real, mix_down
from mochi_props_estrela import *  # noqa: F401,F403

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

# tema da estrela: (nota, tempos)
TEMA = [(74, 1), (79, 1), (81, 0.5), (83, 1.5), (81, 1), (79, 0.5), (81, 0.5)]
FIM = 86          # a nota que falta (Ré agudo), que só aparece quando há estrela


def each(t0, t1, chords, bar=BAR):
    t, i = t0, 0
    while t < t1 - 0.3:
        yield t, min(t1, t + bar), chords[i % len(chords)]
        t += bar
        i += 1


def pad(a, b, c, vel=40, inst="slow"):
    r.chord(a, c["c"], b - a + 0.5, inst, vel)


def low(a, b, c, vel=48, cello=True):
    r.note(a, c["b"], b - a + 0.3, "bassbow", vel)
    if cello:
        r.note(a, c["b"] + 12, b - a + 0.3, "cello", vel - 8)


def arp(a, b, c, step=BEAT, vel=46, inst="guitar", pat=(0, 1, 2, 3, 2, 1)):
    t, i = a, 0
    while t < b - 0.1:
        r.note(t, c["t"][pat[i % len(pat)]], 2.2, inst, vel)
        t += step
        i += 1


def melody(t, notes, inst="flute", vel=58, stretch=1.0):
    for n, beats in notes:
        if n:
            r.note(t, n, beats * BEAT * stretch * 1.12, inst, vel)
        t += beats * BEAT * stretch
    return t


def sfx(x, t, g=0.4):
    m.add(x[:max(0, int((TOTAL - t) * SR))], t, g, "sfx")


def noise(d):
    return RNG.normal(0, 1, int(d * SR))


def times(d):
    return np.arange(int(d * SR)) / SR


def thud(f=80):
    t = times(0.3)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + 0.25 * lp(noise(0.3), 500) * np.exp(-t * 30)


def wood(f=180):
    """Caixote de madeira a assentar."""
    t = times(0.35)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 22) + 0.6 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t * 40)
    return x + 0.4 * lp(noise(0.35), 1400) * np.exp(-t * 45)


def whoosh(d=0.6, cut=1400):
    t = times(d)
    return lp(noise(d), cut) * np.sin(np.pi * t / d) ** 1.5 * 0.5


def splash(d=1.4, g=1.0):
    t = times(d)
    x = hp(lp(noise(d), 4200), 500) * np.exp(-t * 4) * np.minimum(t / 0.01, 1)
    for i in range(14):                      # gotas
        t0 = 0.12 + 0.07 * i + RNG.uniform(0, 0.05)
        u = times(0.09)
        drop = np.sin(2 * np.pi * (500 + 900 * RNG.random() + 3000 * u) * u) * np.exp(-u * 45)
        a = int(t0 * SR)
        if a + len(u) < len(x):
            x[a:a + len(u)] += drop * 0.35
    return x * g


def boing(d=1.3):
    t = times(d)
    f = 170 * (1 + 0.45 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 2.5))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.exp(-t * 3) * np.minimum(t / 0.008, 1)


def creak(d=1.5):
    t = times(d)
    f = 95 - 35 * t / d
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    return lp(saw, 700) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (9 + 6 * t) * t))) * np.sin(np.pi * t / d) * 0.4


def coo():
    d = 0.7
    t = times(d)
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


def hum(d):
    """Motorzinho do aspirador."""
    t = times(d)
    env = np.minimum(t / 0.3, 1) * np.clip((d - t) / 0.3, 0, 1)
    return (np.sin(2 * np.pi * 112 * t) * 0.4 + lp(noise(d), 700) * 0.9) * env


# grilos discretos, a noite toda (mais audíveis nos momentos calmos)
tt = times(TOTAL)
chirp = np.sin(2 * np.pi * 4200 * tt) * (np.sin(2 * np.pi * 17 * tt) > 0.3) * np.clip(np.sin(2 * np.pi * 0.62 * tt) * 3 - 1.6, 0, 1)
night = np.interp(tt, [0, 1, 4, 16, 57, 65, 79, 86, 92, TOTAL], [0.6, 1.0, 0.4, 0.3, 1.0, 0.45, 0.35, 0.8, 0.5, 0.0])
sfx(lp(chirp, 5200) * night * 0.012, 0.0, 1.0)
sfx(lp(noise(TOTAL), 300) * 0.018, 0.0, 1.0)

# 1. gancho: harpa e o tema sem a última nota
r.chord(0.0, [43, 55, 62, 67, 71, 74], 2.6, "harp", 72, roll=0.05)
pad(0.0, T["enfeitar"], G, 40)
r.note(0.0, 31 + 12, 4.0, "bassbow", 50)
melody(0.3, [(86, 0.6), (83, 0.6), (81, 0.6), (83, 1.2)], "celesta", 64)
sfx(thud(130), 0.85, 0.2)

# 2. enfeitar
for a, b, c in each(T["enfeitar"], E_WRAP, [G, C]):
    pad(a, b, c, 34, "strings")
    low(a, b, c, 42, cello=False)
    arp(a, b, c, BEAT / 2, 48, "guitar", (0, 2, 1, 3))
melody(4.2, [(71, 1), (74, 1), (79, 1), (76, 1), (74, 2)], "flute", 54)
for i, t0 in enumerate(E_HANG):
    r.note(t0, 79 + i * 4, 1.4, "celesta", 70)
    r.note(t0, 67 + i * 4, 0.4, "pizz", 60)
for i in range(12):                                    # enrolado: pizzicato às voltas
    r.note(E_WRAP + i * 0.13, [67, 71, 74, 72][i % 4] - i // 3, 0.25, "pizz", 66)
for a, b, c in each(E_WRAP + 1.6, E_PULL, [AM, D], 1.0):
    pad(a, b, c, 32, "strings")
    for k in range(2):
        r.note(a + k * 0.5, c["b"] + 12, 0.3, "pizz", 62)
for i in range(12):                                    # o aspirador puxa: roda para cima
    r.note(E_PULL + i * 0.095, 62 + i * 2, 0.2, "pizz", 64)
sfx(hum(2.4), E_PULL - 1.0, 0.07)
sfx(whoosh(1.0, 2000), E_PULL, 0.3)
r.chord(E_FREE, [43, 55, 62, 67, 71, 74, 79], 2.2, "harp", 70, roll=0.06)
pad(E_FREE, T["escada"], G, 46, "strings")
for i, n in enumerate((79, 83, 86, 91)):
    r.note(E_FREE + 0.2 + i * 0.16, n, 1.0, "celesta", 58)

# 3. escada: o tema aponta para o céu, o baixo sobe com os caixotes
pad(16.0, 18.3, C, 44)
melody(16.3, [(74, 0.75), (79, 0.75), (81, 0.75), (83, 1.0)], "celesta", 70)
for a, b, c in each(18.2, S_JUMPS[0], [C, D], 2.0):
    pad(a, b, c, 34, "strings")
    arp(a, b, c, BEAT / 2, 42, "guitar", (0, 1, 2, 1))
for i, c in enumerate(S_CRATES):
    sfx(wood(150 + i * 18), c, 0.4)
    r.note(c, 43 + [0, 2, 4, 5][i], 0.6, "pizz", 82)
for i, j in enumerate(S_JUMPS):
    r.note(j, 55 + [0, 4, 7, 12][i], 0.5, "pizz", 72)
    r.note(j + 0.42, 67 + [0, 4, 7, 12][i], 0.5, "pizz", 66)
    sfx(wood(230 + i * 20), j + 0.45, 0.22)
pad(S_JUMPS[0], S_REACH, EM, 42, "strings")
pad(S_REACH, S_WOBBLE, D, 52, "strings")
r.note(S_REACH, 74, 1.4, "flute", 62)
r.note(S_REACH + 0.45, 81, 1.1, "flute", 66)
r.note(S_REACH + 0.5, 90, 1.0, "celesta", 58)
for i in range(10):                                    # a torre abana
    r.note(S_WOBBLE + i * 0.12, 40 + (i % 2), 0.2, "bassbow", 58 + i * 3)
    r.note(S_WOBBLE + i * 0.12, 64 + (i % 2), 0.15, "pizz", 56)
for i in range(9):
    r.note(S_FALL + i * 0.09, 81 - i * 3, 0.2, "pizz", 68)
sfx(whoosh(0.9, 1800), S_FALL, 0.45)
sfx(thud(75), S_LAND, 0.55)
sfx(wood(110), S_LAND, 0.45)
for i, c in enumerate((0.15, 0.3, 0.5)):
    sfx(wood(170 + 40 * i), S_LAND + c, 0.2)
r.chord(S_LAND, [40, 52, 55, 59], 1.0, "strings", 70)
for i in range(3):
    r.note(S_LAND + 0.45 + i * 0.3, [88, 86, 83][i], 0.8, "celesta", 52)
pad(29.3, T["poca"], EM, 40)
melody(29.4, [(71, 0.75), (69, 0.75), (67, 0.75)], "cello", 60)

# 4. poça: harpa e celesta, como água
for a, b, c in each(T["poca"], P_JUMP - 0.9, [AM, EM]):
    pad(a, b, c, 34)
    arp(a, b, c, BEAT / 2, 40, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
melody(P_SEE, [(83, 0.5), (86, 0.5), (88, 1.5)], "celesta", 66)
for i in range(6):                                     # agachado, antes do salto
    r.note(33.6 + i * 0.22, 45 + (i % 2) * 7, 0.2, "pizz", 62 + i * 3)
sfx(whoosh(0.7, 2200), P_JUMP, 0.3)
sfx(splash(1.6), P_SPLASH, 0.34)
r.chord(P_SPLASH, [45, 57, 60, 64], 0.8, "strings", 66)
for i, n in enumerate((84, 79, 76, 72)):
    r.note(P_SPLASH + 0.3 + i * 0.2, n, 0.6, "celesta", 52)
for a, b, c in each(36.8, T["lanterna"], [C, G, D]):
    pad(a, b, c, 36)
    low(a, b, c, 40, cello=False)
    arp(a, b, c, BEAT, 40, "harp")
sfx(splash(0.8, 0.6), P_TAP + 0.1, 0.25)
sfx(splash(0.6, 0.5), P_SHAKE, 0.18)
for i in range(8):
    sfx(whoosh(0.08, 3000), P_SHAKE + i * 0.11, 0.18)
melody(41.8, [(74, 1), (72, 0.75), (71, 1.25)], "cello", 58)

# 5. lanterna: valsa leve de guitarra
for a, b, c in each(T["lanterna"], L_BEND, [G, EM, C, D], 3 * BEAT / 1.4):
    r.note(a, c["b"] + 12, 0.6, "pizz", 68)
    for k in (1, 2):
        r.chord(a + k * BEAT / 1.4, c["c"], 0.5, "guitar", 44)
    pad(a, b, c, 30, "strings")
melody(44.4, [(79, 1), (76, 0.5), (79, 0.5), (81, 1.5)], "flute", 56)
for j in L_JUMPS:
    r.note(j + 0.25, 74, 0.3, "pizz", 68)
    sfx(thud(120), j + 0.6, 0.18)
sfx(sfx_pop(), L_GRAB + 0.3, 0.3)
r.note(L_GRAB + 0.35, 83, 1.0, "celesta", 70)
sfx(whoosh(0.8, 1600), L_THROW, 0.3)
r.chord(L_TOP, [55, 62, 67, 71, 74], 1.4, "harp", 66, roll=0.05)
r.note(L_TOP + 0.1, 86, 1.0, "celesta", 66)
sfx(creak(1.8), L_BEND + 0.1, 0.22)
for i, n in enumerate((55, 54, 52, 51, 50, 49, 48, 47)):        # o pinheiro verga
    r.note(L_BEND + 0.1 + i * 0.25, n, 0.35, "cello", 52 + i * 4)
sfx(thud(90), L_BEND + 1.45, 0.3)
sfx(boing(), L_SPRING, 0.3)
sfx(whoosh(1.4, 1800), L_SPRING, 0.4)
for i in range(9):
    r.note(L_SPRING + i * 0.1, 62 + i * 3, 0.25, "pizz", 66)
pad(L_SPRING + 0.8, T["triste"], C, 36)
melody(55.0, [(88, 0.6), (86, 0.6), (83, 0.9)], "celesta", 48)

# 6. triste: piano e violoncelo, devagar
for a, b, c in each(T["triste"], 61.4, [EM, C]):
    pad(a, b, c, 30)
    low(a, b, c, 38, cello=False)
    arp(a, b, c, BEAT * 1.5, 36, "piano", (0, 1, 2, 1))
melody(57.4, [(71, 1.5), (69, 1), (67, 1.5), (64, 2)], "piano", 56)
sfx(hum(2.4), 58.3, 0.045)
for a, b, c in each(61.2, T["juntos"], [C, D]):
    pad(a, b, c, 40)
    low(a, b, c, 44)
    arp(a, b, c, BEAT, 40, "harp")
melody(61.8, [(67, 1), (72, 1), (74, 2)], "cello", 62)

# 7. juntos: cada presente traz um instrumento
for a, b, c in each(T["juntos"], G_JOIN, [G, D, EM, C], 2 * BEAT):
    pad(a, b, c, 34 + int((a - T["juntos"]) * 1.6))
    low(a, b, c, 42)
    arp(a, b, c, BEAT / 2, 42, "guitar", (0, 1, 2, 3))
for t0, n, inst in ((G_LEAF, 74, "harp"), (G_FEATHER, 79, "flute"), (G_FOIL, 81, "celesta"), (G_SCARF, 83, "cello")):
    r.note(t0 + 0.85, n if inst != "cello" else n - 12, 2.0, inst, 76)
    r.note(t0 + 0.85, n + 12, 1.2, "celesta", 56)
    r.note(t0, n - 12, 0.4, "pizz", 60)
    sfx(whoosh(0.7, 2400), t0, 0.14)
r.note(G_FOIL + 1.2, 86, 1.0, "celesta", 62)
sfx(sfx_pop(), G_FEATHER - 0.05, 0.2)
sfx(sfx_pop(), G_FOIL, 0.25)
sfx(sfx_pop(), G_FOIL + 0.35, 0.2)
sfx(hum(0.6), G_FOIL - 0.5, 0.1)
for i in range(10):
    r.note(G_JOIN + i * 0.13, [62, 67, 69, 71, 74, 79, 81, 83, 86, 91][i], 1.4, "harp", 56 + i * 2)
# a estrela acende: o tema resolve
r.chord(G_LIGHT, [43, 55, 62, 67, 71, 74], 2.6, "piano", 70, roll=0.04)
pad(G_LIGHT, T["topo"], G, 56, "strings")
low(G_LIGHT, T["topo"], G, 54)
melody(G_LIGHT, [(81, 0.5), (83, 0.5), (FIM, 2)], "flute", 68)
melody(G_LIGHT, [(81, 0.5), (83, 0.5), (FIM, 2)], "celesta", 62)

# 8. topo: marcha calma que sobe
sfx(hum(2.4), T["topo"], 0.07)
for a, b, c in each(T["topo"], U_PLACE, [C, D, EM, D], 1.1):
    pad(a, b, c, 36 + int((a - T["topo"]) * 4), "strings")
    low(a, b, c, 46)
    r.note(a, c["b"] + 12, 0.4, "pizz", 68)
    r.note(a + 0.55, c["c"][2], 0.3, "pizz", 54)
    arp(a, b, c, BEAT / 2, 42, "harp", (0, 1, 2, 3))
melody(79.5, [(71, 1), (74, 1), (76, 1), (79, 1), (81, 1.2)], "flute", 58)
sfx(flaps(9), U_TAKE - 0.9, 0.2)
r.note(U_PLACE, 79, 1.2, "celesta", 74)
r.note(U_PLACE + 0.8, 86, 1.2, "celesta", 66)
sfx(wood(320), U_PLACE + 0.6, 0.14)
r.chord(U_LIGHTS, [43, 55, 59, 62, 67, 71, 74, 79], 2.8, "harp", 78, roll=0.06)
for i, n in enumerate((83, 86, 91, 95)):
    r.note(U_LIGHTS + 0.3 + i * 0.15, n, 1.2, "celesta", 58)

# 9. brilho: o tema inteiro, cheio
for a, b, c in each(U_LIGHTS, T["cartao"], [G, C, EM, D, C, D], BAR * 0.55):
    pad(a, b, c, 52, "strings")
    low(a, b, c, 52)
    arp(a, b, c, BEAT / 2, 40, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
end = melody(U_LIGHTS + 0.2, TEMA, "flute", 68)
melody(U_LIGHTS + 0.2, [(n - 12, d) for n, d in TEMA], "piano", 56)
r.note(end, FIM, 2.6, "flute", 70)
r.note(end, FIM, 2.6, "celesta", 66)
r.note(89.3, 93, 1.4, "celesta", 54)

# cartão final
for a, b, c in each(T["cartao"], 95.0, [C, D], 1.5):
    pad(a, b, c, 46, "strings")
    low(a, b, c, 44, cello=False)
    arp(a, b, c, BEAT / 2, 44, "guitar")
melody(92.2, [(76, 1), (74, 1), (81, 1)], "flute", 58)
pad(95.0, TOTAL, G, 48, "strings")
low(95.0, TOTAL, G, 46)
r.chord(95.0, [43, 50, 55, 59, 67, 71], 2.9, "piano", 62, roll=0.09)
r.note(95.7, 86, 2.0, "celesta", 54)

for t0 in MEOWS:
    sfx(sfx_meow(), t0, 0.2)
for t0 in COOS:
    sfx(coo(), t0, 0.15)


def lufs(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(e.rsplit("Integrated loudness:", 1)[1].split("I:")[1].split("LUFS")[0])


if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_estrela.wav"))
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
