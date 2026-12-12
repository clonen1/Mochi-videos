"""Som do Short 'portatil' (10 s): piano, harpa, violoncelo e contrabaixo reais, lento e quente (Sol menor).

Efeitos sincronizados: teclas, queda, aterragem, 'mmmm' a teclar, ronrom, toque da chamada, entrada de cada gato,
miados, bolhas do peixe e salto final. O tema do início regressa em 9.45 para o loop.
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import RNG, SR, Mix, bell, celesta, deg, hp, lp, midi, sfx_meow, sfx_snore
from mochi_real import Real, mix_down

TOTAL = 10.0
LAND, TYPE_END, RING, CALL, CHEF, FISH_IN, FISH_END = 0.8, 3.5, 4.1, 4.5, 5.85, 7.05, 7.85
MEOWS = [1.05, 8.15]
TILE_MEOWS = [4.75, 5.08, 5.45, 6.15]            # Você, Colega, Cliente, Chefe
HERE = os.path.dirname(os.path.abspath(__file__))


def tecla(g=1.0):
    n = int(0.045 * SR)
    t = np.arange(n) / SR
    return hp(lp(RNG.normal(0, 1, n), 4200), 1100) * np.exp(-t * 130) * g


def baque():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 120 * np.exp(-t * 22) + 48
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9) + lp(RNG.normal(0, 1, n), 700) * np.exp(-t * 28) * 0.6


def sopro(dur, sobe=False):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = lp(RNG.normal(0, 1, n), 1600 if sobe else 1100)
    return x * np.sin(np.pi * t / dur) ** 2 * 0.3


def bolha(f0=380):
    t = np.arange(int(0.12 * SR)) / SR
    f = f0 * (1 + 3.2 * t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.12) ** 2


def ronrom(dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = lp(RNG.normal(0, 1, n), 260) * (0.55 + 0.45 * np.sin(2 * np.pi * 26 * t))
    return x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.85 * t)) * np.sin(np.pi * t / dur) ** 0.5


def tom(x, semitons):
    """Muda o tom por reamostragem."""
    r = 2 ** (semitons / 12)
    return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


def musica():
    r = Real(TOTAL + 0.5, humanize=0.006)

    def compasso(t, baixo, acorde, dur, vel=62):
        r.note(t, baixo, dur, "bassbow", vel + 14)
        r.note(t, baixo + 12, dur, "cello", vel)
        r.chord(t, acorde, dur, "slow", vel - 18)
        r.chord(t + 0.02, acorde, dur, "piano", vel - 6, roll=0.05)

    # tema (0-0.8): piano a subir enquanto o gato cai
    compasso(0.0, 31, [55, 58, 62], 0.85)
    for i, n in enumerate([74, 70, 67]):
        r.note(0.08 + 0.22 * i, n, 0.5, "piano", 66)
    # o gato no teclado: passo calmo e brincalhão
    for t, b, ch in [(0.82, 31, [55, 58, 62]), (1.95, 36, [55, 60, 63]), (3.05, 39, [55, 58, 63])]:
        compasso(t, b, ch, 1.1)
        for i, n in enumerate(ch):
            r.note(t + 0.28 + 0.27 * i, n + 12, 0.45, "harp", 62)
    # reunião
    compasso(CALL, 34, [53, 58, 62], 1.35, 66)
    compasso(CHEF, 27, [55, 58, 63], 1.2, 70)
    for t, n in zip(TILE_MEOWS, [70, 74, 77, 67]):
        r.note(t - 0.04, n, 0.6, "harp", 74)
    # o peixe: quase silêncio, violoncelo a descer
    for t, n in [(7.1, 50), (7.35, 46), (7.6, 43)]:
        r.note(t, n, 0.4, "cello", 72)
    # cartão final: resolução quente
    compasso(7.85, 36, [55, 60, 63], 0.8)
    compasso(8.65, 38, [54, 57, 62], 0.85)
    for i, n in enumerate([72, 75, 79, 74]):
        r.note(7.95 + 0.32 * i, n, 0.7, "piano", 66)
    for i, n in enumerate([62, 67, 70, 74, 79]):
        r.note(9.42 + 0.06 * i, n, 0.45, "harp", 58 + 4 * i)
    r.note(9.5, 31, 0.5, "bassbow", 66)
    r.chord(9.5, [55, 58, 62], 0.5, "slow", 44)
    return r


def efeitos():
    m = Mix(TOTAL)
    add = lambda x, at, g: m.add(x, at, g, "sfx")
    for t in (0.04, 0.13, 0.19, 0.31, 0.40, 0.47, 9.62, 9.7, 9.8, 9.86, 9.94):   # mãos a teclar
        add(tecla(), t, 0.22)
    add(sopro(0.55), 0.25, 0.5)
    add(baque(), LAND, 0.55)
    for t in np.arange(LAND, LAND + 0.2, 0.022):
        add(tecla(), t, RNG.uniform(0.2, 0.5))
    add(bolha(300), LAND + 0.1, 0.22)
    add(sfx_meow(), MEOWS[0], 0.42)
    for i, t in enumerate(np.arange(1.0, TYPE_END, 0.085)):                       # mmmm
        add(tecla(), t + RNG.uniform(-0.012, 0.012), 0.16 + 0.05 * (i % 3 == 0))
    add(ronrom(1.9), 2.0, 0.6)
    add(bolha(420), 3.2, 0.2)
    add(tecla(), 4.05, 0.7)
    for i, t in enumerate((RING, RING + 0.2)):                                    # toque da chamada
        add(bell(midi(deg(10)), 0.3, 0.3), t, 0.18)
        add(bell(midi(deg(13)), 0.3, 0.3), t + 0.09, 0.18)
    for t, semi, g in zip(TILE_MEOWS, [0, 3, 6, -7], [0.3, 0.3, 0.3, 0.36]):
        add(tom(sfx_meow(), semi), t, g)
    add(sfx_snore(1.0), 5.9, 0.35)
    add(sopro(0.3), FISH_IN - 0.1, 0.45)
    add(baque(), FISH_IN + 0.42, 0.12)
    for i, f in enumerate((330, 270, 220)):
        add(bolha(f), FISH_IN + 0.5 + 0.11 * i, 0.3)
    add(sfx_meow(), MEOWS[1], 0.4)
    add(ronrom(1.0), 8.5, 0.45)
    add(sopro(0.5, True), 9.48, 0.6)
    add(celesta(midi(deg(15)), 0.4), 9.55, 0.07)
    return m.bus["sfx"]


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)[-1])


if __name__ == "__main__":
    out = os.path.join(HERE, "..", "musica", "musica_portatil.wav")
    mix_down(musica().render(), efeitos(), out, TOTAL, wet=0.24, fade=0.04, sfx_gain=0.9)
    gain = -17.0 - loudness(out)
    sr, y = wavfile.read(out)
    wavfile.write(out, sr, np.clip(y * 10 ** (gain / 20), -32767, 32767).astype(np.int16))
    print(os.path.abspath(out), loudness(out))
