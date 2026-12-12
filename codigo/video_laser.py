"""Short 'O Mochi e o ponto vermelho' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-1.8    rasteja no tapete com a cauda a abanar | 'Ponto vermelho, hoje é o seu fim.'
1.8-2.65 salta, o ponto foge, escorrega e enruga o tapete | 'Quase.'
2.65-3.9 atira-se ao ponto na parede: TUM!, o quadro entorta | 'Foi de propósito.'
3.9-5.0  o ponto passeia e pousa no nariz (zoom, olhos tortos) | 'Não. Se. Mexa.'
6.0-6.7  PLAF na própria cara
6.7-8.05 o feixe denuncia o pombo em cima da cómoda, a rir | 'Era o POMBO o tempo todo.'
8.1-9.5  'Seu gato cai nessa?'
9.0-10   o ponto volta ao sítio e o Mochi volta a rastejar (liga ao início)

Os olhos cor de laranja do pombo já se veem no escuro desde o primeiro quadro (para quem revê).
"""
import math

from mochi_cena import burst, card, ease, fade, svg_doc
from mochi_kit2 import _shadow
from mochi_props_laser import (comoda, corredor, defs, feixe, pata, ponteiro, ponto, sombra_chao, sombra_parede, tapete,
                               vinheta, zzz_estrelas)
from mochi_props_passaros import mochi_cauda
from mochi_props_pombo import OUT, pombo
from mochi_saida import render
from mochi_segue import segue
from musica_laser import MEOWS, TOTAL

S = 1.72
FLOOR = 1565                 # onde assentam as patas
X0 = 385                     # posição do início do loop
DOT0 = (765, 1500)
PX, PY, PK = 912, 926, 0.92  # pombo em cima da cómoda
HAND = (PX - 88 * PK, PY - 92 * PK)


def lerp(a, b, u):
    return a + (b - a) * u


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def meow_open(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.55:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.55)) ** 0.8
    return 0.0


def bump(t, a, b):
    return math.sin(math.pi * prog(t, a, b))


def crouch(t):
    """Pose de caça (escala x, y) e tremor do traseiro; u é o tempo desde o início do ciclo (negativo antes)."""
    u = t if t < 5 else t - TOTAL
    wig = ease(prog(u, 0.9, 1.3))
    return 1.13, 0.76 + 0.025 * math.sin(2 * math.pi * 2 * u), 13 * math.sin(2 * math.pi * 5 * u) * wig


def mochi_state(t):
    """(x, y das patas, expr, inclinação, sx, sy, altura no ar)"""
    x, y, tilt, sx, sy, air = X0, FLOOR, 0.0, 1.0, 1.0, 0.0
    expr = "angry"
    if t < 1.8:                                        # rasteja
        sx, sy, w = crouch(t)
        x = X0 + 75 * ease(prog(t, 0.15, 1.4)) + w
        tilt = 2.5 * math.sin(2 * math.pi * 2 * t) * (1 - ease(prog(t, 1.0, 1.4)))
        y -= 10 * abs(math.sin(2 * math.pi * 2 * t)) * (1 - ease(prog(t, 1.0, 1.4)))
    elif t < 2.25:                                     # salto
        u = prog(t, 1.8, 2.25)
        x = lerp(X0 + 75, 690, u)
        air = 250 * math.sin(math.pi * u)
        tilt = 16 * math.sin(math.pi * u)
        k = ease(prog(t, 1.8, 1.92))
        sx, sy = lerp(1.13, 0.93, k), lerp(0.76, 1.09, k)
        expr = "shock" if u > 0.65 else "angry"
    elif t < 2.65:                                     # escorrega com o tapete
        u = prog(t, 2.25, 2.65)
        x = 690 + 75 * (1 - (1 - u) ** 2)
        tilt = -17 * math.sin(math.pi * min(1.0, u * 1.2))
        k = bump(t, 2.25, 2.5)
        sx, sy = 1 + 0.12 * k, 1 - 0.14 * k
        expr = "shock"
    elif t < 3.1:                                      # atira-se para a esquerda
        u = prog(t, 2.65, 3.1)
        x = lerp(765, 300, u ** 1.15)
        air = 150 * math.sin(math.pi * u)
        tilt = -18 * ease(u * 2)
        sx, sy = 0.95, 1.06
    elif t < 3.9:                                      # encosta na parede e senta-se tonto
        u = prog(t, 3.1, 3.45)
        x = lerp(300, 385, ease(u))
        air = 40 * math.sin(math.pi * u)
        k = bump(t, 3.1, 3.35)
        sx, sy = 1 - 0.17 * k, 1 + 0.08 * k
        tilt = -18 * (1 - ease(prog(t, 3.1, 3.4))) + 5 * math.sin((t - 3.4) * 14) * (1 - prog(t, 3.4, 3.9)) * (t > 3.4)
        expr = "ko" if t < 3.45 else "sad"
    elif t < 6.7:                                      # o ponto aproxima-se
        x = lerp(385, 500, ease(prog(t, 3.9, 4.55)))
        air = 18 * bump(t, 3.9, 4.2) + 12 * bump(t, 4.2, 4.55)
        expr = "angry" if t < 4.75 else "shock"
        if 6.2 <= t:
            expr = "ko"
            k = bump(t, 6.18, 6.45)
            sx, sy = 1 + 0.07 * k, 1 - 0.08 * k
            tilt = 7 * math.sin((t - 6.2) * 16) * (1 - prog(t, 6.2, 6.7))
    elif t < 9.2:                                      # descobre o culpado
        x = 500
        expr = "shock" if t < 7.3 else ("angry" if t < 8.5 else "sad")
        tilt = 6 * ease(prog(t, 6.75, 7.05)) * (1 - ease(prog(t, 8.5, 8.8)))
        air = 34 * bump(t, 6.78, 7.05)
    else:                                              # volta à caça
        k = ease(prog(t, 9.3, 9.75))
        cx, cy, w = crouch(t)
        x = lerp(500, X0, ease(prog(t, 9.25, 9.75))) + w * k
        air = 55 * bump(t, 9.25, 9.6)
        sx, sy = lerp(1.0, cx, k), lerp(1.0, cy, k)
        expr = "angry"
    return x, y - air, expr, tilt, sx, sy, air


def nose(x, y, tilt, sy):
    """Posição do nariz no ecrã (rotação à volta das patas)."""
    a = math.radians(tilt)
    d = (378 - 191) * S * sy
    return x + d * math.sin(a), y - d * math.cos(a)


def path(t, pts):
    """Interpola o ponto entre chaves (tempo, x, y)."""
    if t <= pts[0][0]:
        return pts[0][1:]
    for (a, x0, y0), (b, x1, y1) in zip(pts, pts[1:]):
        if t <= b:
            u = ease((t - a) / (b - a))
            return lerp(x0, x1, u), lerp(y0, y1, u)
    return pts[-1][1:]


def dot_state(t):
    jit = lambda x, y, u: (x + 7 * math.sin(2 * math.pi * 3 * u), y + 4 * math.sin(2 * math.pi * 4 * u))
    if t < 1.9:
        return jit(*DOT0, t)
    if t < 2.65:
        return path(t, [(1.9, *jit(*DOT0, 1.9)), (2.2, 165, 1330), (2.65, 150, 1300)])
    if t < 3.9:
        return path(t, [(2.65, 150, 1300), (3.02, 150, 1270), (3.2, 190, 1010), (3.45, 130, 1150), (3.68, 140, 1630), (3.9, 640, 1665)])
    x, y, _, tilt, _, sy, _ = mochi_state(t)
    nx, ny = nose(x, y, tilt, sy)
    if t < 5.0:
        return path(t, [(3.9, 640, 1665), (4.3, 250, 1620), (4.65, 560, 1480), (5.0, nx, ny)])
    if t < 6.85:
        k = ease(prog(t, 6.02, 6.2)) * (1 - ease(prog(t, 6.55, 6.8)))  # salta para cima da pata
        return nx - 10 * k, ny + 26 * k
    nx, ny = nose(*[mochi_state(6.85)[i] for i in (0, 1, 3, 5)])
    return path(t, [(6.85, nx, ny), (7.2, 620, 1640), (7.6, 330, 1600), (8.05, 690, 1650), (8.5, 420, 1665),
                    (8.95, 660, 1620), (9.45, *jit(*DOT0, 9.45 - TOTAL)), (10.0, *DOT0)]) if t < 9.45 else jit(*DOT0, t - TOTAL)


def reveal(t):
    return ease(prog(t, 6.68, 6.95)) * (1 - ease(prog(t, 9.0, 9.55)))


def camera(t):
    """(zoom, ponto fixo)"""
    z1 = ease(prog(t, 4.85, 5.3)) * (1 - ease(prog(t, 6.62, 6.95)))
    z2 = ease(prog(t, 6.9, 7.25)) * (1 - ease(prog(t, 7.95, 8.3)))
    if z2 > 0:
        return 1 + 0.29 * z2, 1080, 720
    return 1 + 0.52 * z1 + 0.05 * z1 * prog(t, 5.3, 6.6), 520, 1270


def pombo_layer(t):
    r = reveal(t)
    laugh = r * ease(prog(t, 7.05, 7.3)) * (1 - ease(prog(t, 8.9, 9.2)))
    ha = abs(math.sin(2 * math.pi * 3.2 * (t - 7.05)))
    kw = dict(pose="parado", expr="convencido", tufo=3 * math.sin(2 * math.pi * t))
    if laugh > 0.4:
        kw.update(expr="feliz", bico=ha, tufo=14 * math.sin(2 * math.pi * 3.2 * t))
    y = PY - 20 * ha * laugh
    rot = 7 * laugh * math.sin(2 * math.pi * 1.6 * (t - 7.05))
    out = ""
    if r > 0.01:
        out += f'<circle cx="{PX - 20}" cy="{PY - 140}" r="260" fill="url(#lzSpot)" opacity="{r:.2f}"/>'
    out += f'<g transform="translate({PX},{y:.1f}) rotate({rot:.1f}) scale({PK})">{pombo(t=t, **kw)}</g>'
    dx, dy = dot_state(t)
    hx, hy = HAND[0], HAND[1] + (y - PY)
    ang = math.degrees(math.atan2(dy - hy, dx - hx))
    out += ponteiro(hx, hy, ang)
    if r < 0.99:                                       # escondido no escuro: só os olhos e a luzinha
        d = 1 - r
        out += f'<ellipse cx="905" cy="800" rx="270" ry="250" fill="url(#lzDark)" opacity="{d:.2f}"/>'
        blink = any(a <= t < a + 0.13 for a in (1.35, 4.25, 9.72))
        ex, ey = PX - 76 * PK, PY - 221 * PK
        for x2, rr in ((ex, 17), (ex + 46, 13)):
            if blink:
                out += f'<path d="M{x2 - rr:.0f} {ey:.0f} L{x2 + rr:.0f} {ey:.0f}" stroke="#FFB02E" stroke-width="5" opacity="{d:.2f}"/>'
            else:
                out += (f'<circle cx="{x2:.0f}" cy="{ey:.0f}" r="{rr}" fill="#FFB02E" opacity="{d:.2f}"/>'
                        f'<circle cx="{x2 - 3:.0f}" cy="{ey + 2:.0f}" r="{rr * 0.45:.0f}" fill="#201512" opacity="{d:.2f}"/>')
        tx = hx + 60 * math.cos(math.radians(ang))
        ty = hy + 60 * math.sin(math.radians(ang))
        out += f'<circle cx="{tx:.0f}" cy="{ty:.0f}" r="20" fill="url(#lzDot)" opacity="{d:.2f}"/>'
    tip = (hx + 62 * math.cos(math.radians(ang)), hy + 62 * math.sin(math.radians(ang)))
    return out, tip


def mochi_layer(t):
    x, y, expr, tilt, sx, sy, air = mochi_state(t)
    wag = 26 * math.sin(2 * math.pi * 2.6 * (t if t < 5 else t - TOTAL)) if (t < 1.85 or t >= 9.4) else 7 * math.sin(2 * math.pi * 0.8 * t)
    if 3.95 <= t < 4.9:
        wag = 22 * math.sin(2 * math.pi * 2.6 * t)
    elif 4.9 <= t < 6.2:
        wag = 0.0
    gato = mochi_cauda(expr, wag, mouth_open=meow_open(t), blink=5.62 <= t < 5.74 or 8.3 <= t < 8.42)
    gato = gato.replace(_shadow(), "")
    cross = ease(prog(t, 5.0, 5.3)) * (1 - ease(prog(t, 6.1, 6.2)))
    if cross > 0 and expr == "shock":                  # olhos tortos a olhar para o nariz
        for cx, sign in ((148, 1), (232, -1)):
            gato = gato.replace(f'<circle cx="{cx}" cy="162" r="6"', f'<circle cx="{cx + sign * 10 * cross:.1f}" cy="{162 + 7 * cross:.1f}" r="6"')
    paw = ease(prog(t, 6.0, 6.2)) * (1 - ease(prog(t, 6.55, 6.75)))
    if paw > 0.3:                                      # a pata levantada sai do chão (nunca três patas)
        gato = gato.replace('cx="145" cy="362" rx="28"', 'cx="145" cy="362" rx="0"')
        gato = gato.replace("M136 356 Q136 363 137 369 M154 356 Q154 363 153 369 ", "")
    else:
        paw = 0.0
    body = (f'<g transform="translate({x:.1f},{y:.1f}) rotate({tilt:.1f}) scale({S * sx:.3f},{S * sy:.3f}) translate(-190,-378)">'
            f'{gato}{pata(paw)}</g>')
    return sombra_parede(x, FLOOR - air, S, sy), sombra_chao(x, FLOOR, S, air) + body


def frame_svg(t):
    z, fx, fy = camera(t)
    tilt_q = 0.0
    if t >= 3.1:
        tilt_q = (13 + 11 * math.exp(-(t - 3.1) * 3.5) * math.sin((t - 3.1) * 17)) * (1 - ease(prog(t, 8.6, 9.2)))
    ruga = ease(prog(t, 2.25, 2.55)) * (1 - ease(prog(t, 8.7, 9.3)))
    shadow_wall, cat = mochi_layer(t)
    pig, tip = pombo_layer(t)
    dx, dy = dot_state(t)
    beam = ease(prog(t, 6.68, 6.9)) * (1 - ease(prog(t, 8.95, 9.3)))
    scene = [
        corredor(t, tilt_q),
        shadow_wall,
        tapete(ruga),
        comoda(),
        pig,
        cat,
        feixe(tip[0], tip[1], dx, dy, beam),
        ponto(dx, dy, 1.0 + 0.08 * math.sin(2 * math.pi * 3 * t)),
        zzz_estrelas(mochi_state(t)[0], 1030, t, fade(t, 3.15, 3.95, 0.1, 0.2)),
    ]
    parts = [defs(), f'<g transform="translate({fx},{fy}) scale({z:.4f}) translate({-fx},{-fy})">{"".join(scene)}</g>', vinheta()]
    hook = ("Ponto vermelho,", "hoje é o seu fim.")
    parts += [
        burst(fade(t, 2.3, 2.85, 0.05, 0.15), 230, 760, "ZUM!", 74, color="#C96A12", r=130),
        burst(fade(t, 3.1, 3.7, 0.04, 0.2), 330, 790, "TUM!", 90, r=150),
        burst(fade(t, 6.2, 6.68, 0.04, 0.12), 850, 880, "PLAF!", 76, r=150),
        burst(fade(t, 7.25, 8.0, 0.06, 0.15), 235, 760, "RRÁ RRÁ!", 54, color="#4E3226", r=150),
        burst(fade(t, 8.35, 9.0, 0.08, 0.15), 600, 710, "Rru-cu!", 52, color=OUT, r=120),
        card(1 - ease(prog(t, 1.75, 1.9)), *hook, y=250, s1=76, s2=74) if t < 2 else "",
        card(fade(t, 2.0, 3.0, 0.1, 0.1), "Quase.", y=250, s1=104),
        card(fade(t, 3.3, 4.7, 0.15, 0.15), "Foi tudo", "de propósito.", y=250, s1=76, s2=84),
        card(fade(t, 5.02, 6.12, 0.15, 0.1), "Não. Se. Mexa.", y=250, s1=84),
        card(fade(t, 6.85, 8.1, 0.12, 0.12), "Era o POMBO", "o tempo todo!", y=250, s1=84, s2=80),
        card(fade(t, 8.12, 9.55, 0.15, 0.12), "Seu gato cai nessa?", "Comenta aqui!", y=250, s1=64, s2=70),
        card(ease(prog(t, 9.55, 9.72)), *hook, y=250, s1=76, s2=74) if t > 9.5 else "",
        segue(t, TOTAL, x=480, y=1610),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("laser", frame_svg, TOTAL)
