"""Som de 'Mochi e o aspirador' (10 s, Ré menor -> Fá maior). Instrumentos reais (SoundFont), sem bateria.

0-1.3    pizzicatos a aproximar-se, contrabaixo | motor suave | miado 0.15
1.5-2.05 harpa a subir (salto) | 2.1-4.6 piano e pizzicato, ar de importante | BIP 3.45
4.6-5.7  centrifugação: tremolo de cordas a subir | miado 4.95
5.7-6.55 glissando de harpa (voo) | 6.55 pancada macia (PUF)
7.0-9.15 marcha real calma: cordas, flauta, harpa, celesta na coroa | miado 7.9
9.15-10  corrida de pizzicatos e volta ao tema do início (loop)
"""
import os

import numpy as np
from scipy.io import wavfile

from mochi_audio import RNG, SR, Mix, bell, celesta, lp, midi, sfx_meow, soft_hit
from mochi_real import Real, mix_down

TOTAL = 10.0
MEOWS = [0.15, 4.95, 7.9]
GAIN_DB = 0.0   # ajustado depois de medir o loudness

r = Real(TOTAL, humanize=0.006)
m = Mix(TOTAL)


def motor(dur, f=82.0):
    """Zumbido macio do aspirador: ruído filtrado e um grave redondo."""
    t = np.arange(int(dur * SR)) / SR
    x = lp(RNG.normal(0, 1, len(t)), 500) * 0.55 + 0.35 * np.sin(2 * np.pi * f * t) + 0.12 * np.sin(2 * np.pi * f * 2 * t)
    env = np.clip(t / 0.12, 0, 1) * np.clip((dur - t) / 0.2, 0, 1)
    return x * env * (1 + 0.12 * np.sin(2 * np.pi * 15 * t))


# 0-1.4: aproximação (semitons a subir)
for i, (t, n) in enumerate([(0.0, 50), (0.22, 51), (0.44, 50), (0.66, 51), (0.86, 52), (1.04, 53), (1.2, 54)]):
    r.note(t + 0.01, n, 0.25, "pizz", 82 + i * 4)
    r.note(t + 0.01, n - 12, 0.3, "bass", 76)
r.chord(0.0, [62, 65, 69], 1.45, "strings", 52)
m.add(motor(1.7), 0.0, 0.09, "sfx")

# 1.5: salto
for i, n in enumerate([50, 57, 62, 65, 69, 74, 77]):
    r.note(1.48 + i * 0.07, n, 0.9, "harp", 70 + i * 4)
r.note(2.07, 38, 0.8, "bass", 80)

# 2.1-4.6: pose de corajoso
for t0, ch, root in [(2.15, [58, 62, 65], 46), (3.95, [57, 60, 65], 41)]:
    r.chord(t0, ch, 1.2 if t0 < 3 else 0.75, "slow", 55)
    r.note(t0, root, 1.0, "cello", 70)
for t, n in [(2.35, 70), (2.7, 74), (3.05, 77), (3.95, 72), (4.25, 77)]:
    r.note(t, n, 0.8, "piano", 74)
for t, n in [(2.5, 58), (2.9, 62), (4.1, 57)]:
    r.note(t, n, 0.3, "pizz", 70)
m.add(bell(midi(88), 0.16, 0.2), 3.45, 0.13, "sfx")
m.add(bell(midi(88), 0.22, 0.2), 3.62, 0.13, "sfx")
r.note(3.5, 45, 0.35, "pizz", 90)

# 4.6-5.7: centrifugação
tt, i = 4.6, 0
while tt < 5.68:
    r.note(tt, 45 + int((tt - 4.6) * 6), 0.1, "strings", 62 + i * 3)
    r.note(tt, 57 + int((tt - 4.6) * 6) + (i % 2), 0.1, "pizz", 58 + i * 3)
    tt += 0.085
    i += 1
r.note(4.6, 33, 1.15, "bassbow", 78)
m.add(motor(1.5, 58.0), 4.6, 0.1, "sfx")

# 5.7-6.55: voo
for i, n in enumerate([60, 64, 65, 69, 72, 76, 77, 81, 84, 81]):
    r.note(5.72 + i * 0.075, n, 0.9, "harp", 78)
r.chord(5.75, [64, 67, 72], 0.8, "strings", 55)

# 6.55: aterragem
m.add(soft_hit(), 6.55, 0.32, "sfx")
r.note(6.56, 29, 0.5, "bass", 90)

# 7.0-9.15: marcha real
r.chord(7.0, [53, 57, 60, 65], 0.75, "slow", 74)
r.chord(7.75, [58, 62, 65, 70], 0.72, "slow", 74)
r.chord(8.47, [55, 60, 64, 67], 0.7, "slow", 74)
for t, n in [(7.0, 41), (7.75, 46), (8.47, 48)]:
    r.note(t, n, 0.7, "cello", 84)
    r.note(t, n - 12, 0.7, "bass", 78)
    r.note(t + 0.38, n + 12, 0.25, "pizz", 68)
for t, n, d in [(7.05, 72, 0.3), (7.38, 77, 0.35), (7.75, 81, 0.5), (8.28, 79, 0.18), (8.47, 76, 0.28), (8.78, 77, 0.38)]:
    r.note(t, n, d, "flute", 80)
    r.note(t, n - 12, d + 0.3, "piano", 62)
r.chord(7.34, [77, 81, 84], 1.0, "harp", 70, roll=0.05)
m.add(celesta(midi(89), 1.0), 7.35, 0.12, "sfx")
m.add(motor(2.0, 76.0), 6.9, 0.035, "sfx")

# 9.15-10: turbo, queda e regresso ao pânico
m.add(motor(0.85, 96.0), 9.15, 0.11, "sfx")
for i, n in enumerate([81, 77, 74, 69, 65, 62]):
    r.note(9.18 + i * 0.045, n, 0.2, "pizz", 88)
r.note(9.46, 38, 0.4, "bass", 92)
for t, n in [(9.56, 49), (9.78, 50)]:
    r.note(t, n, 0.22, "pizz", 80)
    r.note(t, n - 12, 0.25, "bass", 74)
r.chord(9.5, [62, 65, 69], 0.5, "strings", 48)

m.add(sfx_meow(), MEOWS[0], 0.38, "sfx")
m.add(sfx_meow(), MEOWS[1], 0.34, "sfx")
m.add(sfx_meow(), MEOWS[2], 0.24, "sfx")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_aspirador.wav")
    mix_down(r.render(), m.bus["sfx"], out, TOTAL, wet=0.24, fade=0.12)
    if GAIN_DB:
        sr, y = wavfile.read(out)
        y = np.clip(y * 10 ** (GAIN_DB / 20), -32767, 32767)
        wavfile.write(out, sr, y.astype(np.int16))
    print(os.path.abspath(out))
