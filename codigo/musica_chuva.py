"""Som de 'Chuva' (96 s, 66 BPM). Piano, cordas, harpa, celesta e pizzicato (mochi_real.py); chuva e efeitos discretos.

Motivo da planta (celesta): toca sempre que uma folha responde.
"""
import os

import numpy as np

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop, sfx_snore
from mochi_real import Real, mix_down
from tempos_chuva import *  # noqa: F401,F403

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


def pad(a, b, c, vel=46, inst="slow"):
    r.chord(a, c["c"], b - a + 0.5, inst, vel)


def low(a, b, c, vel=52, cello=True):
    r.note(a, c["b"], b - a + 0.3, "bassbow", vel)
    if cello:
        r.note(a, c["b"] + 12, b - a + 0.3, "cello", vel - 8)


def arp(a, b, c, step=BEAT, vel=48, inst="piano", pat=(0, 1, 2, 3, 2, 1)):
    t, i = a, 0
    while t < b - 0.1:
        r.note(t, c["t"][pat[i % len(pat)]], 2.2, inst, vel)
        t += step
        i += 1


def melody(t, notes, inst="piano", vel=60):
    for n, beats in notes:
        if n:
            r.note(t, n, beats * BEAT * 1.15, inst, vel)
        t += beats * BEAT


def planta_motivo(t, vel=62):
    for i, n in enumerate((79, 83, 86, 83)):
        r.note(t + i * 0.2, n, 1.2, "celesta", vel - i * 3)


def sfx(x, t, g=0.4):
    m.add(x, t, g, "sfx")


def noise(d):
    return RNG.normal(0, 1, int(d * SR))


def thud(f=80):
    t = np.arange(int(0.3 * SR)) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 14) + 0.25 * lp(noise(0.3), 500) * np.exp(-t * 30)


def rip():
    t = np.arange(int(0.5 * SR)) / SR
    return hp(lp(noise(0.5), 3500), 500) * np.exp(-t * 7) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * t))) * 0.7


def whoosh(d=0.5):
    t = np.arange(int(d * SR)) / SR
    return lp(noise(d), 1500) * np.sin(np.pi * t / d) * 0.45


def paper(d=0.7):
    t = np.arange(int(d * SR)) / SR
    return hp(lp(noise(d), 4500), 1500) * np.sin(np.pi * t / d) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 11 * t))) * 0.35


def scratch():
    return paper(0.22) * 1.4


def click():
    t = np.arange(int(0.08 * SR)) / SR
    return (np.sin(2 * np.pi * 1700 * t) + 0.5 * hp(noise(0.08), 3000)) * np.exp(-t * 90)


def tick(f):
    t = np.arange(int(0.07 * SR)) / SR
    return np.sin(2 * np.pi * f * t * (1 + 2.5 * t)) * np.exp(-t * 60)


def chirp(f=3100):
    t = np.arange(int(0.16 * SR)) / SR
    ff = f + 900 * np.sin(2 * np.pi * 10 * t)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * t / 0.16) ** 2 * 0.35


# ---------- chuva ----------
tt = np.arange(int(TOTAL * SR)) / SR
lvl = np.interp(tt, [0, 0.8, 50, 56, S_SLEEP, MOON[0], MOON[0] + 1.6, TOTAL], [0, 1.0, 1.0, 0.85, 1.1, 0.8, 0.0, 0.0])
rain = hp(lp(RNG.normal(0, 1, len(tt)), 3200), 350) * (1 + 0.12 * np.sin(2 * np.pi * 0.23 * tt)) * lvl
sfx(rain * 0.034, 0.0, 1.0)
t_ = 0.3
while t_ < MOON[0] + 1.2:
    sfx(tick(RNG.uniform(900, 2300)), t_, 0.045 * float(np.interp(t_, [MOON[0], MOON[0] + 1.2], [1, 0.2])))
    t_ += RNG.uniform(0.09, 0.34)

# 1. lista
for a, b, c in each(0, T["planta"], [G, EM, C]):
    pad(a, b, c, 42)
    low(a, b, c, 48, cello=False)
    arp(a, b, c, BEAT, 48)
sfx(paper(0.9), L_OPEN, 0.5)
for i, t0 in enumerate(L_ROWS[:3]):
    r.note(t0, 74 + i * 3, 0.9, "celesta", 70)
    r.note(t0, 62 + i * 3, 0.4, "pizz", 66)
r.chord(L_ROWS[3], [50, 57, 62, 66], 1.6, "harp", 74, roll=0.05)
r.note(L_ROWS[3] + 0.5, 38, 1.0, "pizz", 82)
sfx(paper(0.6), L_CLOSE, 0.4)

# 2. planta
for a, b, c in each(T["planta"], T["gota"], [C, G, AM]):
    pad(a, b, c, 40)
    low(a, b, c, 46)
    arp(a, b, c, BEAT, 40, "harp")
sfx(sfx_meow(), P_HEAR, 0.3)
planta_motivo(P_HEAR + 0.6, 76)
melody(16.0, [(71, 1), (69, 1.5)], "flute", 52)

# 3. gota
for a, b, c in each(T["gota"], 24.8, [G, D, EM, C], BAR / 2):
    pad(a, b, c, 38, "strings")
    arp(a, b, c, BEAT / 2, 54, "pizz", (0, 2, 1, 2))
for i in range(4):
    r.note(18.5 + i * 0.22, 91 - i * 3, 0.6, "celesta", 58)
for j in G_JUMPS:
    sfx(whoosh(), j, 0.3)
    for i in range(4):
        r.note(j + i * 0.09, 67 + i * 4, 0.25, "pizz", 68)
    sfx(thud(95), j + 0.9, 0.22)
sfx(whoosh(0.7), 24.1, 0.3)
sfx(thud(120), G_BONK, 0.5)
r.chord(G_BONK, [57, 60, 63, 69], 0.9, "strings", 82)
for i in range(7):
    r.note(G_BONK + 0.7 + i * 0.18, 76 - i * 3, 0.3, "pizz", 64)
for a, b, c in each(26.2, T["caixa"], [AM, D], 1.5):
    pad(a, b, c, 40)
    low(a, b, c, 44, cello=False)
sfx(scratch(), G_MARK, 0.5)
r.note(G_MARK + 0.1, 43, 1.0, "piano", 74)

# 4. caixa
for a, b, c in each(T["caixa"], B_BURST, [EM, C, AM, BM], BAR / 2):
    pad(a, b, c, 36, "strings")
    for k in range(2):
        r.note(a + k * BEAT, c["b"] + 12, 0.4, "pizz", 68)
        r.note(a + k * BEAT + BEAT / 2, c["c"][1] + 12, 0.3, "pizz", 50)
sfx(sfx_meow(), MEOWS[1], 0.25)
sfx(whoosh(0.7), B_IN, 0.3)
sfx(thud(90), B_IN + 0.8, 0.4)
for i in range(5):
    r.note(B_SQUEEZE + 0.3 + i * 0.42, 43 + i, 0.5, "bassbow", 66 + i * 4)
melody(34.6, [(79, 0.5), (76, 0.5), (79, 0.5)], "flute", 56)
sfx(rip(), B_BURST, 0.5)
sfx(thud(70), B_BURST, 0.35)
r.chord(B_BURST, [57, 60, 63, 69], 0.9, "strings", 86)
for a, b, c in each(37.2, T["novelo"], [AM, D], 1.5):
    pad(a, b, c, 40)
    low(a, b, c, 44, cello=False)
sfx(scratch(), B_MARK, 0.5)
r.note(B_MARK + 0.1, 43, 1.0, "piano", 74)

# 5. novelo (valsa leve)
for a, b, c in each(T["novelo"], Y_WRAP, [G, C, D], 3 * BEAT / 1.5):
    pad(a, b, c, 36, "strings")
    r.note(a, c["b"] + 12, 0.5, "pizz", 72)
    for k in (1, 2):
        r.chord(a + k * BEAT / 1.5, c["c"], 0.4, "pizz", 52)
    arp(a, b, c, BEAT / 1.5, 44, "harp", (3, 1, 2))
for i, h in enumerate(Y_TOSS):
    sfx(sfx_pop(), h, 0.22)
    r.note(h, 74 + i * 3, 0.5, "celesta", 74)
for i in range(12):
    r.note(Y_WRAP + i * 0.17, 55 + (i % 4) * 3 + i // 2, 0.25, "pizz", 62)
sfx(whoosh(0.9), Y_WRAP + 0.2, 0.2)
for a, b, c in each(47.4, T["conta"], [EM, AM]):
    pad(a, b, c, 42)
    low(a, b, c, 48)
planta_motivo(Y_MARK - 0.2, 40)
sfx(scratch(), Y_MARK, 0.5)
melody(48.6, [(67, 1), (64, 1.5)], "flute", 50)

# 6. conta
for a, b, c in each(T["conta"], T["sono"], [EM, C, G, D]):
    pad(a, b, c, 42)
    low(a, b, c, 48)
    arp(a, b, c, BEAT, 40)
sfx(click(), LAMP_ON, 0.45)
r.chord(LAMP_ON + 0.15, [55, 59, 62, 67, 74], 2.6, "harp", 66, roll=0.08)
sfx(sfx_meow(), MEOWS[2], 0.2)
melody(TH[0], [(71, 1), (74, 1.5), (None, 0), (72, 1), (71, 1.5), (69, 1), (67, 1)], "cello", 62)
for t0 in TH:
    r.note(t0, 86, 1.0, "celesta", 52)
    planta_motivo(t0 + 0.95, 54)
planta_motivo(LEAF_PAT + 0.5, 70)
r.chord(LEAF_PAT + 0.9, [60, 64, 67, 72], 2.4, "harp", 58, roll=0.1)

# 7. sono (caixa de música; para de repente quando ele acorda)
caixa_musica = [(79, 1), (83, 1), (86, 1), (83, 1), (81, 1), (79, 1), (76, 1), (79, 2)]
for i, f in enumerate(S_FIGHT):
    pad(f - 0.2, f + 1.15, [G, EM][i], 36)
    melody(f - 0.1, [(79 - i * 3, 0.45), (76 - i * 3, 0.45), (74 - i * 3, 0.6)], "celesta", 50)
    r.note(f + 1.2, 67, 0.2, "pizz", 90)
    r.note(f + 1.2, 79, 0.2, "pizz", 78)
for a, b, c in each(S_SLEEP, T["manha"] + 0.3, [G, EM, C]):
    pad(a, b, c, 36)
    low(a, b, c, 40, cello=False)
    arp(a, b, c, BEAT, 30, "harp")
melody(S_SLEEP + 0.2, caixa_musica[:6], "celesta", 46)
for t0 in (S_SLEEP + 0.7, 72.9, 75.4):
    sfx(sfx_snore(1.6), t0, 0.2)
sfx(scratch(), S_MARK, 0.25)
planta_motivo(S_BLANKET + 0.5, 48)

# 8. manhã
for t0, f in ((75.9, 3000), (76.15, 3400), (77.0, 2800), (78.3, 3300), (78.5, 3000), (82.2, 3200), (88.4, 2900), (88.65, 3300)):
    sfx(chirp(f), t0, 0.22)
for a, b, c in each(T["manha"] + 0.3, T["cartao"], [G, D, EM, C]):
    pad(a, b, c, 46, "strings")
    low(a, b, c, 50)
    arp(a, b, c, BEAT / 2, 40, "harp", (0, 1, 2, 3, 2, 1, 2, 3))
melody(76.0, [(74, 1), (79, 1.5)], "flute", 54)
planta_motivo(M_LEAF + 0.3, 72)
for i in range(8):
    r.note(M_FLOWER + 0.4 + i * 0.14, [67, 71, 74, 79, 83, 86, 91, 95][i], 1.4, "celesta", 62)
r.chord(M_FLOWER + 0.4, [55, 62, 67, 71, 74, 79], 2.6, "harp", 66, roll=0.12)
sfx(sfx_meow(), MEOWS[3], 0.28)
melody(81.6, [(79, 1), (78, 0.5), (79, 0.5), (83, 2)], "flute", 60)
sfx(paper(0.7), M_LIST, 0.45)
sfx(scratch(), M_STRIKE, 0.55)
for i in range(9):
    sfx(scratch() * 0.5, M_WRITE + i * 0.1, 0.25)
r.note(M_TICK, 79, 0.8, "celesta", 80)
r.note(M_TICK + 0.18, 86, 1.4, "celesta", 80)
planta_motivo(M_TICK + 0.6, 56)
tema = [(74, 1), (71, 1), (72, 0.5), (74, 0.5), (79, 2)]
melody(M_MSG + 0.4, tema, "flute", 66)
melody(M_MSG + 0.4, [(n - 12, d) for n, d in tema], "piano", 58)

# cartão
for a, b, c in each(T["cartao"], TOTAL, [C, G], 2.6):
    pad(a, b, c, 48, "strings")
    low(a, b, c, 48, cello=False)
    arp(a, b, c, BEAT / 2, 40, "harp")
melody(91.8, [(76, 1), (74, 1), (71, 1), (67, 3)], "flute", 62)
r.chord(93.6, [43, 50, 55, 59, 67], 2.4, "piano", 62, roll=0.07)
sfx(sfx_meow(), MEOWS[4], 0.3)
planta_motivo(93.0, 56)

if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_chuva.wav"))
    music = r.render()
    n = int(TOTAL * SR)
    mix_down(music * 2.6, m.bus["sfx"][:n], out, TOTAL, sfx_gain=0.5)
    from scipy.io import wavfile
    sr, y = wavfile.read(out)
    wavfile.write(out, sr, np.clip(y * 10 ** (0.9 / 20), -32767, 32767).astype(np.int16))   # cerca de -17 LUFS
    print(out)
