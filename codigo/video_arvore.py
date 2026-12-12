"""Short 'Eu prometi não tocar na árvore de Natal' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-1.1    assobia com cara de inocente enquanto a pata avança | 'Eu prometi não tocar na árvore.'
1.1-2.5  a planta aponta; a pata volta a correr | 'A planta está de olho.'
2.5-3.3  a pata avança outra vez | 3.3-4.0 apanhado: disfarça e coça a orelha
4.0-5.0  'Só um toquinho...' a bola balança | 5.0-5.35 cai | 5.55-5.9 salta para dentro da árvore
5.9-6.7  a árvore abana e ele trepa lá por dentro | 6.7 sai no topo | 7.0 a estrela aterra-lhe na cabeça
7.0-9.45 enfeite orgulhoso (a câmara aproxima-se) | 'Não toquei. Virei enfeite.' e 'Marque quem tem um gato assim.'
9.45-10  salta para o chão, a bola ressalta para o gancho e a estrela volta (liga ao início)
"""
import math
import re

from mochi_cena import burst, card, clamp, ease, fade, meow_open, spring, svg_doc
from mochi_kit import mochi
from mochi_props_arvore import (APEX, BALL_R, HOOK, TREE_X, agulhas, arvore, bola, brilho, defs, estrela, fio_no_gato,
                                mesa, nota, pata, planta_vigia, presentes, ramos, sala)
from mochi_saida import render
from mochi_segue import segue
from musica_arvore import MEOWS, TOTAL

FX, FY, S = 250, 1705, 1.68            # Mochi no tapete (ponto das patas)
TOP_X, TOP_Y, TOP_S = 700, 1060, 1.46
BALL = (HOOK[0], HOOK[1] + 66)
FLOOR_BALL = (600, 1668)


def lerp(a, b, k):
    return a + (b - a) * k


def keys(t, ks):
    """Interpola com suavidade uma lista de (tempo, valor...)."""
    if t <= ks[0][0]:
        return ks[0][1:]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]:
            k = ease((t - a[0]) / (b[0] - a[0]))
            return tuple(lerp(x, y, k) for x, y in zip(a[1:], b[1:]))
    return ks[-1][1:]


def paw(t):
    """(x, y) da pata esticada, ou None quando está recolhida."""
    sh = (FX + 62, FY - 135)
    near = (BALL[0] - BALL_R - 34, BALL[1] + 28)
    a35 = (lerp(sh[0], near[0], .7), lerp(sh[1], near[1], .7))
    a80 = (lerp(sh[0], near[0], .93), lerp(sh[1], near[1], .93))
    ear = (FX + 140, FY - 415)
    if t < 1.14:                                     # avança aos bocadinhos
        return keys(t, [(0, *a35), (0.25, *a35), (0.55, lerp(a35[0], a80[0], .65), lerp(a35[1], a80[1], .65)),
                        (0.72, lerp(a35[0], a80[0], .4), lerp(a35[1], a80[1], .4)), (1.08, *a80)])
    if t < 1.36:
        return keys(t, [(1.14, *a80), (1.36, *sh)])
    if t < 2.45:
        return None
    if t < 3.45:
        return keys(t, [(2.45, *sh), (2.9, *a35), (3.02, *a35), (3.28, near[0] - 14, near[1] + 6)])
    if t < 4.05:                                     # disfarça: coça a orelha
        x, y = keys(t, [(3.45, near[0] - 14, near[1] + 6), (3.66, *ear)])
        k = fade(t, 3.62, 4.05, 0.08, 0.1)
        return x + 9 * k * math.sin(t * 38), y + 22 * k * math.sin(t * 38)
    if t < 5.55:
        tap = (near[0] + 22, near[1] - 4)
        return keys(t, [(4.05, *ear), (4.3, near[0] - 30, near[1] + 8), (4.4, *tap), (4.55, near[0] - 12, near[1] + 10),
                        (5.02, near[0] - 12, near[1] + 10), (5.25, near[0] - 45, near[1] + 90), (5.55, near[0] - 60, near[1] + 80)])
    if t < 9.8:
        return None
    return keys(t, [(9.8, *sh), (10.0, *a35)])


def cat_state(t):
    """(x das patas, y, escala, rotação, esmagado, no ar) ou None quando está dentro da árvore."""
    if t < 5.55:
        sq = 0.06 * math.sin(math.pi * clamp((t - 1.14) / 0.3)) if t < 1.6 else 0.0
        if t > 5.35:
            sq = 0.13 * math.sin(math.pi / 2 * (t - 5.35) / 0.2)
        rot = keys(t, [(0, 3), (1.08, 5), (1.3, -4), (2.45, 0), (3.28, 5), (3.6, -5), (4.05, 0), (4.4, 6), (5.0, 3), (5.3, -5), (5.55, 4)])[0]
        return FX, FY, S, rot, sq, False
    if t < 5.93:                                     # salto para dentro da árvore
        k = (t - 5.55) / 0.38
        return (lerp(FX, TREE_X - 20, k), lerp(FY, 1470, k) - 250 * 4 * k * (1 - k), lerp(S, 0.95, k), 25 * k,
                -0.08 * math.sin(math.pi * k), True)
    if t < 6.68:
        return None
    if t < 9.45:
        k = clamp((t - 6.68) / 0.3)
        y = lerp(1190, TOP_Y, ease(k)) - 70 * math.sin(math.pi * k)
        sq = 0.11 * math.sin(math.pi * clamp((t - 6.98) / 0.25))
        sq -= 0.025 * ease((t - 7.3) / 0.3) * (1 + 0.6 * math.sin((t - 7.3) * 5))       # peito inchado
        rot = 3 * math.sin((t - 7.0) * 2.6) * ease((t - 7.2) / 0.4)
        return TOP_X, y, TOP_S, rot, sq, True
    if t < 9.82:
        k = (t - 9.45) / 0.37
        return (lerp(TOP_X, FX, k), lerp(TOP_Y, FY, k) - 170 * 4 * k * (1 - k), lerp(TOP_S, S, k), -14 * math.sin(math.pi * k),
                -0.07 * math.sin(math.pi * k), True)
    return FX, FY, S, 3 * ease((t - 9.82) / 0.18), 0.12 * math.sin(math.pi * (t - 9.82) / 0.18), False


def face(t):
    """(expressão, piscar, boca do assobio)."""
    whistle = 0.28
    if t < 1.1:
        return "happy", False, whistle
    if t < 1.55:
        return "shock", False, 0
    if t < 3.3:
        return "happy", False, whistle
    if t < 3.62:
        return "shock", False, 0
    if t < 4.05:
        return "happy", False, whistle
    if t < 4.9:
        return "normal", False, 0
    if t < 5.93:
        return "shock", False, 0
    if t < 7.0:
        return "shock", False, 0
    if t < 8.45:
        return "happy", False, 0
    if t < 8.62:
        return "happy", True, 0
    if t < 9.45:
        return "happy", False, 0
    if t < 9.82:
        return "normal", False, 0
    return "happy", False, whistle


def ball_state(t):
    """(x, y, rotação, comprimento do fio visível)."""
    if t < 4.4:
        a = 3 * math.sin(2 * math.pi * 4 * t / TOTAL)
    elif t < 5.02:
        a = (10 + 30 * ease((t - 4.4) / 0.5)) * math.sin((t - 4.4) * 13)
    else:
        a = None
    if a is not None:
        r = math.radians(a)
        return HOOK[0] + 66 * math.sin(r), HOOK[1] + 66 * math.cos(r), -a, True
    r = math.radians((10 + 30) * math.sin(0.62 * 13))
    p0 = (HOOK[0] + 66 * math.sin(r), HOOK[1] + 66 * math.cos(r))
    if t < 5.35:
        k = (t - 5.02) / 0.33
        return lerp(p0[0], FLOOR_BALL[0] - 30, k), lerp(p0[1], FLOOR_BALL[1], k * k), 200 * k, False
    if t < 9.82:
        k = clamp((t - 5.35) / 0.6)
        hop = 90 * abs(math.sin(k * math.pi * 2)) * (1 - k)
        return lerp(FLOOR_BALL[0] - 30, FLOOR_BALL[0], ease(k)), FLOOR_BALL[1] - hop, 200 + 160 * ease(k), False
    k = (t - 9.82) / 0.18                            # o chão treme e a bola volta ao gancho
    e = ease(k)
    end = 3 * math.sin(0)
    return lerp(FLOOR_BALL[0], BALL[0] + end, e), lerp(FLOOR_BALL[1], BALL[1], e) - 60 * math.sin(math.pi * k), 360, k > 0.9


def star_state(t):
    """(x, y, rotação, raio)."""
    home = (APEX[0], APEX[1])
    if t < 6.55:
        sh = fade(t, 5.93, 6.6, 0.1, 0.1)
        return home[0] + 26 * sh * math.sin(t * 27), home[1], 14 * sh * math.sin(t * 21), 64
    cs = cat_state(min(max(t, 6.98), 9.45))
    head = (cs[0], cs[1] - 292 * cs[2] * (1 - cs[4]))
    a = math.radians(cs[3])
    head = (cs[0] + 292 * cs[2] * math.sin(a), cs[1] - 292 * cs[2] * (1 - cs[4]) * math.cos(a))
    if t < 7.0:                                      # voa e roda até à cabeça
        k = (t - 6.55) / 0.45
        return lerp(home[0], head[0], k), lerp(home[1], head[1], k) - 330 * 4 * k * (1 - k) * 0.55, 720 * ease(k), 64
    if t < 9.45:
        return head[0], head[1], cs[3] + 8 * math.sin((t - 7) * 14) * math.exp(-(t - 7) * 3), 66
    k = ease((t - 9.45) / 0.35)
    return lerp(head[0], home[0], k), lerp(head[1], home[1], k) - 40 * math.sin(math.pi * k), 360 * k, lerp(66, 64, k)


def cat_group(t):
    cs = cat_state(t)
    if cs is None:
        return ""
    fx, fy, s, rot, sq, air = cs
    expr, blink, wh = face(t)
    svg = mochi(expr, blink, mouth_open=max(meow_open(t, MEOWS), wh))
    if air:
        svg = re.sub(r'fill="#3A2410" opacity="[\d.]+"', 'fill="#3A2410" opacity="0"', svg)
    return (f'<g transform="translate({fx:.1f},{fy:.1f}) rotate({rot:.2f}) scale({s * (1 + sq * .6):.3f},{s * (1 - sq):.3f}) '
            f'translate(-190,-372)">{svg}</g>')


def climbing(t):
    """Dentro da árvore só se veem a cauda, os olhos arregalados e as patas a trepar."""
    if not 5.9 <= t < 6.7:
        return ""
    k = (t - 5.9) / 0.8
    y = lerp(1360, 1090, ease(k))
    x = TREE_X + 70 * math.sin(k * math.pi * 3)
    side = 1 if math.cos(k * math.pi * 3) < 0 else -1
    wag = 26 * math.sin(t * 24)
    base = (x + side * 40, y + 90)
    tail = (f"M{base[0]:.0f} {base[1]:.0f} C{base[0] + side * 170:.0f} {base[1] + 50:.0f} {base[0] + side * 250:.0f} {base[1] - 30:.0f} "
            f"{base[0] + side * 205 + wag:.0f} {base[1] - 135:.0f}")
    out = (f'<path d="{tail}" fill="none" stroke="#8A4A1E" stroke-width="54" stroke-linecap="round"/>'
           f'<path d="{tail}" fill="none" stroke="#F2A14A" stroke-width="38" stroke-linecap="round"/>'
           f'<path d="{tail}" fill="none" stroke="#E08A34" stroke-width="38" stroke-dasharray="14 46" stroke-dashoffset="-30"/>'
           f'<circle cx="{base[0] + side * 205 + wag:.0f}" cy="{base[1] - 135:.0f}" r="19" fill="#FFF6EA"/>')
    out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="112" ry="68" fill="#0E3022" opacity="0.92"/>'
    for dx in (-46, 46):
        out += (f'<circle cx="{x + dx:.0f}" cy="{y:.0f}" r="37" fill="#FFFFFF" stroke="#2B2B2B" stroke-width="6"/>'
                f'<circle cx="{x + dx + side * 8:.0f}" cy="{y + 3:.0f}" r="14" fill="#2B2B2B"/><circle cx="{x + dx + side * 8 + 5:.0f}" cy="{y - 3:.0f}" r="5" fill="#FFFFFF"/>')
    for dx in (-112, 108):
        out += (f'<ellipse cx="{x + dx:.0f}" cy="{y + 58 + 18 * math.sin(t * 22 + dx):.0f}" rx="42" ry="33" fill="#FFF6EA" stroke="#8A4A1E" stroke-width="8"/>')
    return out


def plant_state(t):
    olho = max(fade(t, 1.08, 2.45, 0.1, 0.35), fade(t, 3.27, 4.15, 0.1, 0.3), fade(t, 5.3, 6.7, 0.12, 0.35))
    trem = max(fade(t, 1.08, 1.6, 0.05, 0.2), fade(t, 3.27, 3.75, 0.05, 0.2), fade(t, 5.9, 6.75, 0.1, 0.2))
    tired = fade(t, 7.2, 9.6, 0.5, 0.5)              # suspira: já viu de tudo
    return olho, trem, tired


def frame_svg(t):
    olho, trem, tired = plant_state(t)
    shake = fade(t, 5.9, 6.8, 0.08, 0.3) + 0.12 * fade(t, 4.4, 5.3, 0.1, 0.3) + 0.25 * fade(t, 6.95, 7.45, 0.05, 0.3)
    tp = t * (2 * math.pi * 2 / TOTAL) / 1.3
    bx, by, br, hung = ball_state(t)

    parts = [defs(), sala(t), mesa(), planta_vigia(tp, t, olho, trem, tired), presentes(), arvore(t, min(1, shake), 0.4 * fade(t, 7.0, 9.4))]
    parts.append(climbing(t))
    if hung:
        parts.append(f'<path d="M{HOOK[0]} {HOOK[1] - 8} L{bx:.1f} {by - BALL_R:.1f}" stroke="#D9B45A" stroke-width="5"/>')
    else:
        parts.append(f'<path d="M{HOOK[0]} {HOOK[1] - 8} q6 14 -2 24" fill="none" stroke="#D9B45A" stroke-width="5"/>')

    sx, sy, srot, sr = star_state(t)
    star = estrela(sx, sy, sr, srot, 0.75 + 0.25 * math.sin(2 * math.pi * 6 * t / TOTAL))
    on_top = 6.68 <= t < 9.45
    if not on_top and t < 6.55:
        parts.append(star)

    floor_ball = 5.35 <= t < 9.82
    if floor_ball:
        parts.append(f'<ellipse cx="{bx:.0f}" cy="{FLOOR_BALL[1] + BALL_R}" rx="52" ry="11" fill="#2A160A" opacity="0.25"/>')
    else:
        parts.append(bola(bx, by, "xVerm", BALL_R, br))
    if floor_ball:
        parts.append(bola(bx, by, "xVerm", BALL_R, br))
    cat = cat_group(t)
    if on_top:
        cs = cat_state(t)
        k = ease((t - 6.68) / 0.25)
        for i in range(8):
            a = -math.pi * (0.05 + 0.9 * i / 7)
            parts.append(brilho(TOP_X + 275 * math.cos(a), 830 + 225 * math.sin(a),
                                28 + 8 * (i % 2), k * max(0, math.sin((t * 1.6 + i * 0.37) * 2 * math.pi))))
        parts += [cat, ramos(TOP_X, TOP_Y, t)]
        parts.append(fio_no_gato(cs[0], cs[1] - 104 * cs[2], t) if t >= 6.98 else "")
        parts.append(star)
    else:
        parts.append(cat)
        if t >= 6.55:
            parts.append(star)
    p = paw(t)
    if p is not None:
        cs = cat_state(t)
        sh = (cs[0] + 62, cs[1] - 135)
        if math.hypot(p[0] - sh[0], p[1] - sh[1]) > 25:
            parts.append(pata(sh[0], sh[1], p[0], p[1], 55 if p[1] > FY - 390 else -20))

    # assobio inocente
    tt = t + TOTAL if t < 1.5 else t             # a mesma nota atravessa o fim e o início
    for a, b in ((9.4, 11.1), (1.6, 3.25), (3.65, 4.3)):
        x = tt if a > 9 else t
        for i in range(3):
            u = (x - a - i * 0.32) / 0.9
            if a <= x < b and 0 <= u <= 1:
                parts.append(nota(150 - 70 * u + 14 * math.sin(u * 7), 1250 - 150 * u - 10 * i, 1.0, math.sin(math.pi * u)))
    # a planta viu
    for a in (1.1, 3.3):
        u = t - a
        if 0 <= u < 0.85:
            op = 1 - ease((u - 0.65) / 0.2)
            parts.append(burst(op * clamp(spring(u), 0.05, 1.15), 355, 800, "!", 110, r=72))

    parts += [
        agulhas((t - 5.9) / 0.8, TREE_X - 30, 1270, 1, 30),
        agulhas((t - 6.62) / 0.8, TREE_X, 930, 3, 26),
        burst(fade(t, 4.4, 4.95, 0.06, 0.15), 800, 1240, "TLIM!", 62, color="#B87514", r=115),
        burst(fade(t, 5.36, 5.85, 0.06, 0.15), 800, 1640, "PLIM!", 62, color="#B87514", r=115),
        burst(fade(t, 6.0, 6.6, 0.07, 0.15), 270, 1420, "CHAC!", 58, color="#2F6E47", r=150),
    ]
    z = ease((t - 7.0) / 0.6) * (1 - ease((t - 9.42) / 0.4))      # aproxima no Mochi-enfeite
    if z > 0.001:
        k = 1 + 0.25 * z
        ox, oy = z * (610 - 1.25 * TOP_X), z * (950 - 1.25 * 860)
        parts = [parts[0], f'<g transform="translate({ox:.1f},{oy:.1f}) scale({k:.4f})">', *parts[1:], "</g>"]
    first = dict(y=240, s1=84, s2=66)
    parts += [
        card(1 - ease((t - 1.22) / 0.14), "Eu prometi", "não tocar na árvore.", **first) if t < 1.4 else "",
        card(fade(t, 1.34, 3.28, 0.12, 0.1), "A planta", "está de olho.", y=240, s1=82, s2=80),
        card(fade(t, 3.3, 4.08, 0.1, 0.08), "Eu? Só estou", "coçando a orelha.", y=240, s1=76, s2=68),
        card(fade(t, 4.08, 5.28, 0.1, 0.1), "Só um", "toquinho...", y=240, s1=84, s2=92),
        card(fade(t, 5.3, 6.72, 0.1, 0.12), "Ninguém", "viu nada.", y=240, s1=84, s2=92),
        card(fade(t, 6.98, 8.05, 0.12, 0.1), "Não toquei.", "Virei enfeite.", y=240, s1=82, s2=82),
        card(fade(t, 8.05, 9.55, 0.12, 0.12), "Marque quem tem", "um gato assim.", y=240, s1=68, s2=76),
        card(ease((t - 9.6) / 0.15), "Eu prometi", "não tocar na árvore.", **first) if t > 9.55 else "",
        segue(t, TOTAL, x=430, y=1530),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("arvore", frame_svg, TOTAL)
