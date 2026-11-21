"""Som de 'O Mochi tenta ser jardineiro' (90 s, 75 BPM). Instrumentos reais pelo mochi_real.py; efeitos pelo mochi_audio.py.

casa: guitarra e piano | semente: flauta e harpa | mangueira: pizzicato e violoncelo | cenoura: celesta e cordas | final: ninar e tema do Mochi
"""
import os

import numpy as np

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop, sfx_snore
from mochi_real import Real, mix_down
from tempos_jardim import *  # noqa: F401,F403

BEAT = 0.8
BAR = 3.2
G = dict(b=43, c=[55, 59, 62], t=[55, 59, 62, 67])
D = dict(b=38, c=[54, 57, 62], t=[54, 57, 62, 66])
EM = dict(b=40, c=[52, 55, 59], t=[52, 55, 59, 64])
C = dict(b=48, c=[55, 60, 64], t=[55, 60, 64, 67])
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


def low(t0, t1, c, vel=60, cello=True):
    r.note(t0, c["b"], t1 - t0 + 0.2, "bassbow", vel)
    if cello:
        r.note(t0, c["b"] + 12, t1 - t0 + 0.2, "cello", vel - 10)


def arp(t0, t1, c, step=BEAT, vel=50, inst="piano", pat=(0, 1, 2, 3, 2, 1)):
    t, i = t0, 0
    while t < t1 - 0.05:
        r.note(t, c["t"][pat[i % len(pat)]], 2.0, inst, vel)
        t += step
        i += 1


def sfx(x, t, g=0.4):
    m.add(x, t, g, "sfx")


def env(n, k):
    t = np.arange(int(n * SR)) / SR
    return t, np.exp(-t * k)


def thud():
    t, e = env(0.3, 14)
    return np.sin(2 * np.pi * 70 * t) * e + 0.3 * lp(RNG.normal(0, 1, len(t)), 400) * np.exp(-t * 30)


def plop():
    t, e = env(0.2, 25)
    return np.sin(2 * np.pi * (300 + 500 * np.exp(-t * 25)) * t) * e


def dig():
    t, e = env(0.35, 9)
    return lp(RNG.normal(0, 1, len(t)), 1200) * e * 0.7


def whoosh(d=0.5):
    t = np.arange(int(d * SR)) / SR
    return lp(RNG.normal(0, 1, len(t)), 1800) * np.sin(np.pi * t / d) * 0.5


def water(d=1.5, lvl=0.35):
    t = np.arange(int(d * SR)) / SR
    return hp(lp(RNG.normal(0, 1, len(t)), 6000), 1500) * np.minimum(1, np.minimum(t * 8, (d - t) * 8)) * lvl


def splash():
    t, e = env(0.6, 6)
    return hp(lp(RNG.normal(0, 1, len(t)), 5000), 800) * e * 0.8


def chirp():
    t = np.arange(int(0.18 * SR)) / SR
    f = 3200 + 1200 * np.sin(2 * np.pi * 9 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.4


# casa
for a, b, c in each(0, 8, [G, C, D]):
    pad(a, b, c, 46)
    low(a, b, c, 56)
    arp(a, b, c, BEAT, 52)
    r.chord(a + BEAT / 2, c["c"], 0.5, "guitar", 54, roll=0.015)
r.note(C_IDEA, 86, 2.0, "celesta", 80)
r.chord(C_IDEA, [62, 66, 69, 74], 2.5, "harp", 70, roll=0.07)
# 1. semente
e = T["e1"]
for a, b, c in each(e + 2.5, e + 21, [G, EM, C, D]):
    pad(a, b, c, 44, "strings")
    low(a, b, c, 54)
    arp(a, b, c, BEAT, 46, "harp")
    for k in range(4):
        r.note(a + k * BEAT, c["b"] + 12, 0.4, "pizz", 60)
sfx(plop(), e + P_PLANT, 0.4)
for tt in (e + P_COVER, e + P_DIG1, e + P_DIG1 + 1.4, e + P_DIG2, e + P_DIG2 + 1.2):
    sfx(dig(), tt, 0.4)
for i in range(4):
    r.note(e + 5.6 + i * 0.8, 79 - i, 0.5, "flute", 54)
for i in range(4):
    r.note(e + P_SPROUT + i * 0.12, 79 + i * 2, 0.3, "celesta", 70)
sfx(whoosh(), e + P_POP, 0.35)
sfx(plop(), e + P_POP + 1.1, 0.4)
for i, tt in enumerate((e + 17.0, e + 17.4, e + 17.8)):
    r.note(tt, [55, 52, 50][i], 0.35, "pizz", 78)
r.chord(e + P_STAMP, [38, 45, 50, 53], 2.0, "piano", 90)
sfx(thud(), e + P_STAMP, 0.45)
# 2. mangueira
e = T["e2"]
for a, b, c in each(e + 2.5, e + 21, [EM, C, G, D]):
    pad(a, b, c, 44, "slow")
    low(a, b, c, 58)
    arp(a, b, c, BEAT / 2, 42, "harp")
sfx(water(5.0, 0.3), e + W_ON, 0.4)
r.chord(e + W_SHOCK, [57, 60, 63, 69], 1.2, "strings", 96)
sfx(water(5.0, 0.45), e + W_WILD, 0.45)
sfx(whoosh(0.6), e + W_WILD, 0.35)
sfx(splash(), e + W_HIT, 0.5)
sfx(sfx_meow(), MEOWS[2], 0.4)
for i in range(10):
    r.note(e + W_HIT + i * 0.3, 52 + i, 0.3, "pizz", 62 + i * 3)
for tt in (e + 16.4, e + 16.7, e + 17.0, e + 17.3):
    sfx(splash(), tt, 0.18)
for tt in (e + 17.0, e + 17.4, e + 17.8):
    r.note(tt, 45 - (tt > e + 17.5) * 2, 0.35, "pizz", 78)
r.chord(e + W_STAMP, [38, 45, 50, 53], 2.0, "piano", 90)
sfx(thud(), e + W_STAMP, 0.45)
# 3. cenoura
e = T["e3"]
for a, b, c in each(e + 2.5, e + 21, [C, AM, G, D]):
    pad(a, b, c, 44, "strings")
    arp(a, b, c, BEAT, 44, "celesta", pat=(0, 1, 2, 3, 2, 1))
    low(a, b, c, 48, cello=False)
for k in range(3):
    r.note(e + C_PULL + 0.8 + k * 1.3, 52 + k, 0.8, "bassbow", 70)
sfx(plop(), e + C_POP, 0.5)
sfx(whoosh(), e + C_POP, 0.35)
sfx(thud(), e + C_POP + 1.2, 0.35)
r.chord(e + C_FLEE - 0.4, [57, 60, 63, 69], 1.2, "strings", 100)
sfx(sfx_meow(), MEOWS[3], 0.4)
for i in range(6):
    r.note(e + C_FLEE + i * 0.12, 62 + i * 2, 0.2, "pizz", 70)
for tt in (e + C_BIRD + 0.8, e + C_BIRD + 1.1, e + C_TAKE + 0.9):
    sfx(chirp(), tt, 0.35)
sfx(whoosh(), e + C_TAKE, 0.35)
for i, tt in enumerate((e + 17.4, e + 17.8, e + 18.2)):
    r.note(tt, [57, 55, 53][i], 0.35, "pizz", 78)
r.chord(e + C_STAMP, [38, 45, 50, 53], 2.0, "piano", 90)
sfx(thud(), e + C_STAMP, 0.45)
# final
e = T["fim"]
for a, b, c in each(e, e + 3.4, [EM, C]):
    pad(a, b, c, 44, "strings")
for a, b, c in each(e + F_SLEEP, e + F_WAKE, [G, EM, C], 3.2):
    pad(a, b, c, 40, "slow")
    low(a, b, c, 44, cello=False)
    arp(a, b, c, BEAT, 38, "celesta")
for tt in (e + 4.6, e + 6.4):
    sfx(sfx_snore(1.6), tt, 0.3)
for i in range(5):
    r.note(e + F_SPROUT + i * 0.3, 74 + i * 2, 0.5, "celesta", 60)
sfx(sfx_pop(), e + F_SPROUT + 0.2, 0.25)
r.chord(e + F_WAKE, [55, 59, 62, 69], 1.0, "strings", 90)
sfx(sfx_meow(), MEOWS[4], 0.35)
for a, b, c in each(e + F_HIGH, e + 12.2, [G, C], 1.6):
    r.chord(a, [c["c"][0] + 12, c["c"][1] + 12, c["c"][2] + 12, c["c"][0] + 24], 1.8, "celesta", 66, roll=0.06)
    r.chord(a, c["c"], 1.8, "harp", 62, roll=0.05)
for i, nt in enumerate([86, 83, 79, 74, 79, 83]):
    r.note(e + F_HIGH + 0.2 + i * 0.3, nt, 0.5, "celesta", 60)
tema = [(67, 0.8), (71, 0.8), (74, 1.6), (71, 0.8), (67, 0.8), (66, 1.6)]
tt = T["cartao"] + 0.2
for nt, d in tema:
    r.note(tt, nt + 12, d * 1.05, "flute", 74)
    r.note(tt, nt, d, "piano", 68)
    tt += d
r.chord(T["cartao"] + 4.4, [43, 50, 59, 67], 4.0, "strings", 70)
r.chord(T["cartao"] + 4.4, [43, 47, 50, 55, 59], 4.0, "piano", 70, roll=0.06)
sfx(sfx_meow(), MEOWS[5], 0.4)
sfx(sfx_meow(), MEOWS[0], 0.4)
sfx(sfx_meow(), MEOWS[1], 0.4)

if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_jardim.wav"))
    music = r.render()
    n = int(TOTAL * SR)
    sf = m.bus["sfx"][:n]
    mix_down(music * 2.6, sf, out, TOTAL, sfx_gain=0.5)
    print(out)
