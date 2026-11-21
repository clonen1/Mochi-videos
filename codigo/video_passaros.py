"""Vídeo 'O Mochi a ver pássaros' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-2.0   um pássaro pousa no ramo; o Mochi, na janela, treme, a mandíbula bate e a cauda abana | 'Eu a ver um pássaro'
2.0-4.5 chegam mais pássaros, o tremor aumenta | 'A minha mandíbula: tem vida própria.'
4.5-6.0 agacha-se (cauda ainda mais rápida) | 'Plano de ataque: perfeito.' | 6.0-6.5 salta e bate no vidro (TOC!)
6.5-9.4 escorrega, triste; os pássaros nem se mexem | 'Vidro: 1, Mochi: 0' | miado 7.6
9.5-10  volta um pássaro, o Mochi volta a tremer (liga ao início)
"""
import math

from mochi_cena import FONT, W, H, burst, card, ease, fade, meow_open, svg_doc
from mochi_props_passaros import galho, janela, mochi_cauda, passaro
from mochi_saida import render
from musica_passaros import MEOWS, TOTAL

S = 1.7
SILL = 1500
MY = SILL - 378 * S
X0, X1, Y0, Y1 = 110, 970, 580, SILL
BRANCH = (960, 760)
SPOT1, SPOT2 = (790, 690), (540, 695)


def lerp(a, b, u):
    return a + (b - a) * u


def bird1(t):
    """Pássaro 1: entra a voar (0-1.6), poisa, e sai (9.6-10), para ligar com o início."""
    start = (930, 640)
    if t < 1.6:
        u = ease(t / 1.6)
        return lerp(start[0], SPOT1[0], u), lerp(start[1], SPOT1[1], u) - 70 * math.sin(math.pi * u), True
    if t >= 9.6:
        u = ease((t - 9.6) / 0.4)
        return lerp(SPOT1[0], start[0], u), lerp(SPOT1[1], start[1], u) - 70 * math.sin(math.pi * u), True
    return SPOT1[0], SPOT1[1], False


def bird2(t):
    start = (1120, 620)
    if t < 2.2 or t >= 9.9:
        return None
    if t < 3.0:
        u = ease((t - 2.2) / 0.8)
        return lerp(start[0], SPOT2[0], u), lerp(start[1], SPOT2[1], u) - 60 * math.sin(math.pi * u), True
    if t >= 9.5:
        u = ease((t - 9.5) / 0.4)
        return lerp(SPOT2[0], start[0], u), lerp(SPOT2[1], start[1], u) - 60 * math.sin(math.pi * u), True
    hop = 0.0
    if 6.25 <= t < 6.6:
        hop = 40 * math.sin(math.pi * (t - 6.25) / 0.35)
    return SPOT2[0], SPOT2[1] - hop, False


def chatter_open(t):
    if 6.15 <= t < 9.7:
        return 0.0
    return max(0.0, min(1.0, 0.5 + 0.9 * math.sin(2 * math.pi * 5 * t)))


def mochi_state(t):
    """(deslocamento y, escala, expressão, ângulo da cauda, rotação, esmagamento)."""
    hop, sc, squash = 0.0, S, 1.0
    if t < 4.5:
        expr, amp = "shock", 12 + 10 * ease((t - 2) / 2.5)
    elif t < 6.0:
        expr, amp = "shock", 26
        squash = 1 - 0.07 * ease((t - 4.5) / 0.5)
    elif t < 6.5:
        u = (t - 6.0) / 0.5
        expr, amp = "shock", 20
        hop = 230 * math.sin(math.pi * min(1, u)) if u < 1 else 0
        sc = S + 0.28 * math.sin(math.pi * min(1, u))
        if u > 0.5:
            expr = "ko"
    elif t < 7.4:
        expr, amp = "ko", 4
    elif t < 9.6:
        expr, amp = "sad", 5
    else:
        expr, amp = "shock", 12
    ang = amp * math.sin(t * 15 if amp > 10 else t * 3)
    return hop, sc, expr, ang, squash


def frame_svg(t):
    bg, fr = janela(X0, Y0, X1, Y1)
    hop, sc, expr, ang, squash = mochi_state(t)
    shake = 0.0
    if t < 6.0 or t >= 9.6:
        shake = (3 + 3 * ease((t - 2) / 2.5)) * math.sin(t * 70) if t < 6.0 else 3 * math.sin(t * 70)
    cx = 540
    X = cx - 190 * sc + shake
    y = SILL - 378 * sc * squash - hop
    tilt = 2.5 * math.sin(t * 1.7) if t < 6 else (-4 if 7 <= t < 9.6 else 0)
    parts = [
        f'<rect width="{W}" height="{H}" fill="#FDEFD8"/>',
        f'<rect x="0" y="{SILL + 40}" width="{W}" height="{H - SILL - 40}" fill="#EBC99B"/>',
        bg,
        '<clipPath id="win"><rect x="%d" y="%d" width="%d" height="%d"/></clipPath><g clip-path="url(#win)">' % (X0, Y0, X1 - X0, Y1 - Y0),
        galho(*BRANCH),
    ]
    for pos, sit_flap in ((bird1(t), 0), (bird2(t), 0)):
        if pos is None:
            continue
        x, yy, flying = pos
        flap = math.sin(t * 30) if flying else 0.0
        tilt_b = 0 if flying else 5 * math.sin(t * 2.5 + x)
        parts.append(f'<g transform="translate({x:.0f},{yy:.0f}) scale(1.3)">{passaro(flap, not flying, -1, tilt_b)}</g>')
    parts.append('</g>')
    parts.append(fr)
    parts.append(f'<rect x="60" y="{SILL}" width="960" height="46" rx="10" fill="#D9B78A" stroke="#2B2B2B" stroke-width="6"/>')
    parts.append(f'<g transform="translate({X:.1f},{y:.1f}) scale({sc:.3f},{sc * squash:.3f}) rotate({tilt:.1f},190,378)">'
                 f'{mochi_cauda(expr, ang, mouth_open=chatter_open(t) if expr == "shock" else meow_open(t, MEOWS))}</g>')
    parts += [
        burst(fade(t, 6.25, 6.9, 0.04, 0.3), 540, 900, "TOC!", 100, color="#2B2B2B", r=170),
        card(fade(t, -0.2, 1.95, 0.1, 0.2), "Eu a ver", "um pássaro", y=250, s1=76, s2=90),
        card(fade(t, 2.05, 4.45, 0.2, 0.2), "A minha mandíbula:", "tem vida própria.", y=250, s1=66, s2=64),
        card(fade(t, 4.5, 5.95, 0.15, 0.2), "Plano de ataque:", "perfeito.", y=250, s1=72, s2=88),
        card(fade(t, 6.55, 9.4, 0.2, 0.2), "Vidro: 1", "Mochi: 0", y=250, s1=84, s2=84),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("passaros", frame_svg, TOTAL)
