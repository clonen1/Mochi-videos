"""Short 'O Mochi contra o banho' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-1.9    a cambalear no bordo da banheira, quase a cair para trás | 'Banho? NEM PENSAR!'
1.9-3.1  inclina-se sobre a água, em câmara lenta | 'Ai... ai, ai...'
3.1-4.0  salto mortal até ao varão | 4.0-5.2 pendurado de cabeça para baixo | 'Modo ninja.'
5.2-5.9  largada com cambalhota até ao banco | 5.9-7.0 pose orgulhosa | 'Totalmente SECO.'
7.0-7.8  o pato salta até à alavanca (QUAC 7.55) | 'Pato... NÃO.'
7.8-9.0  o chuveiro apanha-o | 'Traído por um PATO.'
9.0-9.45 sacode-se | 9.45-10 salta de volta ao bordo (liga ao início)
"""
import math
import re

from mochi_cena import burst, card, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_banho import (HEAD_X, LEVER_Y, PIPE_X, ROD_Y, STOOL_X, STOOL_Y, banco, banheira_frente, banheira_tras,
                               bolhas_ar, brilhos, cano, chuva, defs, frascos, molhado, parede, pato, rim_y, salpicos,
                               vapor, varao)
from mochi_saida import render
from mochi_segue import segue
from musica_banho import MEOWS, TOTAL

RX = 368                      # sítio do Mochi no bordo
S_RIM, S_ROD, S_ST = 1.55, 1.25, 1.36
HIP = 142                     # distância do centro do desenho (190,230) até às patas
ROD_X = 400
DUCK_HOME = 600


def lerp(a, b, k):
    return a + (b - a) * k


def standing(fx, fy, s, rot):
    """Pose (centro x, centro y, escala, rotação) com as patas assentes em (fx, fy)."""
    a = math.radians(rot)
    return fx + s * HIP * math.sin(a), fy - s * HIP * math.cos(a), s, rot


def flight(p0, p1, k, arc):
    x, y, s, r = (lerp(a, b, k) for a, b in zip(p0, p1))
    return x, y - arc * 4 * k * (1 - k), s, r


def wobble(u):
    """Cambaleio no bordo; u é o tempo relativo ao início do ciclo (pode ser negativo)."""
    return -15 - 11 * math.cos(2 * math.pi * u / 0.8) + 3 * math.sin(2 * math.pi * u / 0.4)


def rim_pose(rot):
    return standing(RX, rim_y(RX) + 5, S_RIM, rot)


def lean(t):
    if t < 1.9:
        return rim_pose(wobble(t))
    base = wobble(1.9)
    if t < 2.7:
        return rim_pose(lerp(base, -35, ease((t - 1.9) / 0.8)))
    return rim_pose(-35 + 3.5 * math.sin((t - 2.7) * 38))


def rod_pose(t):
    swing = 17 * math.sin((t - 4.0) * 2 * math.pi / 0.9) * math.exp(-(t - 4.0) * 0.35)
    return standing(ROD_X, ROD_Y + 4, S_ROD, 180 + swing)


def stool(rot=0.0):
    return standing(STOOL_X, STOOL_Y + 6, S_ST, rot)


def pose(t):
    if t < 3.1:
        return lean(t)
    if t < 4.0:                                    # salto mortal: roda até ficar de cabeça para baixo
        p0, p1 = lean(3.1), rod_pose(4.0)
        p0 = (*p0[:3], p0[3])
        return flight(p0, (*p1[:3], p1[3] + 360), ease((t - 3.1) / 0.9) * 0.4 + (t - 3.1) / 0.9 * 0.6, 150)
    if t < 5.2:
        return rod_pose(t)
    if t < 5.9:
        p0, p1 = rod_pose(5.2), stool()
        return flight(p0, (*p1[:3], 360), (t - 5.2) / 0.7, 190)
    if t < 9.45:
        return stool()
    p1 = rim_pose(wobble(0.0))                     # salto de volta ao bordo
    k = (t - 9.45) / (TOTAL - 9.45)
    return flight(stool(), p1, k, 200)


def face(t):
    if t < 1.9:
        return "shock", False
    if t < 3.1:
        return "sad", False
    if t < 4.0:
        return "shock", False
    if t < 5.2:
        return "angry", False
    if t < 5.9:
        return "shock", False
    if t < 7.15:
        return "happy", False
    if t < 8.05:
        return "shock", False
    if t < 9.0:
        return "sad", False
    if t < 9.45:
        return "angry", True
    return "shock", False


def duck(t):
    """(x, y, rotação, esmagado, olhar)."""
    home = (DUCK_HOME, rim_y(DUCK_HOME) - 4)
    hit = (PIPE_X - 70, LEVER_Y - 8)
    if t < 6.9:
        return home[0], home[1] + 3 * math.sin(2 * math.pi * 5 * t / TOTAL), 5 * math.sin(2 * math.pi * 7 * t / TOTAL), 0, -1 if t < 5.9 else 1
    if t < 7.15:                                   # agacha-se
        return home[0], home[1], 0, math.sin(math.pi * (t - 6.9) / 0.25), 1
    if t < 7.65:
        k = (t - 7.15) / 0.5
        return lerp(home[0], hit[0], k), lerp(home[1], hit[1], k) - 150 * 4 * k * (1 - k), lerp(-20, 25, k), 0, 1
    if t < 9.05:
        k = ease((t - 7.65) / 0.35)
        return lerp(hit[0], home[0], k), lerp(hit[1], home[1], k) - 90 * 4 * k * (1 - k), 0, 0, 1
    return home[0], home[1] + 3 * math.sin(2 * math.pi * 5 * t / TOTAL), 5 * math.sin(2 * math.pi * 7 * t / TOTAL) * ease((t - 9.05) / 0.3), 0, -1


def frame_svg(t):
    cx, cy, s, rot = pose(t)
    expr, blink = face(t)
    wet = ease((t - 7.95) / 0.3) * (1 - ease((t - 9.05) / 0.4))
    sq = 0.07 * ease((t - 7.9) / 0.15) * (1 - ease((t - 9.0) / 0.2))       # encolhido debaixo de água
    shake = math.sin((t - 9.0) * 2 * math.pi * 7) * math.sin(math.pi * (t - 9.0) / 0.45) if 9.0 <= t < 9.45 else 0.0
    cx += 28 * shake
    rot += 13 * shake
    cy += sq * 142 * s
    if 5.9 <= t < 6.15:                            # aterragem
        sq = 0.1 * math.sin(math.pi * (t - 5.9) / 0.25)
        cy += sq * 142 * s
    cat_svg = mochi(expr, blink, mouth_open=meow_open(t, MEOWS + [MEOWS[-1] - TOTAL]))
    airborne = 3.1 <= t < 5.9 or t >= 9.45 or t < 3.1
    if airborne:                                   # sem sombra de chão no ar ou no bordo
        cat_svg = re.sub(r'fill="#3A2410" opacity="[\d.]+"', 'fill="#3A2410" opacity="0"', cat_svg)
    cat = (f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({rot:.2f}) scale({s * (1 + sq * .6):.3f},{s * (1 - sq):.3f}) '
           f'translate(-190,-230)">{cat_svg}{molhado(t, wet)}</g>')

    lever = ease((t - 7.58) / 0.12) * (1 - ease((t - 9.0) / 0.2))
    water = ease((t - 7.8) / 0.18) * (1 - ease((t - 8.95) / 0.2))
    dx, dy, dr, dsq, look = duck(t)
    swing = 12 * math.sin((t - 4.0) * 7) * math.exp(-(t - 4.0) * 1.2) if t >= 4.0 else 0.0

    parts = [defs(), parede(), frascos(), vapor(t, TOTAL, False), banheira_tras(t), bolhas_ar(t, TOTAL), varao(swing),
             cano(lever), banheira_frente(t), banco()]
    puddle = ease((t - 8.0) / 0.5) * (1 - ease((t - 9.2) / 0.5))
    if puddle > 0.01:
        parts.append(f'<ellipse cx="885" cy="1640" rx="{190 * puddle:.0f}" ry="{36 * puddle:.0f}" fill="#8FD6EF" '
                     f'stroke="#2F7FA8" stroke-width="5" opacity="{puddle:.2f}"/>')
    parts += [pato(dx, dy, dr, 1.0, dsq, look), cat, chuva(t, water), vapor(t, TOTAL, True)]
    if water > 0.3:
        for i in range(3):
            parts.append(salpicos((t * 2.3 + i / 3) % 1, HEAD_X + (i - 1) * 45, 960, seed=40 + i, n=6, power=0.65))
    for i, t0 in enumerate((9.02, 9.13, 9.24)):
        parts.append(salpicos((t - t0) / 0.42, STOOL_X, 1130, seed=60 + i, n=22, power=1.15, todos=True))
    parts += [
        salpicos((t - 2.75) / 0.5, 140, 1180, seed=12, n=9, power=0.6),
        brilhos(fade(t, 6.0, 7.15, 0.12, 0.12), t),
        burst(1 - ease((t - 0.65) / 0.2) if t < 1 else ease((t - 9.7) / 0.12), 870, 760, "MIAU!", 62, r=118),
        burst(fade(t, 4.05, 4.75, 0.08, 0.15), 880, 890, "HOP!", 66, r=120),
        burst(fade(t, 7.5, 8.05, 0.06, 0.15), 430, 880, "QUAC!", 62, color="#C96A12", r=125),
        burst(fade(t, 7.95, 8.75, 0.07, 0.18), 350, 1000, "SPLASH!", 60, color="#2F6E9E", r=150),
        card(1 - ease((t - 1.75) / 0.15), "Hora do banho?", "NEM PENSAR!", y=250, s1=76, s2=84) if t < 2 else "",
        card(fade(t, 1.92, 3.1, 0.1, 0.1), "Não, não,", "NÃO...", y=250, s1=80, s2=90),
        card(fade(t, 3.15, 5.2, 0.12, 0.12), "Modo ninja:", "ATIVADO.", y=250, s1=76, s2=88),
        card(fade(t, 5.25, 7.0, 0.12, 0.12), "Resultado:", "100% SECO.", y=250, s1=70, s2=90),
        card(fade(t, 7.04, 7.9, 0.1, 0.08), "Pato...", "não te atrevas.", y=250, s1=80, s2=68),
        card(fade(t, 7.94, 9.45, 0.1, 0.12), "Traído por", "um PATO.", y=250, s1=76, s2=96),
        card(ease((t - 9.5) / 0.15), "Hora do banho?", "NEM PENSAR!", y=250, s1=76, s2=84) if t > 9.4 else "",
        segue(t, TOTAL, x=420, y=1750),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("banho", frame_svg, TOTAL)
