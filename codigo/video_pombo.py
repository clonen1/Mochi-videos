"""Vídeo 'O Mochi e o pombo' (1080x1920, 10 s, 30 fps), em loop. Sem diálogo. Estreia do pombo rival.

0-2.0    o pombo está aninhado na almofada ao sol, o Mochi leva um susto (miado 0.2) | 'Esse lugar é MEU!'
2.0-4.0  ameaças: miados 2.4 e 3.2, o pombo só boceja | 'Último aviso.'
4.0-5.0  o Mochi toma balanço e salta; o pombo levanta voo (PUF!) | 'Plano B: saltar.'
5.0-6.4  o Mochi, feliz, fica com a almofada | 'Vitória!'
6.4-7.25 o pombo volta a voar e aterra na cabeça do Mochi
7.25-9.3 pose de convencido lá em cima | 'Agora a almofada sou eu.'
9.3-10   o Mochi salta da almofada, o pombo cai direitinho no lugar (liga ao início)
"""
import math

from mochi_cena import burst, card, ease, fade, spring, svg_doc
from mochi_kit2 import _shadow
from mochi_props_passaros import mochi_cauda
from mochi_props_pombo import almofada, ceu, chamine, cidade, foco_de_sol, pena, pombo, telhado
from mochi_saida import render
from mochi_segue import segue
from musica_pombo import MEOWS, TOTAL

S = 1.55
FLOOR = 1430
AX = 300                    # centro do Mochi fora da almofada
BX = 735                    # centro do Mochi em cima da almofada
CUSH = 760
YA = FLOOR + 4              # onde assentam as patas (fora)
YB = FLOOR - 62             # onde assentam as patas (na almofada)
PK = 1.12                   # escala do pombo na almofada
HK = 1.0                    # escala do pombo na cabeça
PSEAT = (CUSH + 8, FLOOR - 70)
PHEAD = (BX - 6, YB - 280 * S + 6)


def meow_open(t, meows):
    """Como o de mochi_cena, mas sem o seno ligeiramente negativo no último instante do miado."""
    for t0 in meows:
        if t0 <= t <= t0 + 0.55:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.55)) ** 0.8
    return 0.0


def lerp(a, b, u):
    return a + (b - a) * u


def prog(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


def bez(p0, p1, p2, u):
    return tuple((1 - u) ** 2 * a + 2 * (1 - u) * u * b + u * u * c for a, b, c in zip(p0, p1, p2))


def mochi_state(t):
    """(centro x, y das patas, expressão, inclinação, escala x, escala y)"""
    x, y, tilt, sx, sy = AX, YA, 0.0, 1.0, 1.0
    expr = "shock"
    tau = (t - 9.7) % TOTAL          # susto que atravessa o fim e o início do loop
    if tau < 0.6:
        y -= 55 * math.sin(math.pi * tau / 0.6)
    if 0.3 <= t < 0.55:
        k = math.sin(math.pi * prog(t, 0.3, 0.55))
        sx, sy = 1 + 0.05 * k, 1 - 0.07 * k
    if 1.2 <= t < 2.0:
        expr = "angry"
    if 2.0 <= t < 4.0:
        expr = "angry"
        k = ease(prog(t, 2.0, 2.35))
        x += 36 * k
        tilt = 5 * k
        for t0 in MEOWS[1:3]:
            if t0 <= t < t0 + 0.55:
                m = math.sin(math.pi * (t - t0) / 0.55)
                x += 24 * m
                tilt += 5 * m
    if 4.0 <= t < 4.45:              # balanço: recua e agacha-se
        expr = "angry"
        k = ease(prog(t, 4.0, 4.35))
        x = lerp(AX + 36, AX - 20, k) + 5 * math.sin(t * 60) * k
        tilt = lerp(5, -3, k)
        sx, sy = 1 + 0.07 * k, 1 - 0.12 * k
    elif 4.45 <= t < 4.85:           # salto
        expr = "angry"
        u = prog(t, 4.45, 4.85)
        x = lerp(AX - 20, BX, u)
        y = lerp(YA, YB, u) - 250 * math.sin(math.pi * u)
        tilt = 12 * math.sin(math.pi * u)
        sx, sy = 0.95, 1.06
    elif 4.85 <= t < 9.3:
        x, y = BX, YB
        expr = "happy"
        if t < 5.2:
            k = math.sin(math.pi * prog(t, 4.85, 5.2))
            sx, sy = 1 + 0.08 * k, 1 - 0.11 * k
        elif t < 7.22:
            tilt = 3.5 * math.sin((t - 5.2) * 4.2) * (1 - ease(prog(t, 6.9, 7.2)))
        else:
            expr = "shock" if t < 8.05 else ("angry" if t < 8.75 else "sad")
            k = math.sin(math.pi * prog(t, 7.22, 7.55))
            sx, sy = 1 + 0.07 * k, 1 - 0.09 * k
    elif 9.3 <= t < 9.7:             # salta de volta, assustado
        u = prog(t, 9.3, 9.7)
        x = lerp(BX, AX, u)
        y = lerp(YB, YA, u) - 190 * math.sin(math.pi * u)
        tilt = -10 * math.sin(math.pi * u)
    return x, y, expr, tilt, sx, sy


def pombo_state(t):
    """(x, y, escala, argumentos de pombo(), rotação)"""
    if t < 4.43 or t >= 9.82:
        kw = dict(pose="pousado")
        if 1.15 <= t < 1.95:                     # abre um olho e volta a ignorar
            kw["expr"] = "normal" if t < 1.55 else "convencido"
        if 2.0 <= t < 3.3:
            kw["expr"] = "feliz"
        blow = max(meow_open(t, MEOWS[1:3]), 0.0)
        kw["tufo"] = 34 * blow + 3 * math.sin(t * 2 * math.pi)
        if 3.3 <= t < 3.95:                      # boceja
            kw["bico"] = math.sin(math.pi * prog(t, 3.3, 3.95))
            kw["expr"] = "feliz"
        x, y = PSEAT
        x += 14 * blow
        sq = 0.0
        if 9.82 <= t < 10:
            sq = math.sin(math.pi * prog(t, 9.82, 10.0))
        return x, y + 6 * sq, PK, kw, 0.0
    if t < 5.55:                                 # foge a voar para fora do ecrã
        u = prog(t, 4.43, 5.5)
        x, y = bez(PSEAT, (1010, 300), (1400, 700), u ** 0.75)
        return x, y, PK, dict(pose="voar", expr="surpreso" if t < 5.0 else "normal"), 10 * math.sin(math.pi * u)
    if t < 6.35:
        return 1500, 640, HK, dict(pose="voar"), 0.0
    if t < 7.22:                                 # regressa e aponta à cabeça
        u = prog(t, 6.35, 7.22)
        x, y = bez((1330, 760), (PHEAD[0] + 130, 600), PHEAD, ease(u) * 0.5 + u * 0.5)
        return x, y, HK, dict(pose="voar", expr="convencido" if u > 0.55 else "normal"), -6 * math.sin(math.pi * u)
    if t < 9.3:
        x, y = PHEAD
        if t < 7.62:
            kw = dict(pose="parado", expr="normal")
        elif t < 8.05:                           # ajeita-se
            kw = dict(pose="andar", expr="normal")
            x += 26 * math.sin(math.pi * 2 * prog(t, 7.62, 8.05))
        else:
            kw = dict(pose="convencido", tufo=5 * math.sin(t * 7))
            y -= 16 * max(0.0, 1 - spring(t - 8.05)) if t < 8.5 else 0
        y += 12 * math.sin(math.pi * prog(t, 7.22, 7.55))
        return x, y, HK, kw, 0.0
    u = prog(t, 9.3, 9.82)                       # desce direito à almofada
    x, y = bez(PHEAD, (PHEAD[0] + 60, PHEAD[1] - 130), PSEAT, ease(u))
    return x, y, lerp(HK, PK, u), dict(pose="voar", expr="convencido"), 0.0


def cush_squash(t):
    if 4.85 <= t < 9.3:
        return 0.7 + 0.3 * math.sin(math.pi * prog(t, 4.85, 5.2)) + (0.15 if t >= 7.22 else 0)
    if 4.5 <= t < 4.85:
        return 0.2 * (1 - prog(t, 4.5, 4.85))
    if 9.3 <= t < 9.82:
        return 0.7 * (1 - prog(t, 9.3, 9.45))
    return 0.2 + 0.25 * (math.sin(math.pi * prog(t, 9.82, 10.0)) if t >= 9.82 else 0)


def penas(t):
    out = ""
    if not 4.62 <= t < 7.0:
        return out
    u = t - 4.62
    for i, (dx, dy, vx, ph) in enumerate([(-90, -250, -50, 0.0), (60, -330, 40, 1.7), (150, -180, 25, 3.1), (-10, -400, -15, 4.4)]):
        spread = ease(u / 0.35)
        x = CUSH + dx * spread + vx * u + 36 * math.sin(u * 3.4 + ph) * spread
        y = FLOOR - 150 + dy * spread + 150 * u
        op = 1 - ease((u - 1.7) / 0.6)
        if op > 0.01:
            out += (f'<g opacity="{op:.2f}" transform="translate({x:.0f},{min(y, FLOOR + 30):.0f})">'
                    f'{pena(30 * math.sin(u * 3.4 + ph + 1) + i * 25, 1.15)}</g>')
    return out


def coracoes_sol(t):
    """Brilhos do sol quente enquanto o Mochi goza a vitória."""
    op = fade(t, 5.1, 6.7, 0.25, 0.3)
    if op <= 0:
        return ""
    out = ""
    for i, (x, y) in enumerate([(500, 1010), (975, 960), (1000, 1190), (465, 1190)]):
        k = 0.7 + 0.35 * math.sin(t * 8 + i * 1.8)
        out += (f'<path transform="translate({x},{y}) scale({k:.2f})" d="M0 -34 Q5 -5 34 0 Q5 5 0 34 Q-5 5 -34 0 Q-5 -5 0 -34 Z" '
                f'fill="#FFF6C4" stroke="#F2A64A" stroke-width="4" opacity="{op:.2f}"/>')
    return out


def frame_svg(t):
    cx, my, expr, tilt, sx, sy = mochi_state(t)
    px, py, pk, kw, prot = pombo_state(t)
    spot = 1.0 + 0.05 * math.sin(t * 2 * math.pi * 0.6)
    blink = any(a <= t < a + 0.12 for a in (5.9, 8.55))
    wag_speed, wag_amp = ((11, 12) if 1.2 <= t < 4.45 else (3.0, 7))
    wag = wag_amp * math.sin(t * wag_speed) * ease(prog(t, 0, 0.3)) * (1 - ease(prog(t, 9.7, 10)))
    gato = mochi_cauda(expr, wag, mouth_open=meow_open(t, MEOWS), blink=blink and expr != "happy")
    if 4.45 <= t < 4.85 or 9.3 <= t < 9.7 or (t - 9.7) % TOTAL < 0.6:
        gato = gato.replace(_shadow(), "")          # no ar não leva sombra agarrada às patas
    parts = [
        ceu(t),
        cidade(),
        chamine(40, FLOOR + 10, t),
        telhado(FLOOR),
        foco_de_sol(CUSH, FLOOR - 20, spot),
        f'<g transform="translate({CUSH},{FLOOR + 14})">{almofada(cush_squash(t))}</g>',
        penas(t),                                    # atrás do Mochi para nunca lhe tapar a cara
        # o Mochi é escalado à volta das patas (190, 378)
        f'<g transform="translate({cx:.1f},{my:.1f}) scale({S * sx:.3f},{S * sy:.3f}) rotate({tilt:.1f}) translate(-190,-378)">{gato}</g>',
        f'<g transform="translate({px:.1f},{py:.1f}) rotate({prot:.1f}) scale({pk:.3f})">{pombo(t=t, **kw)}</g>',
        coracoes_sol(t),
        burst(fade(t, 1.2, 1.95, 0.08, 0.2), 890, 880, "Rru.", 62, color="#4E3226", r=105),
        burst(fade(t, 2.4, 3.0, 0.06, 0.15), 600, 800, "MIAU!", 70, r=140),
        burst(fade(t, 3.2, 3.75, 0.06, 0.15), 520, 700, "MIAU!!", 78, r=160),
        burst(fade(t, 4.7, 5.15, 0.04, 0.15), 330, 840, "PUF!", 88, r=150),
        burst(fade(t, 7.22, 7.8, 0.04, 0.2), 245, 760, "PLOC!", 76, color="#4E3226", r=140),
        burst(fade(t, 8.3, 9.2, 0.08, 0.2), 245, 760, "Rru-cu!", 62, color="#4E3226", r=140),
        card(fade(t, -0.2, 1.95, 0.1, 0.2), "Esse lugar", "é MEU!", y=250, s1=76, s2=88),
        card(fade(t, 2.05, 3.95, 0.2, 0.2), "Último aviso.", y=250, s1=84),
        card(fade(t, 4.0, 4.98, 0.12, 0.15), "Plano B: saltar.", y=250, s1=76),
        card(fade(t, 5.05, 6.85, 0.15, 0.25), "Vitória!", y=250, s1=100),
        card(fade(t, 7.45, 9.35, 0.2, 0.2), "Agora a almofada", "sou eu.", y=250, s1=70, s2=90),
        card(fade(t, 9.55, 10.6, 0.25, 0.2), "Esse lugar", "é MEU!", y=250, s1=76, s2=88),
        segue(t, TOTAL, x=470, y=1610),
    ]
    return svg_doc(parts)


if __name__ == "__main__":
    render("pombo", frame_svg, TOTAL)
