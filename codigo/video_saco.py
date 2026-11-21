"""Vídeo 'O Mochi quando ouve um saco amachucar' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-2.0   CRRR! o saco amachuca: o Mochi dá saltinhos de orelhas em pé | 'Eu a ouvir um saco amachucar'
2.0-2.5 corre para o saco (ZUM!) | 'É urgente!' | miado 2.6
3.4-3.8 o saco voa para a cabeça | 3.8-5.8 anda às cegas e bate no vaso (TOC!) | 'Não vejo nada. Está tudo bem.'
5.8-9.4 o saco desce até ao corpo, cara feliz: 'Dentro do saco: paz total.' | miado 7.2
9.5-10  outro saco amachuca, o Mochi dá um salto para trás (liga ao início)
"""
import math

from mochi_cena import FONT, W, H, burst, card, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_props_racao import speed_lines
from mochi_props_saco import planta, saco_chao, saco_frente
from mochi_saida import render
from musica_saco import MEOWS, TOTAL

S = 2.0
FLOOR = 1720
MY = FLOOR - 378 * S
BAG0 = (840, FLOOR - 190)
BAG_SC = 1.1
PLANT = (985, FLOOR - 25)


def mx(t):
    if t < 2.0:
        return -60.0
    if t < 2.5:
        return -60 + 250 * ease((t - 2.0) / 0.5)
    if t < 3.8:
        return 190.0
    if t < 4.9:
        return 190 + 110 * ease((t - 3.8) / 1.1)
    if t < 5.0:
        return 300.0
    if t < 5.6:
        return 300 - 80 * ease((t - 5.0) / 0.6)
    if t < 9.5:
        return 220.0
    return 220 - 280 * ease((t - 9.5) / 0.5)


def hop_of(t):
    if t < 1.9:
        return 38 * abs(math.sin(t * 8.5 + 1.0))
    if t < 2.5:
        return 30 * math.sin(math.pi * (t - 2.0) / 0.5)
    if 3.4 <= t < 3.8:
        return 40 * math.sin(math.pi * (t - 3.4) / 0.4)
    if 5.8 <= t < 6.15:
        return 50 * math.sin(math.pi * (t - 5.8) / 0.35)
    if 9.5 <= t:
        return 120 * math.sin(math.pi * min(1, (t - 9.5) / 0.5))
    return 0.0


def tilt_of(t):
    if t < 1.9:
        return 3 * math.sin(t * 40)
    if 3.8 <= t < 5.8:
        return 8 * math.sin((t - 3.8) * 9)
    if 2.5 <= t < 3.4:
        return 5 * math.sin((t - 2.5) * 6)
    return 0.0


def bag_attached_y(t):
    """posição local (y) do saco preso ao Mochi: cabeça 185, corpo 300; None se não está preso."""
    if 3.8 <= t < 5.8:
        return 185.0
    if 5.8 <= t < 6.2:
        return 185 + 115 * ease((t - 5.8) / 0.4)
    if 6.2 <= t < 9.5:
        return 300.0
    return None


def mochi_group(t):
    X, hop, tilt = mx(t), hop_of(t), tilt_of(t)
    if t < 2.5 or t >= 9.5:
        expr = "shock"
    elif t < 3.8:
        expr = "normal"
    elif t < 5.8:
        expr = "shock"
    else:
        expr = "happy"
    inner = mochi(expr, False, mouth_open=meow_open(t, MEOWS))
    yb = bag_attached_y(t)
    if yb is not None:
        bump = 0.0
        if 5.0 <= t < 5.3:
            bump = 6 * math.sin((t - 5.0) * 40)
        w = 215 if yb < 250 else 250
        h = 150 if yb < 250 else 160
        inner += f'<g transform="translate({190 + bump:.1f},{yb:.1f})">{saco_frente(w, h)}</g>'
    return (f'<g transform="translate({X:.1f},{MY - hop:.1f}) scale({S}) rotate({tilt:.1f},190,378)">{inner}</g>')


def floor_bag(t):
    if 3.4 <= t < 3.8:
        u = (t - 3.4) / 0.4
        head = (mx(t) + 190 * S, MY + 185 * S)
        x = BAG0[0] + (head[0] - BAG0[0]) * ease(u)
        y = BAG0[1] + (head[1] - BAG0[1]) * ease(u) - 260 * math.sin(math.pi * u)
        sc = BAG_SC * (1 - 0.45 * ease(u))
        return f'<g transform="translate({x:.0f},{y:.0f}) rotate({u * 30:.0f}) scale({sc:.3f})">{saco_chao()}</g>'
    if t >= 3.4 and t < 9.5:
        return ""
    shake = 0.0
    sc = BAG_SC
    if t < 2.5 or t >= 9.5:
        shake = 5 * math.sin(t * 55)
    elif t < 3.4:
        shake = 2 * math.sin(t * 30)
    return f'<g transform="translate({BAG0[0] + shake:.1f},{BAG0[1]}) rotate({shake * 0.6:.1f}) scale({sc})">{saco_chao()}</g>'


def question_marks(t):
    out = ""
    if 4.1 <= t < 5.0 or 5.4 <= t < 5.8:
        op = 1.0
        for i, (dx, dy, sz) in enumerate([(-170, -40, 90), (150, -90, 110)]):
            y = MY + 100 * S + dy - 20 * math.sin(t * 6 + i)
            out += (f'<text x="{mx(t) + 190 * S + dx:.0f}" y="{y:.0f}" font-family="{FONT}" font-weight="bold" font-size="{sz}" '
                    f'fill="#FFFFFF" stroke="#2B2B2B" stroke-width="4" text-anchor="middle" opacity="{op}">?</text>')
    return out


def frame_svg(t):
    cx = mx(t) + 190 * S
    parts = [
        f'<rect width="{W}" height="{H}" fill="#FDEFD8"/>',
        f'<rect x="0" y="{FLOOR - 40}" width="{W}" height="{H - FLOOR + 40}" fill="#EBC99B"/>',
        f'<ellipse cx="{cx:.0f}" cy="{FLOOR + 10}" rx="300" ry="38" fill="#000" opacity="0.10"/>',
    ]
    pl = 1.0
    if 5.0 <= t < 5.7:
        pl = 0.0
        sway = 7 * math.sin((t - 5.0) * 22) * (1 - (t - 5.0) / 0.7)
        parts.append(f'<g transform="translate({PLANT[0]},{PLANT[1]}) rotate({sway:.1f})">{planta()}</g>')
    else:
        parts.append(f'<g transform="translate({PLANT[0]},{PLANT[1]})">{planta()}</g>')
    parts.append(floor_bag(t) if not (3.4 <= t < 3.8) else "")
    parts.append(mochi_group(t))
    if 3.4 <= t < 3.8:
        parts.append(floor_bag(t))
    parts.append(question_marks(t))
    parts += [
        burst(fade(t, -0.3, 1.0, 0.1, 0.3), 700, 1000, "CRRR!", 84, r=170),
        burst(fade(t, 9.55, 11.0, 0.15, 0.2), 700, 1000, "CRRR!", 84, r=170),
        burst(fade(t, 2.0, 2.7, 0.05, 0.3), 330, 1000, "ZUM!", 90, color="#2B2B2B", r=160),
        speed_lines(fade(t, 2.0, 2.45, 0.05, 0.2), 20, 1350),
        burst(fade(t, 5.0, 5.7, 0.05, 0.3), 760, 1000, "TOC!", 100, color="#2B2B2B", r=150),
        card(fade(t, -0.2, 1.95, 0.1, 0.2), "Eu a ouvir", "um saco amachucar", y=250, s1=76, s2=64),
        card(fade(t, 2.0, 3.75, 0.1, 0.2), "É urgente!", y=250, s1=92),
        card(fade(t, 3.85, 5.75, 0.2, 0.2), "Não vejo nada.", "Está tudo bem.", y=250, s1=76, s2=64),
        card(fade(t, 5.85, 9.4, 0.2, 0.2), "Dentro do saco:", "paz total.", y=250, s1=72, s2=92),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("saco", frame_svg, TOTAL)
