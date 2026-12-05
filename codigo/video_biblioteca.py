"""Short 'O espirro na biblioteca' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-1.7   uma pena no nariz, o espirro a chegar; o pombo de óculos: 'Chiu!' (0.55)
1.7-3.3 o Mochi aguenta: bochechas cheias, cara vermelha
3.3-5.3 'AH... AAH...', estica-se todo; segundo 'Chiu!' (3.65); aperta com todas as forças
5.3-7.0 consegue! suspiro de alívio e a pena voa até ao bico do pombo
7.0-7.8 o pombo incha | 7.8 ATCHIM gigante: folhas, óculos e candeeiros pelo ar
8.4-9.5 o Mochi devolve o 'Chiu!' | 8.9-10 a pena volta ao nariz do Mochi (liga ao início)
"""
import math

from mochi_cena import burst, card, clamp, ease, fade, svg_doc
from mochi_kit import mochi
from mochi_props_biblioteca import (TABLE, balao, candeeiro, defs, folha, folhas, fundo, gota, livro_aberto, mesa,
                                    oculos, pilha)
from mochi_props_pombo import pena, pombo
from mochi_saida import render
from mochi_segue import segue
from musica_biblioteca import SNEEZE, TOTAL

CX, S, FY = 370, 1.7, TABLE + 12
PX, PY, PS = 850, TABLE + 14, 1.22
NOSE = (CX + 2, FY - 184 * S)
BEAK = (PX - 160 * PS, PY - 203 * PS)


def lerp(a, b, k):
    return a + (b - a) * k


def curve(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            return lerp(va, vb, ease((t - a) / (b - a)))
    return keys[-1][1]


def wrap(t):
    """Tempo contínuo à volta da emenda: 9.0..10 passa a -1..0."""
    return t - TOTAL if t >= 9.0 else t


# ------------------------------------------------------------ Mochi
def mochi_state(t):
    u = wrap(t)
    # inspiração (estica) e aperto (achata)
    stretch = curve(u, [(-1, 0), (-0.6, 0), (-0.25, .05), (0, .075), (.35, .11), (.55, .02), (1.0, .08), (1.55, .12), (1.8, -.07),
                        (2.5, -.05), (3.0, .0), (3.35, .06), (3.75, .10), (3.95, .08), (4.4, .17), (4.65, -.13), (5.35, -.14),
                        (5.6, 0), (5.9, .06), (6.25, -.05), (6.7, 0), (7.4, 0), (7.75, .05), (7.9, -.08), (8.3, 0), (9.0, 0)])
    tilt = curve(u, [(-1, 0), (-0.5, 0), (0, -6), (.35, -9), (.55, -1), (1.55, -10), (1.8, 4), (2.6, 1), (3.35, -4), (4.4, -13),
                     (4.65, 5), (5.35, 5), (5.7, 0), (6.25, 4), (6.7, 0), (7.8, 0), (7.95, -10), (8.45, 0), (9.0, 0)])
    shake = curve(u, [(1.6, 0), (1.8, 5), (3.0, 3), (3.4, 2), (4.4, 6), (4.65, 13), (5.2, 14), (5.45, 0)])
    red = curve(u, [(1.6, 0), (2.0, .5), (3.2, .35), (4.4, .6), (4.8, 1), (5.25, 1), (5.6, 0)])
    puff = curve(u, [(1.62, 0), (1.82, 1), (2.9, .8), (3.2, 0), (4.55, 0), (4.7, 1.15), (5.35, 1.15), (5.55, 0)])
    mouth = 0.0
    if u < 0.5:
        expr, blink = ("normal" if u < -0.3 else "sad"), u >= 0.0 - 0.05
        mouth = curve(u, [(-0.4, 0), (0, .6), (.35, 1), (.5, .3)])
    elif u < 0.95:
        expr, blink = "shock", False                    # apanhado pelo 'Chiu!'
    elif u < 1.65:
        expr, blink, mouth = "sad", True, curve(u, [(.95, .2), (1.55, 1)])
    elif u < 3.0:
        expr, blink = "ko", True
    elif u < 3.6:
        expr, blink = "sad", False
    elif u < 4.6:
        expr, blink, mouth = "sad", u > 3.95, curve(u, [(3.6, .2), (3.85, .8), (4.0, .4), (4.4, 1)])
    elif u < 5.4:
        expr, blink = "ko", True
    elif u < 7.1:
        expr, blink = "happy", False
    elif u < 7.8:
        expr, blink = "normal", False
    elif u < 8.45:
        expr, blink = "shock", False
    elif u < 9.0:
        expr, blink = "angry", 8.45 <= u < 8.55
    else:
        expr, blink = "normal", False
    return stretch, tilt, shake, red, puff, expr, blink, mouth


def cheeks(p):
    if p <= 0.02:
        return ""
    out = ""
    for x in (126, 254):
        out += (f'<ellipse cx="{x}" cy="203" rx="{27 * p:.1f}" ry="{23 * p:.1f}" fill="#F7A26A" stroke="#8A4A1E" stroke-width="4"/>'
                f'<ellipse cx="{x}" cy="206" rx="{16 * p:.1f}" ry="{11 * p:.1f}" fill="#F47F78" opacity="0.8"/>'
                f'<ellipse cx="{x - 8}" cy="{196 - 4 * p:.1f}" rx="{6 * p:.1f}" ry="{4 * p:.1f}" fill="#FFE6C8"/>')
    return out


def cat(t):
    stretch, tilt, shake, red, puff, expr, blink, mouth = mochi_state(t)
    dx = shake * math.sin(t * 2 * math.pi * 11)
    sx, sy = S * (1 - 0.55 * stretch), S * (1 + stretch)
    extra = ""
    if red > 0:
        extra += f'<ellipse cx="190" cy="166" rx="86" ry="72" fill="#E8352E" opacity="{0.30 * red:.2f}"/>'
    body = mochi(expr, blink, mouth_open=mouth)
    out = (f'<g transform="translate({CX + dx:.1f},{FY}) rotate({tilt:.2f}) scale({sx:.3f},{sy:.3f}) translate(-190,-378)">'
           f'{body}{extra}{cheeks(puff)}</g>')
    u = wrap(t)
    if 1.85 <= u < 3.0 or 4.65 <= u < 5.4:           # gotas de esforço
        for i, (x, y) in enumerate([(150, 920), (590, 900), (620, 1060)]):
            p = (u * 1.8 + i * 0.37) % 1
            out += gota(x + (x - CX) * 0.22 * p, y + 60 * p, 1.1, 1 - p ** 3)
    if 5.5 <= u < 6.4:                               # suspiro de alívio
        p = (u - 5.5) / 0.9
        for i in range(3):
            out += (f'<circle cx="{NOSE[0] + 100 + 150 * p + 34 * i:.0f}" cy="{NOSE[1] + 50 - 20 * i * p:.0f}" r="{12 + 8 * i + 14 * p:.0f}" '
                    f'fill="#FFFFFF" opacity="{0.55 * math.sin(math.pi * p):.2f}"/>')
    return out


# ------------------------------------------------------------ pombo
def pigeon(t):
    u = wrap(t)
    chiu = any(a <= u < a + 0.7 for a in (0.5, 3.6))
    lean = curve(u, [(.45, 0), (.6, -9), (1.1, -9), (1.35, 0), (3.55, 0), (3.7, -11), (4.2, -11), (4.45, 0),
                     (7.1, 0), (7.72, 17), (7.84, -24), (8.15, -20), (8.5, 14), (9.1, 0)])
    dx = curve(u, [(.45, 0), (.6, -22), (1.1, -22), (1.35, 0), (3.55, 0), (3.7, -28), (4.2, -28), (4.45, 0),
                   (7.72, 20), (7.84, -30), (8.0, 70), (8.7, 60), (9.3, 0)])
    hop = 0.0
    if 7.82 <= u < 8.6:
        hop = 150 * math.sin(math.pi * (u - 7.82) / 0.78)
    sy = curve(u, [(7.1, 1), (7.72, 1.2), (7.84, .82), (8.2, 1.05), (8.6, .9), (8.9, 1)])
    pose, expr, bico, tufo, blink = "parado", None, 0.0, 0.0, False
    if chiu:
        bico = 0.55 + 0.1 * math.sin(u * 30)
        expr = "convencido"
    elif 5.75 <= u < 6.9:
        expr = "feliz"                                # aprova
        lean = 6 * math.sin((u - 5.75) * 9) * (1 - ease((u - 6.5) / 0.4))
    elif 6.9 <= u < 7.25:
        expr = "surpreso"
    elif 7.25 <= u < 7.8:
        blink, bico = True, curve(u, [(7.25, .2), (7.75, 1)])
        tufo = 22 * math.sin(u * 55)
        dx += 7 * math.sin(u * 70)
    elif 7.8 <= u < 8.55:
        pose, blink, bico, tufo = "voar", u < 8.15, 1.0 if u < 8.1 else 0.3, 35
        expr = "surpreso"
    elif 8.55 <= u < 9.25:
        expr, tufo = "surpreso", 28 * (1 - ease((u - 8.9) / 0.35))
    body = pombo(pose, t, expr=expr, tufo=tufo, bico=bico, blink=blink)
    # posição do olho conforme a pose (para os óculos)
    breath = math.sin(t * 2 * math.pi * 0.8)
    hx, hy, rot = (-88.0, -190.0, -4.0) if pose == "voar" else (-58.0, -214.0 + 2 * breath, 0.0)
    if pose == "voar":
        hy += -7 * math.sin(t * 2 * math.pi * 3.2 - 1.2)
    glass_on = f'<g transform="translate({hx},{hy:.1f}) rotate({rot}) translate(-18,-8)">{oculos()}</g>'
    flying = 7.82 <= u < 9.25
    g = (f'<g transform="translate({PX + dx:.1f},{PY - hop:.1f}) scale({PS}) rotate({lean:.1f},0,-60) scale(1,{sy:.3f})">'
         f'{body}{"" if flying else glass_on}</g>')
    if flying:                                        # os óculos saltam e voltam ao sítio
        p = (u - 7.82) / 1.43
        ex, ey = PX - 76 * PS, PY - 222 * PS
        gx = ex - 150 * math.sin(math.pi * p)
        gy = ey - 330 * math.sin(math.pi * p)
        g += f'<g transform="translate({gx:.1f},{gy:.1f}) rotate({-720 * ease(p):.0f}) scale({PS})">{oculos()}</g>'
    return g


# ------------------------------------------------------------ a pena que faz cócegas
def feather(t):
    u = wrap(t)
    tickle = (NOSE[0] + 34, NOSE[1] - 4)
    if u < 5.5:
        stretch, tilt = mochi_state(t)[:2]
        h = 188 * S * (1 + stretch)                  # acompanha o nariz
        a = math.radians(tilt)
        x = CX + 34 + h * math.sin(a) + mochi_state(t)[2] * math.sin(t * 2 * math.pi * 11)
        y = FY - h * math.cos(a)
        x, y, ang = x, y, -18 + 12 * math.sin(2 * math.pi * u * 3)
    elif u < 7.2:                                    # o suspiro leva-a até ao pombo
        p = ease((u - 5.55) / 1.65)
        start = (CX + 34, FY - 188 * S)
        x = lerp(start[0], BEAK[0] + 4, p)
        y = lerp(start[1], BEAK[1] - 16, p) - 230 * math.sin(math.pi * p) + 24 * math.sin(p * 14) * (1 - p)
        ang = -18 + 360 * p + 18
    elif u < 7.8:
        x, y, ang = BEAK[0] + 4, BEAK[1] - 16 + 4 * math.sin(u * 60), -10 + 14 * math.sin(u * 40)
    else:                                            # sobe com o espirro e vem pousar no nariz do Mochi
        v = t - 7.8 if t >= 7.8 else t + TOTAL - 7.8
        p = clamp(v / 1.65)
        end = (CX + 34, FY - 188 * S)
        x = lerp(BEAK[0], end[0], ease(p)) + 90 * math.sin(p * math.pi * 3) * (1 - p)
        y = lerp(BEAK[1], end[1], ease(p)) - 600 * math.sin(math.pi * p ** 0.7) * (1 - 0.3 * p)
        ang = -18 + 720 * (1 - ease(p))
        if u > -0.55:
            stretch, tilt = mochi_state(t)[:2]
            k = ease((u + 0.55) / 0.2)
            h = 188 * S * (1 + stretch)
            a = math.radians(tilt)
            x = lerp(x, CX + 34 + h * math.sin(a), k)
            y = lerp(y, FY - h * math.cos(a), k)
            if k >= 1:
                ang = -18 + 12 * math.sin(2 * math.pi * u * 3)
    return f'<g transform="translate({x:.1f},{y:.1f})">{pena(ang, 1.15)}</g>'


def frame_svg(t):
    u = wrap(t)
    age = (t - SNEEZE) % TOTAL
    boom = math.exp(-age * 4) if age < 1.5 else 0.0
    qx, qy = 18 * boom * math.sin(age * 70), 14 * boom * math.cos(age * 57)
    swing = 11 * math.exp(-age * 2.4) * math.sin(age * 15) if age < 2.0 else 0.0
    swing *= 1 - ease((age - 1.6) / 0.4)

    scene = [fundo(), candeeiro(128, TABLE - 60, 0.95, -swing), candeeiro(985, TABLE - 66, 0.9, swing * 1.4), mesa(),
             folhas(age, BEAK[0] + 40, BEAK[1], False), pilha(95, TABLE + 66), cat(t), pigeon(t), livro_aberto(800, TABLE + 42, 0.92),
             folha(560, TABLE + 48, 78, 0.6, 0.45) if not 0 <= age < 3.5 else ""]
    parts = [defs(), f'<g transform="translate({qx:.1f},{qy:.1f})">{"".join(scene)}</g>']

    if 0 <= age < 0.9:                               # sopro do espirro
        p = age / 0.9
        for i, a in enumerate((150, 168, 186, 204, 222, 240)):
            r = math.radians(a)
            r0, r1 = 40 + 800 * p, 170 + 1000 * p
            parts.append(f'<path d="M{BEAK[0] + r0 * math.cos(r):.0f} {BEAK[1] + r0 * math.sin(r):.0f} '
                         f'L{BEAK[0] + r1 * math.cos(r):.0f} {BEAK[1] + r1 * math.sin(r):.0f}" stroke="#FFFFFF" '
                         f'stroke-width="{16 - 2 * (i % 2)}" stroke-linecap="round" opacity="{0.8 * (1 - p):.2f}"/>')
    parts.append(folhas(age, BEAK[0] + 40, BEAK[1], True))
    parts.append(feather(t))

    parts += [
        balao(fade(t, 0.5, 1.5, 0.08, 0.15), 830, 855, "Chiu!", (770, 1080)),
        balao(fade(t, 3.6, 4.55, 0.08, 0.15), 820, 855, "CHIU!!", (750, 1080), 78, 190),
        balao(fade(t, 8.5, 9.45, 0.1, 0.15), 250, 665, "Chiu!", (310, 800)),
        burst(fade(t, SNEEZE, 8.45, 0.05, 0.2), 540, 700, "ATCHIM!", 100, r=215),
        burst(fade(t, 4.0, 4.6, 0.06, 0.1), 215, 720, "AAH...", 58, color="#2F5E9E", r=120),
        card(fade(u, -0.7, 1.68, 0.1, 0.1) if u < 5 else 0, "Na biblioteca...", "vem aí um espirro!", y=230, s1=76, s2=66),
        card(fade(t, 1.7, 3.35, 0.1, 0.1), "Aguenta, Mochi.", "AGUENTA!", y=230, s1=76, s2=90),
        card(fade(t, 3.37, 5.4, 0.1, 0.1), "Não, não,", "NÃO!", y=230, s1=78, s2=96),
        card(fade(t, 5.5, 6.95, 0.12, 0.1), "CONSEGUI!", "Nem um pio.", y=230, s1=92, s2=66, c1="#2E8B57"),
        card(fade(t, 6.98, 7.8, 0.1, 0.05), "Espera...", "o pombo?!", y=230, s1=76, s2=80),
        card(fade(t, 8.2, 9.3, 0.12, 0.1), "Quem é que faz", "barulho agora?", y=230, s1=72, s2=78),
        segue(t, TOTAL, x=540, y=1700),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("biblioteca", frame_svg, TOTAL)
