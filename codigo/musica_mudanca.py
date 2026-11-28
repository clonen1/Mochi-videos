"""Som de 'O Mochi muda de casa' (99 s, lento). Instrumentos reais pelo mochi_real.py; efeitos pelo mochi_audio.py.

O 'tema da casa' aparece em pedaços e incompleto no início e só se completa quando o Mochi encontra a manta.
chegada: piano e celesta | caixas: pizzicato e harpa | sol: guitarra e violoncelo | robô: pizzicato grave e valsa
site: piano e harpa | manta: piano sozinho, luzes, tema com flauta e cordas, canção de ninar | cartões: tema.
No fim acerta o volume para cerca de -17 LUFS.
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import SR, Mix, RNG, hp, lp, sfx_meow, sfx_pop, sfx_snore
from mochi_real import Real, mix_down
from tempos_mudanca import *  # noqa: F401,F403

C = dict(b=36, c=[55, 60, 64], t=[55, 60, 64, 67])
G = dict(b=43, c=[55, 59, 62], t=[55, 59, 62, 67])
AM = dict(b=45, c=[57, 60, 64], t=[57, 60, 64, 69])
F = dict(b=41, c=[57, 60, 65], t=[57, 60, 65, 69])
EM = dict(b=40, c=[55, 59, 64], t=[55, 59, 64, 67])
DM = dict(b=38, c=[57, 62, 65], t=[57, 62, 65, 69])

m = Mix(TOTAL)
r = Real(TOTAL)


def each(t0, t1, chords, bar=3.2):
    t, i = t0, 0
    while t < t1 - 0.2:
        yield t, min(t1, t + bar), chords[i % len(chords)]
        t += bar
        i += 1


def pad(a, b, c, vel=44, inst="slow"):
    r.chord(a, c["c"], b - a + 0.5, inst, vel)


def low(a, b, c, vel=50, cello=True):
    r.note(a, c["b"], b - a + 0.2, "bassbow", vel)
    if cello:
        r.note(a, c["b"] + 12, b - a + 0.2, "cello", vel - 10)


def arp(a, b, c, step=0.8, vel=46, inst="piano", pat=(0, 1, 2, 3, 2, 1), up=0):
    t, i = a, 0
    while t < b - 0.05:
        r.note(t, c["t"][pat[i % len(pat)]] + up, 2.0, inst, vel)
        t += step
        i += 1


def melody(t0, notes, inst="piano", vel=66, octave=0, beat=0.8):
    t = t0
    for nt, d in notes:
        if nt:
            r.note(t, nt + octave, d * beat * 1.08, inst, vel)
        t += d * beat
    return t


# tema da casa (Dó maior)
FRASE_A = [(76, 1), (79, 1), (81, 1.5), (79, 0.5), (76, 2)]
FRASE_B = [(74, 1), (76, 1), (77, 1.5), (74, 0.5), (72, 3)]


def sfx(x, t, g=0.4):
    m.add(x, t, g, "sfx")


def env(n, k):
    t = np.arange(int(n * SR)) / SR
    return t, np.exp(-t * k)


def thud(k=70):
    t, e = env(0.3, 14)
    return np.sin(2 * np.pi * k * t) * e + 0.3 * lp(RNG.normal(0, 1, len(t)), 500) * np.exp(-t * 30)


def cardboard():
    t, e = env(0.28, 16)
    return lp(RNG.normal(0, 1, len(t)), 1500) * e * 0.8


def whoosh(d=0.5):
    t = np.arange(int(d * SR)) / SR
    return lp(RNG.normal(0, 1, len(t)), 1800) * np.sin(np.pi * t / d) * 0.5


def beep(f=880, d=0.16):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.2 * np.sin(4 * np.pi * f * t)) * np.minimum(1, np.minimum(t * 80, (d - t) * 40)) * 0.5


def hum(d, lvl=0.5):
    """Zumbido macio do aspirador-robô."""
    t = np.arange(int(d * SR)) / SR
    x = lp(RNG.normal(0, 1, len(t)), 700) * 0.7 + 0.28 * np.sin(2 * np.pi * 98 * t) + 0.12 * np.sin(2 * np.pi * 196 * t)
    return x * np.minimum(1, np.minimum(t * 3, (d - t) * 3)) * lvl


def click():
    t, e = env(0.08, 90)
    return hp(RNG.normal(0, 1, len(t)), 2000) * e * 0.6


def purr(d):
    t = np.arange(int(d * SR)) / SR
    x = lp(RNG.normal(0, 1, len(t)), 240) * (0.55 + 0.45 * np.sin(2 * np.pi * 25 * t))
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.45 * t)) * np.minimum(1, np.minimum(t * 1.5, (d - t) * 1.5)) * 0.9


# ---------- chegada ----------
for a, b, c in each(0.0, 13.0, [C, AM, F, G], 3.2):
    pad(a, b, c, 40, "slow")
    low(a, b, c, 44, cello=False)
    arp(a, b, c, 0.8, 48)
melody(0.3, FRASE_A[:3], "celesta", 62)
sfx(cardboard(), 0.15, 0.2)
sfx(cardboard(), 1.45, 0.2)
sfx(click(), A_OPEN, 0.3)
r.chord(A_OPEN + 0.1, [60, 64, 67, 72], 1.6, "harp", 58, roll=0.07)
sfx(thud(90), A_OUT + 0.9, 0.2)
for i in range(4):                       # o eco do miado
    t0 = A_ECHO + 0.45 + i * 0.42
    sfx(sfx_meow(), t0, 0.2 * 0.62 ** i)
r.note(A_IDEA, 88, 1.6, "celesta", 74)
r.chord(A_IDEA, [64, 67, 72, 76], 2.0, "harp", 62, roll=0.07)
for i in range(6):
    r.note(11.8 + i * 0.22, 64 + [0, 3, 5, 8, 10, 12][i], 0.25, "pizz", 62)

# ---------- caixas ----------
e = T["caixas"]
for a, b, c in each(e, e + 18, [C, AM, DM, G], 3.0):
    pad(a, b, c, 36, "strings")
    for k in range(4):
        r.note(a + k * 0.75, (c["b"] + 12) if k % 2 == 0 else c["t"][k], 0.35, "pizz", 62)
    arp(a, b, c, 1.5, 36, "harp", up=12)
sfx(whoosh(), e + B_JUMP1, 0.25)
sfx(cardboard(), e + B_JUMP1 + 0.65, 0.4)
for k in range(5):
    sfx(cardboard(), e + 4.1 + k * 0.45, 0.14 + 0.03 * k)
    r.note(e + 4.1 + k * 0.45, 52 + k, 0.3, "pizz", 66 + 4 * k)
sfx(thud(), e + B_BURST, 0.45)
sfx(cardboard(), e + B_BURST, 0.55)
sfx(sfx_pop(), e + B_BURST, 0.25)
for i, nt in enumerate((67, 64, 60)):
    r.note(e + B_BURST + 0.8 + i * 0.32, nt, 0.4, "pizz", 70)
sfx(whoosh(0.7), e + B_BIG, 0.25)
sfx(whoosh(), e + B_JUMP2, 0.25)
for i, nt in enumerate((72, 67, 64, 60, 55, 48)):
    r.note(e + B_JUMP2 + 0.8 + i * 0.16, nt, 0.3, "pizz", 62)
for k in range(4):
    sfx(thud(120), e + B_TIP - 1.15 + k * 0.28, 0.14 + 0.03 * k)
sfx(thud(), e + B_TIP + 0.5, 0.5)
sfx(whoosh(0.9), e + B_ROLL, 0.3)
for i in range(7):
    r.note(e + B_ROLL + 1.2 + i * 0.14, 84 + (3 if i % 2 else 0), 0.3, "celesta", 54)

# ---------- o sol ----------
e = T["sol"]
for a, b, c in each(e, e + S_MOVE, [F, C], 2.3):
    pad(a, b, c, 42, "slow")
    arp(a, b, c, 0.4, 46, "guitar")
    low(a, b, c, 40, cello=False)
melody(e + S_FIND, FRASE_A[:4], "flute", 52, 0, 0.7)
for a, b, c in each(e + S_MOVE, e + 11, [DM, AM, DM, EM], 1.6):
    pad(a, b, c, 38, "strings")
    for k in range(2):
        r.note(a + k * 0.8, c["b"] + 12, 0.35, "pizz", 60)
for i, nt in enumerate((62, 60, 59, 57, 55)):
    r.note(e + S_WALL + i * 0.45, nt, 0.9, "cello", 62 - i * 3)
r.chord(e + S_GONE + 0.3, [45, 52, 57, 60], 2.4, "piano", 56, roll=0.12)

# ---------- aspirador-robô ----------
e = T["robo"]
for a, b, c in each(e, e + R_POP, [AM, EM], 1.8):
    pad(a, b, c, 30, "slow")
for k in range(8):
    r.note(e + R_SHAKE + k * 0.36, 45 + (k % 2), 0.22, "pizz", 48 + 4 * k)
for k in range(3):
    sfx(cardboard(), e + R_SHAKE + k * 1.0, 0.25)
sfx(beep(660), e + R_POP, 0.3)
sfx(beep(990), e + R_POP + 0.2, 0.3)
r.chord(e + R_POP, [57, 60, 63, 66], 1.1, "strings", 92)
sfx(hum(9.4, 0.4), e + R_POP + 0.4, 0.3)
sfx(whoosh(0.7), e + R_JUMP, 0.35)
for a, b, c in each(e + 5.4, e + R_FALL, [AM, DM, AM, EM], 0.96):
    for k in range(3):
        r.note(a + k * 0.32, c["b"] + (12 if k == 0 else 19), 0.25, "pizz", 70 if k == 0 else 52)
    pad(a, b, c, 34, "strings")
for tt in (R_BUMP1, R_BUMP2):
    sfx(thud(110), e + tt, 0.45)
    sfx(cardboard(), e + tt, 0.3)
sfx(whoosh(0.7), e + R_FALL, 0.35)
sfx(thud(90), e + R_RIDE, 0.35)
for a, b, c in each(e + R_RIDE, e + 14, [C, F, G, C], 1.05):   # valsa da boleia
    r.note(a, c["b"] + 12, 0.5, "pizz", 68)
    for k in (1, 2):
        r.chord(a + k * 0.35, c["c"], 0.3, "harp", 52)
    pad(a, b, c, 36, "strings")
melody(e + R_RIDE, [(79, 1), (76, 0.5), (77, 0.5), (81, 1), (79, 1), (83, 1), (84, 1.5)], "flute", 62, 0, 0.48)
sfx(whoosh(0.6), e + R_OFF, 0.3)

# ---------- o site ----------
e = T["site"]
for a, b, c in each(e, e + 9.6, [C, EM, F, G], 3.2):
    pad(a, b, c, 36, "slow")
    low(a, b, c, 38, cello=False)
    arp(a, b, c, 0.4, 40, "harp", pat=(0, 2, 1, 3), up=12)
    arp(a, b, c, 1.6, 38, "piano")
sfx(click(), e + P_SCR[0] + P_CLICK, 0.35)
for t0, n in ((P_NAME, 5), (P_FOOD, 8), (P_PLAY, 9), (P_SLEEP, 8)):
    for k in range(n):
        sfx(click(), e + P_SCR[0] + t0 + k * 0.075, 0.1)
sfx(click(), e + P_SCR[0] + P_MAKE, 0.35)
for i, nt in enumerate((72, 76, 79, 84)):
    r.note(e + P_SCR[0] + P_DONE + i * 0.1, nt, 0.8, "celesta", 68)
for a, b, c in each(e + 9.6, e + 12, [AM], 2.4):
    pad(a, b, c, 38, "strings")
    low(a, b, c, 40, cello=False)
melody(e + 10.0, [(76, 1), (79, 1), (81, 1.5)], "piano", 56, 0, 0.6)

# ---------- a manta ----------
e = T["manta"]
# primeira noite: piano sozinho
for a, b, c in each(e, e + M_BUMP, [AM, F, AM], 2.0):
    low(a, b, c, 34, cello=False)
    arp(a, b, c, 0.66, 38, "piano")
melody(e + 0.7, [(76, 1), (74, 1), (72, 2), (69, 2)], "piano", 54, 0, 0.7)
sfx(hum(3.6, 0.35), e + M_ROBOT, 0.28)
sfx(beep(740), e + M_ROBOT + 0.6, 0.18)
sfx(whoosh(0.7), e + 4.45, 0.28)
sfx(thud(110), e + M_BUMP, 0.45)
sfx(thud(), e + M_LAND, 0.45)
sfx(cardboard(), e + M_LAND, 0.4)
sfx(click(), e + M_LIGHTS[0], 0.55)
for i, nt in enumerate((60, 64, 67, 71, 72, 76, 79, 83, 84, 88, 91)):       # as luzes acendem uma a uma
    r.note(e + M_LIGHTS[0] + i * 0.19, nt, 1.4, "harp", 56 + i * 2)
    if i > 4:
        r.note(e + M_LIGHTS[0] + i * 0.19, nt, 1.0, "celesta", 46)
pad(e + M_LIGHTS[0], e + M_WALK + 1.2, C, 46, "slow")
low(e + M_LIGHTS[0], e + M_WALK + 1.2, C, 46)
sfx(beep(880, 0.1), e + M_LIGHTS[1], 0.15)
sfx(beep(1175, 0.14), e + M_LIGHTS[1] + 0.14, 0.15)
# o tema completo
t0 = e + M_WALK + 1.2
for a, b, c in each(t0, e + M_LIE, [C, AM, F, G], 1.9):
    pad(a, b, c, 52, "strings")
    low(a, b, c, 54)
    arp(a, b, c, 0.475, 46, "harp")
t1 = melody(t0, FRASE_A, "flute", 70, 0, 0.62)
melody(t0, FRASE_A, "piano", 62, -12, 0.62)
melody(t1, FRASE_B, "flute", 72, 0, 0.62)
melody(t1, FRASE_B, "piano", 62, -12, 0.62)
sfx(whoosh(0.5), e + M_DRAG, 0.2)
for k in range(5):
    sfx(thud(80), e + M_KNEAD + 0.45 + k * 0.4, 0.12)
# ninar
for a, b, c in each(e + M_LIE, e + 21.0, [F, C], 1.8):
    pad(a, b, c, 46, "slow")
    low(a, b, c, 44, cello=False)
    arp(a, b, c, 0.6, 42, "celesta")
melody(e + M_HOME + 0.1, [(81, 1), (79, 1), (76, 1.5), (74, 0.5), (72, 3)], "piano", 60, 0, 0.5)
r.chord(e + M_HOME + 0.3, [60, 64, 67, 72, 76], 2.8, "strings", 52, roll=0.18)
sfx(purr(3.6), e + M_LIE + 0.4, 0.28)
sfx(sfx_snore(1.5), e + M_HOME + 1.2, 0.18)

# ---------- cartões ----------
e = T["link"]
for a, b, c in each(e, T["fim"], [F, G], 1.5):
    pad(a, b, c, 40, "slow")
    low(a, b, c, 42, cello=False)
    arp(a, b, c, 0.5, 40, "harp", up=12)
e = T["fim"]
t1 = melody(e + 0.3, FRASE_A, "flute", 68, 0, 0.5)
melody(e + 0.3, FRASE_A, "piano", 60, -12, 0.5)
melody(t1, [(74, 1), (76, 1), (74, 1), (72, 3)], "flute", 68, 0, 0.5)
melody(t1, [(62, 1), (64, 1), (62, 1), (60, 3)], "piano", 60, 0, 0.5)
for a, b, c in each(e, e + 4.6, [C, F, G], 1.55):
    pad(a, b, c, 42, "strings")
    low(a, b, c, 46)
r.chord(e + 4.6, [36, 48, 55, 60, 64], 2.4, "piano", 62, roll=0.1)
r.chord(e + 4.6, [55, 60, 64, 72], 2.4, "strings", 46)

# miados do Mochi (sincronizados com a boca)
for i, tt in enumerate(MEOWS):
    sfx(sfx_meow(), tt, 0.3 if i != 1 else 0.38)


def lufs(path):
    txt = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)[-1])


if __name__ == "__main__":
    out = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_mudanca.wav"))
    music = r.render()
    n = int(TOTAL * SR)
    mix_down(music * 2.6, m.bus["sfx"][:n], out, TOTAL, sfx_gain=0.5, fade=1.5)
    gain = 10 ** ((-17.0 - lufs(out)) / 20)
    sr, y = wavfile.read(out)
    y = y.astype(np.float64) / 32767 * gain
    over = np.abs(y) > 0.8                      # limitador suave só nos picos
    y[over] = np.sign(y[over]) * (0.8 + 0.17 * np.tanh((np.abs(y[over]) - 0.8) / 0.17))
    wavfile.write(out, sr, (y * 32767).astype(np.int16))
    print(out, "LUFS:", lufs(out))