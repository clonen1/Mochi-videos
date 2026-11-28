"""Short 'O Mochi contra a neve' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-2.0   à porta, a exigir sair (miados 9.8 do ciclo anterior e 1.0) | 'Quero sair. JÁ!'
2.0-3.6 o corpo todo avança e inclina-se, muito devagar, até UMA pata tocar na neve | 'Só uma patinha...'
3.6-5.3 a pata afunda: choque (3.6), salta para trás (4.2) e sacode o corpo todo | 'MAS O QUE É ISTO?!'
5.3-7.0 indignado, decide e volta para dentro | 'O inverno está CANCELADO.'
7.0-7.4 a porta fecha | 7.4-8.2 silêncio, MIAU atrás da porta (7.75)
8.2-8.7 a porta abre, 8.8-9.4 sai cheio de esperança | '3 segundos depois: Já é verão?'
9.4-10  continua a nevar: exige sair outra vez (liga ao início)
"""
import math

from mochi_cena import burst, card, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_neve import (DX1, borda_neve, buraco, defs, degrau, fundo, interior, monte_frente, neve, parede, porta,
                              salpicos)
from mochi_saida import render
from mochi_segue import segue
from musica_neve import MEOWS, TOTAL

CX = 480
S_OUT, FY_OUT = 1.8, 1428        # no degrau
S_IN, FY_IN = 1.34, 1365         # dentro de casa
PAW = (145, 362)                 # patinha da frente no desenho (só para saber onde cai a neve)


def lerp(a, b, k):
    return a + (b - a) * k


def pose_reach(k):
    """Corpo inteiro a avançar e inclinar-se (k de 0 a 1): (centro x, chão y, escala, rotação)."""
    return CX - 15 * k, FY_OUT + 112 * k, S_OUT + 0.07 * k, -20.0 * k


def point(pose, p):
    """Ponto do desenho do Mochi (espaço 380x400) no ecrã."""
    cx, fy, s, rot = pose
    a = math.radians(rot)
    x, y = p[0] - 190, p[1] - 378
    return cx + s * (x * math.cos(a) - y * math.sin(a)), fy + s * (x * math.sin(a) + y * math.cos(a))


SX, SY = point(pose_reach(1.0), PAW)     # onde a pata entra na neve


def reach_of(t):
    if t < 2.0:
        return 0.0
    if t < 2.8:                                   # avança, hesita
        return 0.7 * ease((t - 2.0) / 0.8)
    if t < 3.25:
        return 0.7 + 0.025 * math.sin(t * 36)
    if t < 3.55:
        return lerp(0.7 + 0.025 * math.sin(3.25 * 36), 1.0, ease((t - 3.25) / 0.3))
    if t < 4.2:                                   # congelado
        return 1.0
    return 1.0 - ease((t - 4.2) / 0.3)            # salta para trás


def shake_of(t):
    """Sacudidela do corpo todo: valor entre -1 e 1."""
    if not 4.55 <= t < 5.3:
        return 0.0
    env = ease((t - 4.55) / 0.1) * (1 - ease((t - 5.05) / 0.25))
    return math.sin((t - 4.55) * 2 * math.pi * 6.5) * env


def depth_of(t):
    """0 no degrau, 1 dentro de casa."""
    if t < 6.2:
        return 0.0
    if t < 6.95:
        return ease((t - 6.2) / 0.75)
    if t < 8.85:
        return 1.0
    return 1.0 - ease((t - 8.85) / 0.6)


def door_of(t):
    if t < 6.98:
        return 1.0
    if t < 7.4:
        return 1 - ease((t - 6.98) / 0.42)
    if t < 8.2:
        return 0.0
    return ease((t - 8.2) / 0.5)


def face_of(t):
    if t < 2.0:
        return "angry", False
    if t < 3.55:
        return "normal", False
    if t < 5.3:
        return "shock", False
    if t < 6.25:
        return "angry", False
    if t < 7.5:
        return "angry", True                      # olhos fechados, cheio de dignidade
    if t < 9.45:
        return "happy", False
    return "angry", False


def hop_of(t):
    # saltinhos de exigência: o ciclo continua de 9.5 até 1.9 do início
    u = t - TOTAL if t > 9.0 else t
    if -0.5 <= u < 1.9:
        env = ease((u + 0.5) / 0.15) * (1 - ease((u - 1.6) / 0.3))
        return 34 * abs(math.sin(math.pi * (u + 0.5) / 0.5)) * env
    if 4.2 <= t < 4.55:                           # salto com o choque
        return 120 * math.sin(math.pi * (t - 4.2) / 0.35)
    for a, b in ((6.2, 6.95), (8.85, 9.45)):      # passinhos
        if a <= t < b:
            return 24 * abs(math.sin(math.pi * (t - a) / ((b - a) / 3)))
    return 0.0


def frame_svg(t):
    d = depth_of(t)
    op_door = door_of(t)
    hop = hop_of(t)
    expr, blink = face_of(t)
    cx, fy, s, tilt = pose_reach(reach_of(t))
    s = lerp(s, S_IN, d)
    fy = lerp(fy, FY_IN, d)
    shake = shake_of(t)
    cx += 26 * shake
    tilt += 9 * shake
    if 3.65 <= t < 4.2:                           # arrepio
        cx += 4 * math.sin(t * 90)
    mouth = meow_open(t, [m for m in MEOWS if m != 7.75] + [MEOWS[-1] - TOTAL])
    X = cx - 190 * s
    Y = fy - 378 * s - hop
    cat = (f'<g transform="translate({X:.1f},{Y:.1f}) scale({s:.3f}) rotate({tilt:.1f},190,378)">'
           f'{mochi(expr, blink, mouth_open=mouth)}</g>')

    # marca na neve: aparece com a pata e a neve nova tapa-a antes do fim do ciclo
    hole = ease((t - 3.45) / 0.12) * (1 - ease((t - 6.6) / 2.0))
    sink = ease((t - 3.4) / 0.15) if 3.4 <= t < 4.23 else 0.0

    parts = [defs(), fundo(), neve(t, TOTAL, False), parede(), interior()]
    if d > 0.98:
        parts += [f'<g clip-path="url(#nvVao)">{cat}</g>', porta(op_door), degrau(op_door)]
    else:
        parts += [porta(op_door), degrau(op_door)]
    parts.append(monte_frente())
    parts.append(buraco(SX, SY, hole))
    if d <= 0.98:
        parts.append(cat)
    # montinho de neve por cima da pata que entrou
    parts += [
        borda_neve(SX, SY - 12, sink),
        salpicos((t - 3.55) / 0.6, SX, SY, seed=4, n=20, power=1.1),
        salpicos((t - 4.2) / 0.6, SX, SY - 10, seed=9, n=18, power=1.2),
    ]
    for i, t0 in enumerate((4.56, 4.68, 4.8, 4.92, 5.04)):     # flocos a voar do corpo todo
        for j, (px, py) in enumerate(((290, 1080), (680, 1060), (300, 1290), (690, 1280))):
            if (i + j) % 2 == 0:
                parts.append(salpicos((t - t0) / 0.5, px, py, seed=20 + 5 * i + j, n=8, power=0.9))
    parts.append(neve(t, TOTAL, True, clip_porta=True))

    # MIAU do ciclo (9.75 até 0.75 do início)
    u = t - TOTAL if t > 9.0 else t
    miau0 = ease((u + 0.3) / 0.08) * (1 - ease((u - 0.65) / 0.2))
    parts += [
        burst(miau0 if -0.3 <= u < 0.9 else 0, 872, 740, "MIAU!", 62, r=118),
        burst(fade(t, 1.0, 1.75, 0.08, 0.2), 872, 740, "MIAU!", 62, r=118),
        burst(fade(t, 3.58, 4.25, 0.05, 0.18), 872, 880, "BRR!", 70, color="#2F5E9E", r=122),
        burst(fade(t, 7.72, 8.35, 0.08, 0.15), DX1 - 60, 960, "MIAU!", 66, r=128),
        card(fade(t, -0.5, 1.97, 0.1, 0.15), "Abre a porta.", "Quero sair. JÁ!", y=250, s1=74, s2=70) if t < 5 else "",
        card(fade(t, 2.02, 3.55, 0.15, 0.08), "Com calma...", "só uma patinha.", y=250, s1=76, s2=66),
        card(fade(t, 3.6, 5.3, 0.07, 0.15), "MAS O QUE", "É ISTO?!", y=250, s1=86, s2=96),
        card(fade(t, 5.36, 7.35, 0.18, 0.15), "O inverno está", "CANCELADO.", y=250, s1=76, s2=88),
        card(fade(t, 7.42, 10.5, 0.18, 0.12), "3 segundos depois:", "Já é verão?", y=250, s1=62, s2=90),
        segue(t, TOTAL, x=480, y=1690),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("neve", frame_svg, TOTAL)
