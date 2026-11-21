"""Vídeo 'O Mochi quando a porta se fecha' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-2.0   a porta bate (BAM! em 0.25), o Mochi leva um susto | 'A porta fechou.'
2.0-4.4 faz de vítima: olhar triste, nuvem de chuva, miados 2.4 e 3.6 | 'Estou a ser maltratado.'
4.4-6.0 bate à porta (TOC! TOC!), miado 5.4 | 'Abandonado há 4 segundos.'
6.0-6.8 a porta abre sozinha | 6.0-9.6 o Mochi vira a cara, indignado: 'Porta aberta: agora não quero.'
9.6-10  a porta começa a fechar outra vez (liga ao início)
"""
import math

from mochi_cena import FONT, W, H, burst, card, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_porta import nuvem, porta
from mochi_saida import render
from musica_porta import MEOWS, TOTAL

S = 1.7
FLOOR = 1720
MY = FLOOR - 378 * S
DOOR = (1030, FLOOR - 40)
DH = 1100


def door_open(t):
    if t < 0.25:
        return 0.3 * (1 - ease(t / 0.25))
    if t < 6.0:
        return 0.0
    if t < 6.8:
        return 0.85 * ease((t - 6.0) / 0.8)
    if t < 9.6:
        return 0.85
    return 0.85 - 0.55 * ease((t - 9.6) / 0.4)


def mx(t):
    if t < 4.4:
        return -50.0
    if t < 5.0:
        return -50 + 90 * ease((t - 4.4) / 0.4)
    if t < 6.2:
        return 40.0
    if t < 7.0:
        return 40 - 110 * ease((t - 6.2) / 0.8)
    if t < 9.6:
        return -70.0
    return -70 + 20 * ease((t - 9.6) / 0.4)


def expr_of(t):
    if t < 2.0 or t >= 9.7:
        return "shock"
    if t < 6.0:
        return "sad"
    return "angry"


def hop_of(t):
    if t < 0.7:
        return 40 * abs(math.sin(t * 6 + 1.2)) * (1 - t / 0.9)
    for t0 in (4.6, 5.0):
        if t0 <= t < t0 + 0.25:
            return 40 * math.sin(math.pi * (t - t0) / 0.25)
    return 0.0


def tilt_of(t):
    if 2.0 <= t < 4.4:
        return 6 * math.sin((t - 2.0) * 2.0)
    if 6.0 <= t < 9.6:
        return -5 * ease((t - 6.0) / 0.6) + 2 * math.sin(t * 2)
    return 0.0


def frame_svg(t):
    X = mx(t)
    hop = hop_of(t)
    cx = X + 190 * S
    parts = [
        f'<rect width="{W}" height="{H}" fill="#FDEFD8"/>',
        f'<rect x="0" y="{FLOOR - 40}" width="{W}" height="{H - FLOOR + 40}" fill="#EBC99B"/>',
        f'<g transform="translate({DOOR[0]},{DOOR[1]})">{porta(door_open(t), 480, DH)}</g>',
        f'<ellipse cx="{cx:.0f}" cy="{FLOOR + 10}" rx="280" ry="36" fill="#000" opacity="0.10"/>',
        f'<g transform="translate({X:.1f},{MY - hop:.1f}) scale({S}) rotate({tilt_of(t):.1f},190,378)">'
        f'{mochi(expr_of(t), False, mouth_open=meow_open(t, MEOWS))}</g>',
    ]
    if 2.3 <= t < 4.4:
        op = fade(t, 2.3, 4.4, 0.3, 0.3)
        parts.append(f'<g opacity="{op:.2f}">{nuvem(t, cx, MY - 60 + 6 * math.sin(t * 3))}</g>')
    parts += [
        burst(fade(t, 0.25, 1.1, 0.04, 0.3), 780, 950, "BAM!", 100, r=170),
        burst(fade(t, 4.6, 5.05, 0.04, 0.12), 800, 1000, "TOC!", 80, color="#2B2B2B", r=130),
        burst(fade(t, 5.0, 5.5, 0.04, 0.15), 830, 1180, "TOC!", 80, color="#2B2B2B", r=130),
        card(fade(t, -0.2, 1.95, 0.1, 0.2), "A porta fechou.", y=250, s1=80),
        card(fade(t, 2.05, 4.35, 0.2, 0.2), "Estou a ser", "maltratado.", y=250, s1=72, s2=88),
        card(fade(t, 4.45, 5.95, 0.15, 0.2), "Abandonado", "há 4 segundos.", y=250, s1=80, s2=64),
        card(fade(t, 6.05, 9.5, 0.2, 0.2), "Porta aberta:", "agora não quero.", y=250, s1=72, s2=70),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("porta", frame_svg, TOTAL)
