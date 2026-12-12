"""Short 'Roupa preta acabada de lavar' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo.

0-0.85    agachado, a abanar o rabo antes do bote | 'Roupa preta recém-lavada.'
0.85-1.45 salto para a pilha | POF!
1.45-3.45 rebola e deixa pelo laranja em tudo | 'Resistir? Nem tentei.'
3.45-5.9  o aspirador-robô chega, olha o desastre, ergue bandeira branca e vai embora
5.9-7.8   boina e fita métrica de estilista, roupa toda laranja | 'Agora combina comigo.'
7.8-9.35  'Marque quem vive cheio de pelo.'
9.3-9.92  um lençol preto atravessa o ecrã e repõe tudo (liga ao início)
"""
import math

from mochi_cena import burst, card, clamp, ease, fade, meow_open, svg_doc
from mochi_kit import mochi
from mochi_kit2 import _shadow
from mochi_props_aspirador import aspirador
from mochi_props_roupa import (bandeira, boina, estendal, fita, lencol, peca, pelos_no_ar, tufo, varanda, vasos)
from mochi_saida import render
from mochi_segue import segue
from musica_roupa import MEOWS, TOTAL

CY0 = 260                     # centro do desenho usado para rodar; as patas ficam 112 abaixo
HIT = 1.45
SWAP = 9.606                  # o lençol tapa tudo: volta-se ao início
PX, PY = 705, 1575            # base da pilha dobrada


def lerp(a, b, u):
    return a + (b - a) * u


def keys(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
    return pts[-1][1]


def fur_k(t):
    """Quanto de pelo há na roupa (0 a 1)."""
    return keys(t, [(HIT, 0.0), (2.2, 0.25), (3.4, 0.6), (4.2, 0.65), (5.75, 0.7), (6.2, 1.0)])


# ---------- roupa ----------

# (dobrada: tipo, x, y) -> (espalhada: tipo, x, y, rot, escala) -> (arrumada no fim: x, y)
ROUPA = [
    ("d0", 0, -44, "calca", 880, 1560, 68, 1.15),
    ("d1", 6, -122, "d1", 500, 1590, -13, 1.0),
    ("d2", -6, -200, "camisola", 405, 1440, -28, 1.1),
    ("d3", 4, -278, "camisola", 850, 1410, 24, 1.05),
]
EXTRA = [("meia", 250, 1600, 74, 1.0, 1), ("meia", 995, 1500, -50, 1.0, 3)]   # meias que saltam da pilha


def roupas(t):
    """Devolve (peças atrás do Mochi, peças à frente)."""
    k = fur_k(t)
    atras, frente = [], []
    if t < HIT:
        for i, (kd, dx, dy, *_) in enumerate(ROUPA):
            atras.append(peca(kd, PX + dx, PY + dy, 0, i, 0, seed=i * 7))
        return atras, frente
    back = ease((t - 5.85) / 0.55)                      # volta a ficar dobrada, já laranja
    for i, (kd, dx, dy, kd2, x2, y2, r2, s2) in enumerate(ROUPA):
        u = ease((t - HIT) / 0.45)
        x, y = lerp(PX + dx, x2, u), lerp(PY + dy, y2, u) - 170 * math.sin(math.pi * u)
        rot, s = r2 * u, lerp(1, s2, u)
        kind = kd if u < 0.25 else kd2
        if 1.9 <= t < 3.45:                             # a roupa leva encontrões enquanto ele rebola
            y -= 45 * abs(math.sin(2 * math.pi * 1.6 * (t - 1.9) + i * 1.4))
            rot += 14 * math.sin(2 * math.pi * 1.3 * (t - 1.9) + i * 2)
        if back > 0:
            tx, ty = 810 + dx * 0.9, 1600 + dy * 0.9
            x, y = lerp(x, tx, back), lerp(y, ty, back) - 200 * math.sin(math.pi * back)
            rot, s = rot * (1 - back), lerp(s, 0.9, back)
            if back > 0.6:
                kind = kd
        item = peca(kind, x, y, rot, i, k, s, seed=i * 7)
        (frente if i < 2 and back < 0.5 else atras).append(item)
    for j, (kind, x2, y2, r2, s2, tom) in enumerate(EXTRA):
        u = clamp((t - HIT) / 0.6)
        x, y = lerp(PX, x2, u), lerp(PY - 180, y2, u) - 320 * math.sin(math.pi * u)
        atras.append(peca(kind, x, y, r2 + 360 * (1 - u), tom, k, s2, seed=80 + j))
    return atras, frente


# ---------- Mochi ----------

def mochi_state(t):
    """t pode ser negativo (fim do ciclo, igual ao início)."""
    st = dict(cx=265, cy=1388, s=1.75, rot=0.0, sx=1.0, sy=1.0, expr="shock", blink=False, air=False)
    if t < 0.85:                                        # agachado, a abanar antes do bote
        w = math.sin(2 * math.pi * 3.5 * t)
        c = 1 + 0.35 * ease((t - 0.55) / 0.3)
        sq = 0.09 * c
        st.update(cx=265 + 13 * w, rot=6 + 5 * w, sx=1 + sq, sy=1 - sq)
        st["cy"] += 112 * st["s"] * sq
        return st
    if t < HIT:                                         # bote
        u = (t - 0.85) / (HIT - 0.85)
        sq = 0.0
        st.update(cx=lerp(265, 650, u), cy=lerp(1406, 1300, u) - 370 * math.sin(math.pi * u), rot=lerp(8, 0, u) + 22 * math.sin(math.pi * u),
                  sx=0.9, sy=1.12, expr="happy" if u > 0.45 else "shock", air=True)
        return st
    if t < 3.45:                                        # rebola de um lado para o outro
        u = clamp((t - 1.75) / 1.6)
        lt = t - HIT
        sq = 0.2 * math.exp(-lt * 9) * math.cos(lt * 22)
        x = keys(t, [(HIT, 650), (1.75, 650), (2.3, 390), (2.9, 730), (3.45, 470)])
        rot = keys(t, [(1.75, 0), (2.3, -360), (2.9, 0), (3.45, -372)])
        st.update(cx=x, cy=1340 - 60 * abs(math.sin(math.pi * u * 3)), rot=rot, sx=1 + sq, sy=1 - sq, expr="happy", air=True)
        return st
    if t < 5.7:                                         # deitado no meio do desastre
        lt = t - 3.45
        st.update(cx=470, cy=1315 + 5 * math.sin(2 * math.pi * 0.8 * lt), rot=-12 + 2 * math.sin(2 * math.pi * 0.6 * lt),
                  expr="happy", air=True)
        if 3.85 <= t < 4.75:
            st["expr"] = "normal"
            st["blink"] = 4.45 <= t < 4.57
        return st
    if t < 6.3:                                         # salta para a pose
        u = clamp((t - 5.7) / 0.6)
        st.update(cx=lerp(470, 340, u), cy=lerp(1315, 1320, u) - 190 * math.sin(math.pi * u), s=lerp(1.75, 1.9, ease(u)),
                  rot=lerp(-12, -360, ease(u)), expr="happy", air=True)
        return st
    lt = t - 6.3
    sq = 0.14 * math.exp(-lt * 8) * math.cos(lt * 20)
    st.update(cx=340, s=1.9, expr="happy", rot=-5 * ease(lt / 0.4) + 3 * math.sin(2 * math.pi * 0.9 * lt), sx=1 + sq, sy=1 - sq)
    st["cy"] = 1320 + 112 * 1.9 * sq
    if 8.15 <= t < 8.8:                                 # pulinho orgulhoso
        st["cy"] -= 60 * math.sin(math.pi * (t - 8.15) / 0.65)
    return st


def mochi_svg(t, tau):
    st = mochi_state(tau)
    body = mochi(st["expr"], st["blink"], mouth_open=meow_open(t, MEOWS + [MEOWS[-1] - TOTAL]))
    if st["air"]:
        body = body.replace(_shadow(), "")
    front = ""
    if 6.2 <= tau:                                      # veste-se de estilista
        front += f'<g opacity="{ease((tau - 6.2) / 0.2):.2f}">{fita(t)}</g>'
        u = clamp((tau - 6.3) / 0.35)
        bounce = -12 * math.exp(-(tau - 6.65) * 9) * abs(math.sin((tau - 6.65) * 20)) if tau > 6.65 else -190 * (1 - u * u)
        front += f'<g opacity="{clamp(u * 3):.2f}" transform="translate(0,{bounce:.1f})">{boina()}</g>'
    return (f'<g transform="translate({st["cx"]:.1f},{st["cy"]:.1f}) scale({st["s"]:.3f}) rotate({st["rot"]:.2f}) '
            f'scale({st["sx"]:.3f},{st["sy"]:.3f}) translate(-190,{-CY0})">{body}{front}</g>')


# ---------- aspirador ----------

def vac_svg(t):
    if not 3.4 <= t < 6.1:
        return ""
    x = keys(t, [(3.45, 1340), (4.05, 790), (5.4, 790), (5.55, 760), (6.05, 1400)])
    if t < 4.2:
        olhos, look = "atento", (-1, -0.3)
    elif t < 4.95:                                      # olha para um lado e para o outro
        olhos, look = "atento", (keys(t, [(4.2, -1), (4.35, -1), (4.55, 1), (4.7, 1), (4.9, -1)]), -0.6)
    else:
        olhos, look = "fechado", (0, 0)
    sink = 14 * ease((t - 4.95) / 0.2)                  # suspiro
    y = 1745 + sink + 3 * math.sin(2 * math.pi * 15 * t) * (0.3 if 4.05 < t < 5.45 else 1)
    k = ease((t - 5.05) / 0.25)
    out = bandeira(x + 110, y - 150, k, t)
    out += f'<g transform="translate({x:.1f},{y:.1f}) scale(0.92)">{aspirador(t, olhos, look)}'
    if t > 5.45:
        out += tufo(-70, -190, 1.6, 20) + tufo(30, -205, 1.3, -40) + tufo(130, -170, 1.5, 70)
    out += "</g>"
    if 4.95 <= t < 5.5:                                 # gota de suor
        out += (f'<path transform="translate({x - 175:.0f},{y - 250 + 40 * (t - 4.95):.0f}) scale(1.5)" d="M0 -26 Q18 2 12 14 Q0 28 -12 14 Q-18 2 0 -26 Z" '
                'fill="#8FD3F7" stroke="#3B6E96" stroke-width="4"/>')
    return out


def brilho(x, y, s, op):
    if op <= 0.02:
        return ""
    return (f'<path transform="translate({x},{y}) scale({s:.2f})" d="M0 -34 Q5 -5 34 0 Q5 5 0 34 Q-5 5 -34 0 Q-5 -5 0 -34 Z" '
            f'fill="#FFFBE0" stroke="#C98A1E" stroke-width="4" opacity="{op:.2f}"/>')


def frame_svg(t):
    swapped = t >= SWAP
    tau = t - TOTAL if swapped else t                   # depois do lençol, estado do início
    k = fur_k(tau)
    atras, frente = roupas(tau)
    parts = [varanda(t, TOTAL), estendal(t, k, TOTAL), vasos(t, TOTAL)]
    parts += atras
    st = mochi_state(tau)
    floor_shadow = (st["cy"] + 112 * st["s"]) if not st["air"] else None
    if tau < HIT:                                       # sombra da pilha
        parts.insert(len(parts) - len(atras),
                     f'<ellipse cx="{PX}" cy="{PY + 4}" rx="240" ry="30" fill="#3A2410" opacity="0.22"/>')
    if floor_shadow is None and (tau < 1.2 or 5.9 < tau):
        parts.append(f'<ellipse cx="{st["cx"]:.0f}" cy="1590" rx="170" ry="28" fill="#3A2410" opacity="0.18"/>')
    parts.append(mochi_svg(t, tau))
    parts += frente
    parts.append(vac_svg(tau))
    air = keys(tau, [(HIT, 0), (1.8, 1), (6.4, 0.9), (7.6, 0.45), (SWAP, 0.45)])
    parts.append(pelos_no_ar(t, air, TOTAL))
    for i, (x, y, t0) in enumerate(((150, 760, 6.15), (930, 850, 6.3), (640, 960, 6.45), (990, 1250, 6.6), (90, 1180, 6.75))):
        parts.append(brilho(x, y, 1.0 + 0.2 * (i % 2), fade(tau, t0, t0 + 0.7, 0.12, 0.25)))
    u = (t - 9.3) / 0.62
    if 0 < u < 1:
        parts.append(lencol(lerp(1130, -1450, u), t))
    intro = 1 - ease((t - 1.35) / 0.15) if t < 2 else ease((t - 9.66) / 0.18)
    parts += [
        burst(fade(tau, 1.38, 2.0, 0.06, 0.18), 800, 1000, "POF!", 84, r=145),
        burst(fade(tau, 5.35, 5.9, 0.08, 0.15), 830, 1170, "DESISTO", 52, color="#2B2B2B", r=132),
        card(intro, "Roupa preta", "recém-lavada.", y=240, s1=86, s2=82, c1="#2B2B2B") if t < 2 or t > 9.6 else "",
        card(fade(t, 1.6, 3.45, 0.12, 0.12), "Resistir?", "Nem tentei.", y=240, s1=84, s2=84),
        card(fade(t, 3.7, 5.95, 0.12, 0.12), "O aspirador", "veio limpar...", y=240, s1=80, s2=74),
        card(fade(t, 6.15, 7.8, 0.12, 0.1), "Agora combina", "comigo.", y=240, s1=82, s2=86),
        card(fade(t, 7.85, 9.55, 0.12, 0.14), "Marque quem vive", "cheio de pelo.", y=240, s1=68, s2=80),
        segue(t, TOTAL, x=480, y=1660),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("roupa", frame_svg, TOTAL)
