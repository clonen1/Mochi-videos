"""Vídeo 'O Mochi e o aspirador-robô' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo. Estreia do aspirador.

0-1.3    o aspirador avança, o Mochi em pânico | 'ELE VEM AÍ!' (visível desde o 1.º quadro) | miado 0.15
1.3-2.0  salto para cima da máquina de lavar
2.1-4.6  pose de corajoso | 'Medo? Eu?' / 'Vim só ver a vista.' | BIP! em 3.45 (susto) e volta à pose
4.6-5.7  a máquina entra em centrifugação | 'Centrifugação!' | miado 4.95
5.7-6.55 o Mochi é projetado, dá uma cambalhota e aterra em cima do aspirador (PUF!)
6.55-9.15 boleia de rei: coroa, capa de toalha | 'Foi tudo' / 'planeado.' | miado 7.9
9.15-10  TURBO: o aspirador foge de baixo dele, o Mochi cai, o aspirador volta para trás (liga ao início)

A parte do pânico usa o tempo 'tau' (de -0.55 a 1.3) para o último quadro ligar sem salto ao primeiro.
"""
import math

from mochi_cena import FONT, burst, card, clamp, ease, fade, meow_open, spring, svg_doc
from mochi_kit import mochi
from mochi_kit2 import _shadow
from mochi_props_aspirador import ASSENTO, aspirador, capa, cesto, coroa, lavandaria_bg, luz_manha, maquina
from mochi_saida import render
from mochi_segue import segue
from musica_aspirador import MEOWS, TOTAL

S = 1.5
FY = 1600                       # chão onde andam as personagens
MAQ = (300, 1485)               # base da máquina
TOPO = MAQ[1] - 438             # onde o Mochi assenta no tampo
SEAT = FY + ASSENTO + 6         # onde assenta em cima do aspirador
START_X = 385


def lerp(a, b, u):
    return a + (b - a) * u


def keys(t, pts):
    """Interpolação suave entre pontos (tempo, valor)."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1:
            return lerp(v0, v1, ease((t - t0) / (t1 - t0)))
    return pts[-1][1]


def tau_of(t):
    return t - TOTAL if t > 5 else t


# ---------- aspirador ----------

def vac_x(t):
    if t >= 9.15 or t < 1.9:
        tau = tau_of(t)
        if tau < -0.55:                                   # arranca para a direita
            return lerp(ride_x(9.15), 960, ease((t - 9.15) / (TOTAL - 0.55 - 9.15)))
        if tau < 1.3:                                     # avança sobre o Mochi
            return lerp(960, 705, (tau + 0.55) / 1.85)
        return keys(t, [(1.3, 705), (1.9, 640)])
    if t < 6.55:
        return keys(t, [(1.9, 640), (2.8, 790), (4.7, 790), (5.2, 850), (5.75, 850), (6.45, 590)])
    return ride_x(t)


def ride_x(t):
    return keys(t, [(6.55, 590), (6.9, 560), (8.05, 450), (9.15, 640)])


def vac_state(t):
    """(olhos, look)"""
    if t >= 9.15 and t < TOTAL - 0.55:
        return "turbo", (1, 0)
    if t >= 9.15 or t < 1.3:
        return "atento", (-1, -0.2)
    if t < 2.1:
        return "normal", (-1, -1)
    if t < 4.7:
        if 3.43 <= t < 3.8:
            return "atento", (-1, -1)
        return ("fechado" if 2.85 <= t < 2.98 else "normal"), (-1, -1)
    if t < 6.55:
        return "atento", (-0.7, -1)
    if t < 7.0:
        return "fechado", (0, 0)
    return "feliz", (0, 0)


def vac_vibe(t):
    """Tremer do motor (ciclo certo: 15 Hz)."""
    moving = 1.0 if (t < 1.9 or t >= 9.15) else 0.35
    return 3.5 * moving * math.sin(2 * math.pi * 15 * t)


def vac_squash(t):
    lt = t - 6.55
    if 0 <= lt < 0.6:
        return 1 - 0.2 * math.exp(-lt * 8) * math.cos(lt * 22)
    return 1.0


def vac_lean(t):
    if t >= 9.15 or t < 1.3:
        tau = tau_of(t)
        if tau < -0.55:
            return 7 * math.sin(math.pi * clamp((t - 9.15) / 0.3))
        return -2.5 + 1.5 * math.sin(2 * math.pi * 4 * t)
    return 0.0


# ---------- Mochi ----------

def mochi_state(t):
    """dict: cx, feet, expr, rot, sx, sy, air (sem sombra), blink"""
    st = dict(cx=START_X, feet=FY, expr="shock", rot=0.0, sx=1.0, sy=1.0, air=False, blink=False)
    tau = tau_of(t)
    if (t < 1.3) or (t >= TOTAL - 0.55):                      # pânico no chão (aos pulinhos, a recuar)
        hop = 85 * abs(math.sin(math.pi * (tau + 0.2) / 0.5))
        k = clamp((tau + 0.55) / 0.15)
        st.update(feet=FY - hop * k, cx=START_X - 45 * ease(tau / 1.2) if tau > 0 else START_X,
                  rot=-7 + 3 * math.sin(2 * math.pi * 7 * t), air=hop * k > 8)
        c = 1 - clamp(hop / 25)
        st.update(sx=1 + 0.07 * c * k, sy=1 - 0.08 * c * k)
        if t >= TOTAL - 0.55:
            u = clamp((tau + 0.55) / 0.15)                     # acabou de cair
            st["sx"] += 0.12 * (1 - u)
            st["sy"] -= 0.14 * (1 - u)
        return st
    if t < 1.5:                                              # agacha
        u = math.sin(math.pi / 2 * clamp((t - 1.3) / 0.2))
        tau0 = 1.3
        hop = 85 * abs(math.sin(math.pi * (tau0 + 0.2) / 0.5))
        st.update(cx=lerp(START_X - 45, 330, u * 0.2), feet=FY - hop * (1 - ease((t - 1.3) / 0.1)),
                  sx=1 + 0.16 * u, sy=1 - 0.2 * u, rot=-7 * (1 - u))
        return st
    if t < 2.05:                                             # salto para a máquina
        u = clamp((t - 1.5) / 0.55)
        x0 = lerp(START_X - 45, 330, 0.2)
        st.update(cx=lerp(x0, 290, u), feet=lerp(FY, TOPO, u) - 330 * math.sin(math.pi * u),
                  rot=-14 * math.sin(math.pi * u), sx=0.92, sy=1.1, air=True)
        return st
    if t < 4.6:                                              # 'não tenho medo'
        lt = t - 2.05
        sq = math.exp(-lt * 9) * math.cos(lt * 20)
        st.update(cx=290, feet=TOPO, sx=1 + 0.15 * sq, sy=1 - 0.17 * sq)
        if t < 2.45:
            st["expr"] = "shock"
        elif t < 3.45:
            st.update(expr="happy", rot=-6 * ease((t - 2.45) / 0.3))
        elif t < 3.95:                                       # BIP: salta de susto
            u = (t - 3.45) / 0.5
            j = math.sin(math.pi * clamp(u / 0.7))
            st.update(expr="shock", feet=TOPO - 55 * j, air=j > 0.15, rot=-9 * j)
        else:
            st.update(expr="happy", rot=-6 * ease((t - 3.95) / 0.25))
        return st
    if t < 5.7:                                              # centrifugação
        k = ease((t - 4.6) / 0.8)
        st.update(cx=290 + 17 * k * math.sin(2 * math.pi * 11 * t), feet=TOPO - 22 * k * abs(math.sin(2 * math.pi * 6.5 * t)),
                  rot=9 * k * math.sin(2 * math.pi * 8 * t), expr="shock" if t > 4.8 else "normal")
        c = ease((t - 5.5) / 0.2)
        st.update(sx=1 + 0.14 * c, sy=1 - 0.18 * c)
        return st
    if t < 6.55:                                             # voo com cambalhota
        u = clamp((t - 5.7) / 0.85)
        st.update(cx=lerp(290, ride_x(6.55), u), feet=lerp(TOPO, SEAT, u) - 300 * math.sin(math.pi * u),
                  rot=360 * ease(u), expr="shock", air=True)
        return st
    if t < 9.15:                                             # rei
        lt = t - 6.55
        sq = math.exp(-lt * 8) * math.cos(lt * 21)
        sink = 150 * (1 - vac_squash(t))
        st.update(cx=ride_x(t), feet=SEAT + sink + vac_vibe(t), sx=1 + 0.16 * sq, sy=1 - 0.18 * sq)
        if t < 7.05:
            st["expr"] = "shock"
        else:
            st.update(expr="happy", rot=-5 + 2.5 * math.sin((t - 7.05) * 4))
        return st
    # 9.15 -> TOTAL-0.55: fica no ar um instante e cai no ponto de partida
    u = clamp((t - 9.15) / (TOTAL - 0.55 - 9.15))
    st.update(cx=lerp(ride_x(9.15), START_X, ease(u)),
              feet=lerp(SEAT, FY, u * u) - 90 * math.sin(math.pi * u), rot=lerp(-3, -7, u) + 14 * math.sin(math.pi * u),
              air=True)
    return st


def crown_state(t):
    """(opacidade, deslocamento (dx, dy) no espaço do Mochi, rotação)"""
    if t < 7.0:
        return 0, 0, 0, 0
    if t < 7.35:                                             # cai do alto e assenta
        u = (t - 7.0) / 0.35
        return clamp(u * 3), 0, -170 * (1 - u * u), -25 * (1 - u)
    if t < 9.15:
        lt = t - 7.35
        return 1, 0, -14 * math.exp(-lt * 9) * abs(math.sin(lt * 20)), 0
    return 0, 0, 0, 0


def mochi_svg(t, st):
    body = mochi(st["expr"], st["blink"], mouth_open=meow_open(t, MEOWS))
    if st["air"] or TOPO - 80 < st["feet"] < SEAT + 60:
        body = body.replace(_shadow(), "")                   # no ar ou em cima de algo: sem sombra de chão
    back, front = "", ""
    if 6.95 <= t < 9.35:
        op = ease((t - 6.95) / 0.2) * (1 - ease((t - 9.15) / 0.2))
        back = f'<g opacity="{op:.2f}">{capa(t)}</g>'
    cop, cdx, cdy, crot = crown_state(t)
    if cop > 0:
        front = f'<g opacity="{cop:.2f}" transform="translate({cdx},{cdy:.1f}) rotate({crot:.1f},190,70)">{coroa()}</g>'
    # rotação à volta do meio do corpo no voo; à volta dos pés no resto
    pivot = 250 if 5.7 <= t < 6.55 else 378
    return (f'<g transform="translate({st["cx"]:.1f},{st["feet"]:.1f}) scale({S}) translate(0,{pivot - 378}) '
            f'rotate({st["rot"]:.2f}) scale({st["sx"]:.3f},{st["sy"]:.3f}) translate(-190,{-pivot})">{back}{body}{front}</g>')


# ---------- efeitos ----------

def drum_angle(t):
    """Roda sempre; acelera na centrifugação. Dá voltas certas em 10 s (loop)."""
    base = 360 * 6 * t / TOTAL
    extra = 360 * 6 * ease((t - 4.6) / 1.9)                 # 6 voltas a mais entre 4.6 e 6.5
    return base + extra


def spin_k(t):
    return ease((t - 4.6) / 0.6) * (1 - ease((t - 5.9) / 0.6))


def gota(x, y, s, rot, op):
    return (f'<path transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})" d="M0 -26 Q18 2 12 14 Q0 28 -12 14 Q-18 2 0 -26 Z" '
            f'fill="#8FD3F7" stroke="#3B6E96" stroke-width="4" opacity="{op:.2f}"/>')


def tracos(x, y, ang, n, ln, op, col="#5A3420"):
    out = ""
    for i in range(n):
        yy = (i - (n - 1) / 2) * 34
        extra = 22 * (i % 2)
        out += f'<path d="M{extra} {yy} L{ln + extra} {yy}" stroke="{col}" stroke-width="9" stroke-linecap="round"/>'
    return f'<g opacity="{op:.2f}" transform="translate({x:.0f},{y:.0f}) rotate({ang})">{out}</g>'


def estrela(x, y, s, op):
    if op <= 0.02:
        return ""
    return (f'<path transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" d="M0 -30 Q4 -4 30 0 Q4 4 0 30 Q-4 4 -30 0 Q-4 -4 0 -30 Z" '
            f'fill="#FFE58A" stroke="#B9822B" stroke-width="3" opacity="{op:.2f}"/>')


def palavra(op, x, y, txt, size=62, rot=-8, col="#D8343A"):
    if op <= 0.02:
        return ""
    return (f'<g opacity="{op:.2f}" transform="translate({x:.0f},{y:.0f}) rotate({rot})"><text font-family="{FONT}" font-weight="bold" '
            f'font-size="{size}" text-anchor="middle" fill="{col}" stroke="#FFFFFF" stroke-width="14" stroke-linejoin="round">{txt}</text>'
            f'<text font-family="{FONT}" font-weight="bold" font-size="{size}" text-anchor="middle" fill="{col}">{txt}</text></g>')


def frame_svg(t):
    t = t % TOTAL
    st = mochi_state(t)
    vx = vac_x(t)
    olhos, look = vac_state(t)
    k = spin_k(t)
    shake_x = 15 * k * math.sin(2 * math.pi * 11 * t)
    shake_r = 2.2 * k * math.sin(2 * math.pi * 8 * t + 0.7)

    parts = [lavandaria_bg(t, TOTAL)]
    parts.append(f'<g transform="translate({MAQ[0] + shake_x:.1f},{MAQ[1]}) rotate({shake_r:.2f})">'
                 f'{maquina(drum_angle(t), 3.0 * ease((t - 4.5) / 0.3) * (1 - ease((t - 6.6) / 0.4)), "#FF6B5E" if k > 0.2 else "#6BE08A")}</g>')
    parts.append(f'<g transform="translate(945,1425) scale(0.95)">{cesto()}</g>')

    sq = vac_squash(t)
    vac = (f'<g transform="translate({vx:.1f},{FY + vac_vibe(t) * 0.5:.1f}) rotate({vac_lean(t):.2f}) '
           f'scale({2 - sq:.3f},{sq:.3f})">{aspirador(t, olhos, look)}</g>')
    msvg = mochi_svg(t, st)
    parts += [vac, msvg]                                    # o Mochi fica sempre à frente
    parts.append(luz_manha(t, TOTAL))

    hx, hy = st["cx"], st["feet"] - 320 * S          # alto da cabeça
    tau = tau_of(t)
    # pânico: gotas de suor, traços de susto, pó atrás do aspirador e 'VRRR'
    if t < 1.4 or t >= TOTAL - 0.45:
        op = clamp((tau + 0.45) / 0.1) * (1 - ease((tau - 1.2) / 0.2))
        for i, (dx, dy, r) in enumerate([(-205, 120, -55), (-228, 215, -80), (195, 90, 50)]):
            ph = ((t * 2) + i * 0.33) % 1
            side = -1 if dx < 0 else 1
            parts.append(gota(hx + dx + side * 26 * ph, hy + dy + 30 * ph, 1.15, r, op * (1 - ph * 0.6)))
        parts.append(tracos(hx - 235, hy + 40, 35, 3, 52, op))
        wig = 5 * math.sin(2 * math.pi * 8 * t)
        parts.append(palavra(op, min(vx + 20, 870) + wig, 1285, "VRRRR!", 68, -9, "#3E5F85"))
        parts.append(tracos(vx + 242, FY - 120, 0, 3, 70, op * 0.85, "#FFF6EA"))
    if 1.55 <= t < 2.0:
        parts.append(tracos(st["cx"] + 120, st["feet"] - 10, 55, 3, 75, 0.8))
    # BIP!
    parts.append(palavra(fade(t, 3.42, 3.95, 0.06, 0.15), vx + 60, 1255, "BIP!", 78, 8, "#3E5F85"))
    # centrifugação
    if k > 0.05:
        for sgn in (-1, 1):
            xx = MAQ[0] + sgn * 262 + 7 * math.sin(2 * math.pi * 10 * t)
            parts.append(f'<path d="M{xx:.0f} 1110 q{sgn * 34} 70 0 140 M{xx + sgn * 34:.0f} 1135 q{sgn * 26} 46 0 92" fill="none" stroke="#5A3420" '
                         f'stroke-width="10" stroke-linecap="round" opacity="{k:.2f}"/>')
    parts.append(burst(fade(t, 4.85, 5.7, 0.08, 0.15), 815, 660, "BRRRUM!", 62, r=165))
    if 5.82 <= t < 6.5:
        for i in range(1, 6):
            u = clamp((t - 5.7) / 0.85 - i * 0.07)
            x = lerp(290, ride_x(6.55), u)
            y = lerp(TOPO, SEAT, u) - 300 * math.sin(math.pi * u) - 190
            parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{22 - i * 3}" fill="#FFFFFF" opacity="{0.75 - i * 0.11:.2f}"/>')
    parts.append(burst(fade(t, 6.55, 7.0, 0.04, 0.2), 900, 1110, "PUF!", 74, r=112))
    # brilhos reais
    if 7.35 <= t < 9.15:
        for i, (dx, dy) in enumerate([(-215, 50), (205, 25), (-250, 260), (265, 230), (150, -45)]):
            ph = ((t - 7.35) * 1.4 + i * 0.23) % 1
            parts.append(estrela(st["cx"] + dx, hy + dy, 0.5 + 0.7 * math.sin(math.pi * ph), math.sin(math.pi * ph)))
    # turbo: coroa a cair e traços
    if 9.15 <= t < 9.6:
        u = (t - 9.15) / 0.45
        cx0 = ride_x(9.15)
        parts.append(f'<g transform="translate({cx0 - 150 * u:.0f},{SEAT - 478 - 160 * u + 760 * u * u:.0f}) rotate({-300 * u:.0f}) '
                     f'scale({S}) translate(-190,-62)" opacity="{1 - ease((u - 0.7) / 0.3):.2f}">{coroa()}</g>')
        parts.append(palavra(fade(t, 9.15, 9.55, 0.05, 0.1), 850, 1270, "TURBO!", 72, 7, "#E0701C"))
        parts.append(tracos(vx - 360, FY - 120, 0, 3, 90, 1 - u, "#FFF6EA"))

    # cartões (o primeiro aparece já completo em t=0; volta a entrar no fim para o loop)
    c1 = 1.0 if t < 1.5 else (1 - ease((t - 1.5) / 0.2) if t < 2.0 else ease((t - 9.62) / 0.2))
    parts += [
        card(c1, "ELE VEM AÍ!", y=250, s1=96),
        card(fade(t, 2.15, 4.55, 0.2, 0.2), "Medo? Eu?", "Vim só ver a vista.", y=250, s1=92, s2=68),
        card(fade(t, 4.65, 6.45, 0.15, 0.2), "Centrifugação!", y=250, s1=84),
        card(fade(t, 7.15, 9.4, 0.2, 0.2), "Foi tudo", "planeado.", y=250, s1=84, s2=92),
    ]
    parts.append(segue(t, TOTAL, x=540, y=690))
    return svg_doc(parts)


if __name__ == "__main__":
    render("aspirador", frame_svg, TOTAL)
