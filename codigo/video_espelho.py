"""Short 'Tem um gato estranho na minha casa!' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

9.5-1.6  arqueado e eriçado diante do espelho, o reflexo imita
1.6-3.3  estica-se até ao vidro e dá duas patadas (PAF 2.8 e 3.12) | 'Ele faz tudo igual!'
3.3-5.25 vai atrás do espelho, o reflexo some; espreita por cima (4.1-4.7) | 'Cadê ele?'
5.25-6.4 de volta: o reflexo, sozinho, pisca o olho e manda um carinho | 'Ué... eu não fiz isso!'
6.4-8.15 encostam as testas | 'Às vezes o susto é só você mesmo.'
8.2-9.5  'O seu gato se reconhece?' (o reflexo pisca outra vez às escondidas)
9.5-10   salta para a pose do início (loop)
"""
import math
import re

from mochi_cena import burst, card, clamp, ease, fade, meow_open, spring, svg_doc
from mochi_kit import _eyes, mochi
from mochi_props_espelho import (GTOP, arm, defs, fluff, heart, mirror_front, mirror_glass, mirror_stand, question,
                                 room, shadow, star)
from mochi_saida import render
from mochi_segue import segue
from musica_espelho import BACK, HITS, MEOWS, TOTAL

S, FY, HX = 1.55, 1530, 285          # escala, chão e sítio do Mochi (o reflexo fica em 1080 - x)
TAU = 2 * math.pi


def lerp(a, b, k):
    return a + (b - a) * k


def mix(p, q, k):
    return {n: lerp(p[n], q[n], k) for n in p}


def P(x=HX, fy=FY, sx=S, sy=S, rot=0.0, fluff_=0.0, paw=0.0, py=0.0):
    return dict(x=x, fy=fy, sx=sx, sy=sy, rot=rot, fluff=fluff_, paw=paw, py=py)


def arched(u):
    """Pose arqueada do gancho; u é o tempo à volta do ponto de loop."""
    hop = abs(math.sin(math.pi * (u + 0.2) / 0.6)) * (1 - ease((u - 0.55) / 0.5))
    shake = math.sin(TAU * 9 * u)
    return P(x=272 + 3 * shake - 8 * hop, fy=FY - 80 * hop, sx=S * 0.95, sy=S * (1.09 + 0.02 * math.sin(TAU * 3 * u)),
             rot=-9 + 2.0 * shake, fluff_=1.0)


STRETCH = P(x=318, sx=S * 1.07, sy=S * 0.91, rot=15)
TOUCH = P(x=324, sx=S, sy=S * 0.98, rot=14)


def real_pose(t):
    if t >= BACK:                                              # salto de volta ao gancho
        k = (t - BACK) / (TOTAL - BACK)
        p = mix(TOUCH, arched(t - TOTAL), ease(k))
        p["fy"] -= 110 * math.sin(math.pi * k)
        return p
    if t < 1.55:
        return arched(t)
    if t < 2.35:                                               # estica-se devagar até ao vidro
        p = mix(arched(1.55), STRETCH, ease((t - 1.55) / 0.55))
        p["rot"] += 1.5 * math.sin((t - 1.55) * 16) * ease((t - 2.0) / 0.2)
        return p
    if t < 3.3:                                                # recolhe e patada, duas vezes
        wind = P(x=292, sx=S * 0.98, sy=S * 1.04, rot=2, paw=0.45, py=-120)
        hit = P(x=318, sx=S * 1.04, sy=S * 0.96, rot=11, paw=1.0, py=0)
        keys = [(2.35, STRETCH), (2.62, wind), (HITS[0], hit), (2.95, wind), (HITS[1], hit), (3.3, P(x=300))]
        for (a, p), (b, q) in zip(keys, keys[1:]):
            if a <= t < b:
                k = (t - a) / (b - a)
                return mix(p, q, k * k if q is hit else ease(k))
    if t < 3.95:                                               # vai para trás do espelho
        k = ease((t - 3.3) / 0.6)
        p = P(x=lerp(300, 797, k), fy=lerp(FY, 1500, k), sx=S * (1 - .06 * k), sy=S * (1 - .06 * k))
        hop = abs(math.sin(math.pi * (t - 3.3) / 0.2)) * (1 - ease((t - 3.7) / 0.2))
        p["fy"] -= 34 * hop
        p["rot"] = 7 * math.sin(math.pi * clamp((t - 3.3) / 0.6))
        return p
    if t < 4.85:                                               # sobe e espreita por cima
        up = 940
        if t < 4.25:
            k = (t - 3.95) / 0.3
            fy = lerp(1500, up, ease(k)) - 45 * math.sin(math.pi * clamp((k - 0.5) / 0.5))
        else:
            fy = lerp(up, 1500, ease((t - 4.65) / 0.2) ** 1.6)
        rot = 13 * math.sin((t - 4.2) * TAU / 0.62) * ease((t - 4.15) / 0.15) * (1 - ease((t - 4.6) / 0.15))
        return P(x=797, fy=fy, sx=S * 0.94, sy=S * 0.94, rot=rot)
    if t < 5.3:                                                # volta para a frente
        k = ease((t - 4.85) / 0.45)
        p = P(x=lerp(797, HX, k), fy=lerp(1500, FY, k), sx=S * lerp(.94, 1, k), sy=S * lerp(.94, 1, k))
        p["fy"] -= 30 * abs(math.sin(math.pi * (t - 4.85) / 0.22)) * (1 - ease((t - 5.15) / 0.15))
        p["rot"] = -6 * math.sin(math.pi * k)
        return p
    p = P()
    q = math.sin(math.pi * clamp((t - 5.3) / 0.25))            # assenta
    p["sy"] *= 1 - 0.09 * q
    p["sx"] *= 1 + 0.06 * q
    if t >= 5.8:                                               # sobressalto
        h = math.sin(math.pi * clamp((t - 5.8) / 0.3))
        r = ease((t - 5.8) / 0.12) * (1 - ease((t - 6.3) / 0.2))
        p["fy"] -= 55 * h
        p["rot"] = -8 * r
    if t >= 6.4:                                               # encosta a testa
        p = mix(P(), TOUCH, ease((t - 6.4) / 0.5))
        if t >= 6.9:
            p["rot"] += 2.6 * math.sin((t - 6.9) * TAU / 0.9) * (1 - ease((t - 9.2) / 0.3))
            p["x"] += 5 * math.sin((t - 6.9) * TAU / 0.9) * (1 - ease((t - 9.2) / 0.3))
    return p


def reflection_pose(t):
    """Igual à do Mochi, menos quando o reflexo decide agir sozinho."""
    p = real_pose(t)
    if 3.3 <= t < 5.3:                                         # o "outro" sai pelo lado contrário do vidro
        base = 300 if t < 4.4 else HX
        p["x"] = HX - (p["x"] - base)
    if 5.3 <= t < 6.4:
        k = ease((t - 5.4) / 0.2) * (1 - ease((t - 6.25) / 0.15))
        p = P(x=HX + 26 * k, rot=11 * k)
        h = math.sin(math.pi * clamp((t - 5.72) / 0.3))
        p["sy"] *= 1 + 0.05 * h
    return p


def real_face(t):
    """(expressão, olhos fechados, olho a piscar)."""
    if t >= 9.62 or t < 0.8:
        return "shock", False, False
    if t < 1.6:
        return "angry", False, False
    if t < 2.35:
        return "normal", 2.12 <= t < 2.2, False
    if t < 3.3:
        return "angry", False, False
    if t < 4.1:
        return "normal", False, False
    if t < 4.85:
        return "shock" if t > 4.3 else "normal", False, False
    if t < 5.8:
        return "normal", 5.36 <= t < 5.46, False
    if t < 6.4:
        return "shock", False, False
    if t < 6.72:
        return "normal", False, False
    return "happy", False, False


def reflection_face(t):
    if 5.3 <= t < 5.55:
        return "normal", False, False
    if 5.55 <= t < 6.05:
        return "normal", False, True
    if 6.05 <= t < 6.4:
        return "happy", False, False
    if 8.75 <= t < 9.3:                                        # pisca outra vez, com o Mochi de olhos fechados
        return "normal", False, True
    return real_face(t)


def cat_svg(expr, blink, wink, mouth):
    svg = mochi(expr, blink, mouth_open=mouth)
    if wink:
        eyes = _eyes("normal", False)
        left = re.findall(r"<circle[^>]*/>", eyes)
        closed = re.findall(r"<path[^>]*/>", _eyes("happy", False))
        svg = svg.replace(eyes, left[0] + left[2] + closed[1])
    # a sombra é desenhada à parte, presa ao chão
    return re.sub(r'fill="#3A2410" opacity="[\d.]+"', 'fill="#3A2410" opacity="0"', svg)


def point(p, qx, qy):
    a = math.radians(p["rot"])
    x, y = (190 - qx) * p["sx"], (qy - 378) * p["sy"]      # desenho virado: cauda para fora do espelho
    return p["x"] + x * math.cos(a) - y * math.sin(a), p["fy"] + x * math.sin(a) + y * math.cos(a)


def cat(t, p, face):
    expr, blink, wink = face
    mouth = meow_open(t, MEOWS + [m - TOTAL for m in MEOWS])
    out = (f'<g transform="translate({p["x"]:.1f},{p["fy"]:.1f}) rotate({p["rot"]:.2f}) scale({-p["sx"]:.3f},{p["sy"]:.3f}) '
           f'translate(-190,-378)">{fluff(p["fluff"], t)}{cat_svg(expr, blink, wink, mouth)}</g>')
    if p["paw"] > 0.05:
        sx, sy = point(p, 132, 278)
        tx, ty = 538 - 26 * p["sx"], 1270 + p["py"]
        k = p["paw"]
        out += arm(sx, sy, lerp(sx, tx, k), lerp(sy, ty, k), p["sx"])
    return out


def frame_svg(t):
    p, q = real_pose(t), reflection_pose(t)
    behind = 3.3 <= t < 5.3
    real = cat(t, p, real_face(t))
    air = clamp(1 - (FY - p["fy"]) / 300)

    ripple = None
    for h in HITS:
        if 0 <= t - h < 0.6:
            ripple = t - h
    parts = [defs(), room(t), mirror_stand()]
    if behind:
        parts.append(real)
    parts.append(mirror_glass(t))
    parts.append(f'<g clip-path="url(#vidro)"><g transform="translate(1080,0) scale(-1,1)">'
                 f'{shadow(q["x"], FY - 8, S, clamp(1 - (FY - q["fy"]) / 300))}{cat(t, q, reflection_face(t))}</g>'
                 f'<rect x="540" y="700" width="540" height="900" fill="#B9A6E8" opacity="0.09"/></g>')
    parts.append(mirror_front(t, ripple, 1270))
    if behind:
        g = ease((t - 4.12) / 0.1) * (1 - ease((t - 4.62) / 0.1))        # patinhas agarradas ao topo
        if g > 0.02:
            for dx in (-92, 92):
                x = p["x"] + dx
                parts.append(f'<g opacity="{g:.2f}"><ellipse cx="{x:.0f}" cy="{GTOP - 22 + abs(dx) * 0.12:.0f}" rx="44" ry="30" fill="#FFF6EA" '
                             f'stroke="#8A4A1E" stroke-width="7"/><path d="M{x - 14:.0f} {GTOP - 12} l0 20 M{x + 14:.0f} {GTOP - 12} l0 20" '
                             f'stroke="#C9A173" stroke-width="5" stroke-linecap="round"/></g>')
    else:
        parts += [shadow(p["x"], FY - 8, S, air), real]

    # toque das patas no vidro
    for i, h in enumerate(HITS):
        parts.append(burst(fade(t, h, h + 0.3, 0.03, 0.12), 540, 1090 - 40 * i, "PAF!", 58, r=100))

    # o carinho do reflexo atravessa o vidro
    if 5.72 <= t < 6.45:
        k = ease((t - 5.72) / 0.65)
        x, y = lerp(740, 420, k), lerp(1230, 1050, k) - 130 * math.sin(math.pi * k)
        parts.append(heart(x, y, 62 * spring(t - 5.72), 1 - ease((t - 6.3) / 0.15), rot=-14 * math.sin(k * 7)))
    parts.append(star(905, 1105, 34, fade(t, 5.57, 5.95, 0.08, 0.2), "#FFFFFF"))
    parts.append(star(905, 1105, 30, fade(t, 8.78, 9.2, 0.1, 0.2), "#FFFFFF"))
    parts.append(question(105, 1035, spring(t - 5.86) * (1 - ease((t - 6.35) / 0.12)) if t >= 5.86 else 0))

    # testas encostadas: corações a subir
    if 6.85 <= t < BACK:
        out_op = 1 - ease((t - 9.3) / 0.2)
        parts.append(heart(540, 965 - 14 * math.sin((t - 6.85) * 4), 58 * spring(t - 6.85), out_op))
        for i in range(4):
            k = ((t - 6.9) * 0.55 + i / 4) % 1
            if t - 6.9 >= i / 4 / 0.55:
                x = 540 + (-1) ** i * (90 + 70 * k) + 14 * math.sin(k * 9)
                parts.append(heart(x, 1000 - 270 * k, 20 + 8 * (i % 2), math.sin(math.pi * k) * out_op))

    hook = card(1 - ease((t - 1.45) / 0.14) if t < 2 else ease((t - 9.55) / 0.16),
                "Tem um gato estranho", "na minha casa!", y=230, s1=62, s2=80)
    parts += [
        burst(1 - ease((t - 0.75) / 0.2) if t < 2 else ease((t - 9.78) / 0.14), 135, 790, "FSSS!", 48, color="#6B3FA0", r=100),
        hook if (t < 1.6 or t > 9.5) else "",
        card(fade(t, 1.64, 3.35, 0.12, 0.1), "Ele faz tudo", "igual!", y=230, s1=76, s2=92),
        card(fade(t, 3.55, 5.15, 0.12, 0.12), "Cadê ele?", y=230, s1=86),
        card(fade(t, 5.5, 6.5, 0.12, 0.1), "Ué...", "eu não fiz isso!", y=230, s1=80, s2=78),
        card(fade(t, 6.53, 8.2, 0.14, 0.12), "Às vezes o susto", "é só você mesmo.", y=230, s1=70, s2=70, c1="#6B3FA0"),
        card(fade(t, 8.24, 9.55, 0.14, 0.12), "O seu gato", "se reconhece?", y=230, s1=80, s2=88),
        segue(t, TOTAL, x=420, y=1665),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("espelho", frame_svg, TOTAL)
