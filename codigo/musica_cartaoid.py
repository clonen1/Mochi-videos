"""Som de 'O Mochi tenta fazer o seu cartão de identificação' (102 s, 72 BPM). Instrumentos reais pelo mochi_real.py; efeitos pelo mochi_audio.py.

casa: piano e flauta | lápis: pizzicato e guitarra | tinta: cordas graves, splat | selfie: harpa e celesta
site: guitarra e celesta, cliques | cartões: tema do Mochi
"""
import os

import numpy as np

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop
from mochi_real import Real, mix_down
from tempos_cartaoid import *  # noqa: F401,F403

BEAT = 5 / 6
BAR = BEAT * 4
G = dict(b=43, c=[55, 59, 62], t=[55, 59, 62, 67])
EM = dict(b=40, c=[55, 59, 64], t=[52, 55, 59, 64])
C = dict(b=48, c=[55, 60, 64], t=[55, 60, 64, 67])
D = dict(b=38, c=[54, 57, 62], t=[54, 57, 62, 66])
AM = dict(b=45, c=[57, 60, 64], t=[57, 60, 64, 69])

m = Mix(TOTAL)
r = Real(TOTAL)


def each(t0, t1, chords, bar=BAR):
    t, i = t0, 0
    while t < t1 - 0.01:
        yield t, min(t1, t + bar), chords[i % len(chords)]
        t += bar
        i += 1


def pad(t0, t1, c, vel=50, inst="slow"):
    r.chord(t0, c["c"], t1 - t0 + 0.4, inst, vel)


def low(t0, t1, c, vel=62):
    r.note(t0, c["b"], t1 - t0 + 0.2, "bassbow", vel)
    r.note(t0, c["b"] + 12, t1 - t0 + 0.2, "cello", vel - 12)


def arp(t0, t1, c, step=BEAT, vel=50, inst="piano", pat=(0, 1, 2, 3, 2, 1)):
    t, i = t0, 0
    while t < t1 - 0.05:
        r.note(t, c["t"][pat[i % len(pat)]], 2.0, inst, vel)
        t += step
        i += 1


def sfx(x, t, g=0.4):
    m.add(x, t, g, "sfx")


def click():
    t = np.arange(int(0.05 * SR)) / SR
    return hp(RNG.normal(0, 1, len(t)), 1500) * np.exp(-t * 90)


def scratch(d):
    t = np.arange(int(d * SR)) / SR
    env = (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)) ** 2
    return hp(RNG.normal(0, 1, len(t)), 2500) * env * 0.35 * np.minimum(1, t * 10) * np.minimum(1, (d - t) * 10)


def snap():
    t = np.arange(int(0.18 * SR)) / SR
    return hp(RNG.normal(0, 1, len(t)), 900) * np.exp(-t * 40) + 0.4 * np.sin(2 * np.pi * 220 * t) * np.exp(-t * 30)


def splat():
    t = np.arange(int(0.4 * SR)) / SR
    return lp(RNG.normal(0, 1, len(t)), 900) * np.exp(-t * 11) + 0.5 * np.sin(2 * np.pi * (140 - 80 * t) * t) * np.exp(-t * 12)


def shutter():
    a = click()
    b = np.concatenate([np.zeros(int(0.07 * SR)), click() * 0.8])
    n = max(len(a), len(b))
    return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))


def printer(d=2.4):
    t = np.arange(int(d * SR)) / SR
    return lp(RNG.normal(0, 1, len(t)), 2200) * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)) * 0.35 * np.minimum(1, t * 8) * np.minimum(1, (d - t) * 8)


def crumple():
    t = np.arange(int(0.5 * SR)) / SR
    return hp(RNG.normal(0, 1, len(t)), 1800) * (RNG.random(len(t)) > 0.6) * np.exp(-t * 6) * 0.5


# ======== casa (0-9) ========
for a, b, c in each(0, 9, [G, EM, C, D]):
    pad(a, b, c, 44)
    low(a, b, c, 54)
    arp(a, b, c, BEAT, 48)
pad(9, 9.6, G, 40)
r.note(C_CARD, 79, 1.2, "celesta", 72)
sfx(sfx_pop(), C_CARD, 0.25)
sfx(sfx_meow(), MEOWS[0], 0.38)
for i, tt in enumerate((6.4, 7.0, 7.6)):
    r.note(tt, [67, 71, 74][i], 0.5, "flute", 62)
# ======== lápis (9-28) ========
e = T["e1"]
r.chord(e, [43, 55, 62], 2.4, "strings", 56)
for a, b, c in each(e + 2.5, e + 16.5, [C, G, AM, D]):
    pad(a, b, c, 38, "strings")
    low(a, b, c, 50)
    arp(a, b, c, BEAT / 2, 42, "pizz", pat=(0, 2, 1, 3, 1, 2))
sfx(scratch(D_WILD[1] - D_WILD[0]), e + D_WILD[0], 0.5)
sfx(scratch(D_OUT[1] - D_OUT[0]), e + D_OUT[0], 0.35)
sfx(snap(), e + D_SNAP, 0.6)
r.chord(e + D_SNAP, [52, 58, 64], 1.0, "strings", 90)
r.note(e + D_SAD, 52, 1.6, "cello", 70)
r.chord(e + D_SAD, [64, 67, 71], 1.8, "flute", 48)
sfx(sfx_meow(), MEOWS[1], 0.40)
sfx(crumple(), e + D_BALL + 1.0, 0.5)
# ======== tinta (28-47) ========
e = T["e2"]
r.chord(e, [43, 55, 62], 2.4, "strings", 56)
for a, b, c in each(e + 2.5, e + 17, [G, C, D, EM]):
    pad(a, b, c, 40, "strings")
    low(a, b, c, 52)
    arp(a, b, c, BEAT, 44, "harp")
sfx(click(), e + I_DIP[0] + 1.1, 0.4)
r.note(e + I_DIP[0] + 1.1, 62, 0.5, "pizz", 72)
sfx(splat(), e + I_PRESS, 0.7)
r.chord(e + I_PRESS, [53, 59, 65], 1.2, "strings", 90)
for i in range(4):
    sfx(scratch(0.6), e + I_WIPE[0] + i * 0.65, 0.3)
r.note(e + I_SAD, 45, 1.6, "cello", 70)
sfx(sfx_meow(), MEOWS[2], 0.38)
sfx(crumple(), e + I_BALL + 1.0, 0.5)
# ======== selfie (47-66) ========
e = T["e3"]
r.chord(e, [43, 55, 62], 2.4, "strings", 54)
for a, b, c in each(e + 2.5, e + 17, [C, G, AM, D]):
    pad(a, b, c, 40, "strings")
    low(a, b, c, 50)
    arp(a, b, c, BEAT, 42, "pizz", pat=(0, 2, 1, 3, 1, 2))
for i, s_ in enumerate(SH):
    sfx(shutter(), e + s_, 0.5)
    r.chord(e + s_ + 0.2, [[72, 76, 79], [74, 78, 81], [71, 74, 79]][i], 0.9, "celesta", 66, roll=0.04)
r.note(e + E3_SAD, 47, 1.6, "cello", 70)
sfx(sfx_meow(), MEOWS[3], 0.34)
sfx(crumple(), e + E3_BALL + 1.0, 0.5)
# ======== site (66-88) ========
e = T["site"]
r.chord(e, [43, 55, 62], 2.4, "strings", 56)
for a, b, c in each(e + 2.5, e + 20, [G, C, AM, D]):
    for bt in np.arange(a, b - 0.01, BEAT):
        r.note(bt, c["b"] + 12, 0.5, "bass", 66)
    t2 = a + BEAT * 0.5
    while t2 < b - 0.01:
        r.chord(t2, c["c"], 0.5, "guitar", 52, roll=0.015)
        t2 += BEAT
    pad(a, b, c, 34, "strings")
u0 = e + S_SCR[0]
sfx(click(), u0 + S_CLICK1, 0.5)
r.note(u0 + S_CLICK1, 84, 0.4, "celesta", 74)
for i in range(5):
    sfx(click(), u0 + S_TYPE0 + 0.3 * i, 0.35)
for tt in (S_SPEC, S_PHOTO, S_COLOR):
    sfx(click(), u0 + tt, 0.4)
sfx(sfx_pop(), u0 + S_PHOTO, 0.25)
r.chord(u0 + S_PHOTO, [72, 76, 79], 1.2, "celesta", 70, roll=0.04)
sfx(click(), u0 + S_CREATE, 0.5)
r.chord(u0 + S_DONE, [72, 76, 79, 84], 2.0, "harp", 76, roll=0.05)
sfx(printer(), e + P_OUT, 0.4)
r.chord(e + P_TAKE, [60, 64, 67, 72], 2.5, "harp", 78, roll=0.06)
sfx(sfx_meow(), MEOWS[4], 0.40)
# ======== cartões (88-102) ========
tema = [(64, 0.8333), (67, 0.8333), (69, 1.6667), (67, 0.8333), (64, 0.8333), (62, 1.6667)]
tt = T["cartaoA"] + 0.2
for nt, d in tema:
    r.note(tt, nt + 12, d * 1.05, "flute", 72)
    r.note(tt, nt, d, "piano", 66)
    tt += d
r.chord(T["cartaoA"] + 5.0, [48, 55, 64, 72], 2.0, "strings", 62)
r.chord(T["cartaoL"], [48, 55, 64, 72], 3.0, "strings", 60)
r.chord(T["cartaoB"], [48, 55, 64, 72], 6.0, "strings", 62)
r.chord(T["cartaoB"], [48, 52, 55, 60, 64], 6.0, "piano", 66, roll=0.06)
tt = T["cartaoB"] + 0.2
for nt, d in tema:
    r.note(tt, nt + 12, d * 1.05, "flute", 70)
    tt += d

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_cartaoid.wav")
    music = r.render()
    n = int(TOTAL * SR)
    sf = m.bus["sfx"][:n]
    print("rms musica", float(np.sqrt((music ** 2).mean())), "| rms sfx", float(np.sqrt((sf ** 2).mean())))
    mix_down(music * 2.6, sf, out, TOTAL, sfx_gain=0.5)
    import subprocess
    tmp = out + ".tmp.wav"
    os.replace(out, tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "volume=1.8dB,alimiter=limit=0.9:attack=5:release=60", out], check=True)
    os.remove(tmp)
    print(out)
