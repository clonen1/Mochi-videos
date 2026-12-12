"""Som de 'Eu prometi não tocar na árvore' (10 s): caixa de música lenta, cordas, contrabaixo, pizzicato e sininhos.

0-1.1 pata a avançar (pizz) | 1.1 a planta aponta | 2.5-3.3 pata outra vez | 3.3 aponta | 4.4 toque (sino)
5.0 bola solta-se, 5.35 cai | 5.55 salta para a árvore | 5.9-6.7 abana (sininhos) | 6.95 estrela (triunfo) | 9.45 desce
"""
import os
import subprocess

import numpy as np
from scipy.io import wavfile

from mochi_audio import Mix, celesta, harp_gliss, lp, midi, sfx_meow, soft_hit
from mochi_real import Real, mix_down

TOTAL = 10.0
MEOWS = [1.22, 5.5, 7.15]


def build():
    r = Real(TOTAL, humanize=0.008)
    # fundo lento em Sol maior, dois segundos e meio por acorde; acaba na dominante para voltar ao início
    for t0, root, ch in [(0.0, 43, [55, 59, 62, 67]), (2.5, 40, [55, 59, 64, 67]), (5.0, 36, [55, 60, 64, 67]),
                         (7.0, 43, [55, 59, 62, 71]), (8.75, 38, [54, 57, 62, 66])]:
        d = {0.0: 2.5, 2.5: 2.5, 5.0: 2.0, 7.0: 1.75, 8.75: 1.25}[t0]
        r.chord(t0, ch, d + 0.15, "strings", vel=46)
        r.note(t0, root, d + 0.1, "bassbow", 62)
        r.note(t0, root + 12, d, "cello", 50)
        r.note(t0, root, 1.6, "bass", 62)
    for t, n in [(0.0, 71), (0.6, 74), (1.55, 76), (2.05, 74), (2.55, 71), (4.35, 79), (7.0, 79), (7.4, 83), (7.8, 86),
                 (8.4, 83), (8.8, 81), (9.3, 78), (9.7, 74)]:
        r.note(t, n, 1.0, "celesta", 62)
    for t, n in [(0.15, 55), (0.4, 57), (0.65, 59), (0.9, 62), (2.55, 55), (2.75, 57), (2.95, 59), (3.15, 62),
                 (3.55, 60), (3.7, 59), (4.0, 62), (4.18, 64)]:
        r.note(t, n, 0.35, "pizz", 82)
    music = r.render()

    m = Mix(TOTAL)

    def ting(t, n, g=0.2, d=0.9):
        m.add(celesta(midi(n), d), t, g, "sfx")

    for t in (1.1, 3.3):                        # a planta aponta
        ting(t, 86, 0.2, 0.5)
        ting(t + 0.09, 91, 0.2, 0.6)
    ting(4.4, 91, 0.34, 1.4)                    # toque na bola
    for t in (4.62, 4.8, 4.95):
        ting(t, 88, 0.14, 0.4)
    m.add(harp_gliss([79, 74, 71, 67, 62], 0.06, 0.6), 5.02, 0.22, "sfx")
    ting(5.35, 84, 0.34)
    ting(5.55, 84, 0.2, 0.5)
    m.add(soft_hit(), 5.88, 0.4, "sfx")
    for i in range(11):                         # árvore a abanar
        ting(5.92 + 0.072 * i, [79, 83, 86, 88, 91][(i * 3) % 5], 0.12, 0.4)
    m.add(harp_gliss([55, 62, 67, 71, 74, 79, 83], 0.055, 0.8), 6.55, 0.26, "sfx")
    for i, n in enumerate([83, 86, 91]):        # estrela na cabeça
        ting(6.98 + 0.07 * i, n, 0.24, 1.4)
    m.add(harp_gliss([79, 74, 71, 67, 62], 0.08, 0.6), 9.42, 0.2, "sfx")
    m.add(soft_hit(), 9.8, 0.18, "sfx")
    ting(9.84, 83, 0.14, 0.4)
    for t, g in zip(MEOWS, (0.34, 0.3, 0.42)):
        m.add(lp(sfx_meow(), 2600), t, g, "sfx")
    return music, m.bus["sfx"]


def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(out.rsplit("I:", 1)[1].split("LUFS")[0])


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "musica", "musica_arvore.wav")
    music, sfx = build()
    mix_down(music, sfx, out, TOTAL, wet=0.24, fade=0.08)
    sr, y = wavfile.read(out)
    g = min(10 ** ((-16.9 - lufs(out)) / 20), 32000 / np.abs(y).max())
    wavfile.write(out, sr, (y * g).astype(np.int16))
    print(os.path.abspath(out), lufs(out))
