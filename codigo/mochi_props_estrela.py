"""Cenário e adereços de 'O Mochi e a estrela que faltava': colina do parque à noite, pinheirinho, caixotes,
poça, lanternas e a estrela imperfeita feita pelos amigos. Também guarda os tempos partilhados com a música.

Coordenadas do mundo: o palco é 1920x1080, mas o céu vai até y=-1000 e o chão até y=1500 (a câmara sobe e aproxima).
"""
import math

# ---------- tempos (segundos) ----------
TOTAL = 98.0
T = dict(gancho=0.0, enfeitar=4.0, escada=16.0, poca=31.0, lanterna=44.0, triste=57.0, juntos=65.5, topo=79.0,
         brilho=86.0, cartao=92.0)

E_HANG = [5.6, 7.4]                    # Mochi pendura bolas
E_WRAP = 9.6                           # enrolado nas luzes
E_PULL = 13.2                          # o aspirador puxa
E_FREE = 14.4                          # luzes no pinheiro
S_CRATES = [18.3, 19.3, 20.3, 21.3]    # caixotes aterram
S_JUMPS = [22.0, 22.8, 23.6, 24.4]     # subida
S_REACH = 25.4
S_WOBBLE = 26.4
S_FALL = 27.6
S_LAND = 28.5
P_SEE = 32.2
P_JUMP = 34.9
P_SPLASH = 35.6
P_TAP = 39.3
P_SHAKE = 41.2
L_JUMPS = [45.6, 46.8]
L_GRAB = 48.2
L_THROW = 50.4
L_TOP = 51.3
L_BEND = 52.0
L_SPRING = 54.2
G_LEAF = 66.8
G_FEATHER = 68.8
G_FOIL = 70.8
G_SCARF = 73.0
G_JOIN = 75.0                          # as pontas juntam-se
G_LIGHT = 76.4                         # a estrela acende
U_TAKE = 82.0                          # o pombo pega na estrela
U_PLACE = 83.4
U_LIGHTS = 84.4
MSG = 87.0

MEOWS = [0.5, 11.0, 26.0, 33.2, 38.0, 58.6, 74.0, 85.0, 94.2]
COOS = [6.6, 29.6, 36.8, 68.3, 81.6, 90.6]

PX, PY = 1180, 940                     # base do pinheirinho
PH = 650                               # altura


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ellipse(cx, cy, rx, ry, fill, op=1.0, extra=""):
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" opacity="{op:.3f}" {extra}/>'


def glow(x, y, r, color="#FFD27A", op=1.0, n=5):
    """Halo suave: círculos empilhados (o cairosvg não tem blur)."""
    return "".join(ellipse(x, y, r * (1 - i / (n + 1)), r * (1 - i / (n + 1)), color, 0.055 * op) for i in range(n))


def star_path(x, y, r, inner=0.45, rot=0.0, points=5):
    pts = []
    for i in range(points * 2):
        a = math.radians(-90 + rot + i * 180 / points)
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{x + math.cos(a) * rr:.1f} {y + math.sin(a) * rr:.1f}")
    return "M" + " L".join(pts) + "Z"


# ---------- céu e fundo ----------
def sky(t):
    out = ('<defs><linearGradient id="ceu" gradientUnits="userSpaceOnUse" x1="0" y1="-900" x2="0" y2="820">'
           '<stop offset="0" stop-color="#0B1030"/><stop offset="0.5" stop-color="#1B2456"/>'
           '<stop offset="0.82" stop-color="#3A3B75"/><stop offset="1" stop-color="#6A5484"/></linearGradient></defs>'
           '<rect x="-500" y="-1100" width="2900" height="2200" fill="url(#ceu)"/>')
    for i in range(170):
        x = (i * 277.3 + 31) % 2500 - 280
        y = (i * 131.7 + 17) % 1600 - 900
        r = 1.4 + (i % 4) * 0.7
        op = 0.35 + 0.4 * math.sin(t * (1.1 + (i % 5) * 0.3) + i)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#FFF4CF" opacity="{clamp(op, 0.08, 0.8):.2f}"/>'
        if i % 23 == 0:
            out += f'<path d="{star_path(x, y, 11, 0.22, 0, 4)}" fill="#FFF4CF" opacity="{clamp(op, 0.2, 0.8):.2f}"/>'
    # lua
    out += glow(1680, 150, 230, "#FFF2C8", 1.3, 7)
    out += '<circle cx="1680" cy="150" r="82" fill="#FFF3CF"/>'
    out += '<circle cx="1655" cy="128" r="16" fill="#EBDCAE"/><circle cx="1708" cy="172" r="22" fill="#EBDCAE"/><circle cx="1700" cy="118" r="9" fill="#EBDCAE"/>'
    # nuvens finas
    for cx, cy, s, sp in ((380, 90, 1.0, 5), (1380, 300, 0.7, 3), (900, -520, 1.2, 4)):
        x = cx + sp * t
        for dx, dy, rx, ry in ((0, 0, 150, 24), (80, -14, 90, 26), (-90, 8, 100, 17)):
            out += ellipse(x + dx * s, cy + dy * s, rx * s, ry * s, "#8D88C0", 0.14)
    return out


def _tree_far(x, y, s, c):
    return (f'<g transform="translate({x},{y}) scale({s})"><rect x="-9" y="-20" width="18" height="60" fill="{c}"/>'
            f'<circle cx="0" cy="-62" r="52" fill="{c}"/><circle cx="-38" cy="-34" r="38" fill="{c}"/><circle cx="40" cy="-32" r="36" fill="{c}"/></g>')


def _pine_far(x, y, s, c):
    return (f'<path transform="translate({x},{y}) scale({s})" d="M0 -150 L34 -90 L18 -90 L52 -40 L32 -40 L66 20 L-66 20 L-32 -40 '
            f'L-52 -40 L-18 -90 L-34 -90Z" fill="{c}"/>')


def hills(t):
    out = '<path d="M-500 720 Q0 600 420 690 T1180 660 Q1600 590 2400 700 L2400 1100 L-500 1100Z" fill="#2E3466"/>'
    for i, x in enumerate((-120, 40, 150, 420, 1420, 1520, 1800, 1930, 2060)):
        y = 690 - 25 * math.sin(i * 1.7)
        out += (_pine_far if i % 3 == 1 else _tree_far)(x, y, 0.62 + 0.14 * (i % 3), "#272C59")
    out += '<path d="M-500 800 Q100 710 620 790 T1500 770 Q1900 720 2400 790 L2400 1200 L-500 1200Z" fill="#21414F"/>'
    for i, x in enumerate((20, 560, 1650, 1880)):
        out += (_tree_far if i % 2 == 0 else _pine_far)(x, 772, 0.95 + 0.1 * (i % 2), "#1B3440")
    # banco de parque ao longe
    out += ('<g transform="translate(1690,815)" fill="#3D2F3C"><rect x="-95" y="-56" width="190" height="14" rx="5"/>'
            '<rect x="-95" y="-34" width="190" height="14" rx="5"/><rect x="-100" y="-10" width="200" height="16" rx="5"/>'
            '<rect x="-84" y="-58" width="12" height="94"/><rect x="72" y="-58" width="12" height="94"/></g>')
    return out


def ground(t):
    out = ('<defs><linearGradient id="relva" gradientUnits="userSpaceOnUse" x1="0" y1="840" x2="0" y2="1200">'
           '<stop offset="0" stop-color="#3C7A5A"/><stop offset="0.45" stop-color="#2C5E4C"/><stop offset="1" stop-color="#17383A"/></linearGradient></defs>'
           '<path d="M-500 900 Q200 822 960 852 T2400 880 L2400 1600 L-500 1600Z" fill="url(#relva)"/>')
    for k, op in enumerate((0.07, 0.06, 0.05)):
        out += ellipse(PX - 80, 955, 760 - k * 180, 120 - k * 26, "#FFC870", op)
    for i in range(90):
        x = (i * 211.7 + 13) % 2500 - 280
        y = 880 + (i * 67.3) % 320
        s = 0.6 + (y - 880) / 420
        lean = 3 * math.sin(t * 1.4 + i)
        out += (f'<path d="M{x:.0f} {y:.0f} q{-6 * s:.0f} {-14 * s:.0f} {-10 * s + lean:.0f} {-20 * s:.0f} M{x:.0f} {y:.0f} q{2 * s:.0f} {-18 * s:.0f} '
                f'{lean:.0f} {-27 * s:.0f} M{x:.0f} {y:.0f} q{7 * s:.0f} {-12 * s:.0f} {12 * s + lean:.0f} {-17 * s:.0f}" fill="none" '
                f'stroke="#62A474" stroke-width="{3.2 * s:.1f}" stroke-linecap="round" opacity="0.65"/>')
        if i % 6 == 0:
            fx, fy = x + 34, y + 6
            out += "".join(ellipse(fx + 7 * s * math.cos(a * 1.2566), fy + 5 * s * math.sin(a * 1.2566), 5 * s, 4 * s,
                                   ("#F4E9FF", "#FFD9E2", "#FFF0B8")[i % 3], 0.85) for a in range(5))
            out += ellipse(fx, fy, 4 * s, 3 * s, "#F6C343")
    return out


def lantern(x, y, s=1.0, color="#F59A4C", t=0.0, lit=1.0):
    fl = 1 + 0.06 * math.sin(t * 5 + x)
    out = glow(x, y, 110 * s * fl, "#FFC266", lit, 6)
    out += f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
    out += '<rect x="-20" y="-52" width="40" height="14" rx="4" fill="#4A2A2A"/>'
    out += f'<ellipse cx="0" cy="0" rx="46" ry="42" fill="{color}" stroke="#7A3A22" stroke-width="5"/>'
    out += '<ellipse cx="0" cy="2" rx="28" ry="30" fill="#FFD77A" opacity="0.75"/><ellipse cx="0" cy="4" rx="14" ry="17" fill="#FFF3C0" opacity="0.9"/>'
    out += '<path d="M-16 -39 Q-36 0 -16 39 M16 -39 Q36 0 16 39 M0 -42 L0 42" fill="none" stroke="#B8552C" stroke-width="3" opacity="0.7"/>'
    out += '<rect x="-20" y="38" width="40" height="13" rx="4" fill="#4A2A2A"/><path d="M0 51 L0 68" stroke="#F6C343" stroke-width="5" stroke-linecap="round"/>'
    return out + "</g>"


def string_lanterns(t):
    """Dois postes e um cordão de lanternas quentes por cima de tudo (no fundo)."""
    out = ""
    for x in (70, 1860):
        out += (f'<rect x="{x - 11}" y="205" width="22" height="680" rx="8" fill="#3B2A33"/>'
                f'<rect x="{x - 6}" y="215" width="5" height="640" fill="#6B4A4A" opacity="0.7"/>'
                f'<circle cx="{x}" cy="200" r="18" fill="#3B2A33"/>' + ellipse(x, 885, 52, 12, "#10252B", 0.5))
    out += '<path d="M70 215 Q965 395 1860 215" fill="none" stroke="#2A1E2A" stroke-width="6"/>'
    for i, u in enumerate((0.09, 0.22, 0.78, 0.91)):
        x = 70 + 1790 * u
        y = (1 - u) ** 2 * 215 + 2 * (1 - u) * u * 395 + u * u * 215
        sw = 4 * math.sin(t * 1.2 + i * 2)
        out += lantern(x + sw, y + 52, 0.82, ("#F59A4C", "#E96A5A", "#F2B84B", "#D9708C")[i % 4], t)
    return out


def fireflies(t, op=1.0):
    out = ""
    for i in range(16):
        x = (i * 157 + 60) % 1900 + 45 * math.sin(t * 0.5 + i * 2.1)
        y = 560 + (i * 89) % 420 + 30 * math.sin(t * 0.8 + i)
        k = clamp(0.5 + 0.5 * math.sin(t * 2.2 + i * 1.9))
        out += glow(x, y, 20, "#E9FF9A", k * op * 1.8, 4)
        out += ellipse(x, y, 3.5, 3.5, "#F5FFC0", 0.85 * k * op)
    return out


# ---------- pinheirinho ----------
def bend_pt(x, y, bend):
    """(x, y) relativos à base; `bend` -1..1 verga o topo para a esquerda (-) ou direita (+)."""
    u = clamp(-y / PH, 0, 1.2)
    return x + bend * 360 * u ** 2, y + abs(bend) * 330 * u ** 2.2


def top_pos(bend=0.0):
    x, y = bend_pt(0, -PH, bend)
    return PX + x, PY + y


def _qline(p0, p1, p2, n=10):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (i / n for i in range(n + 1))]


def _poly(pts, bend):
    q = [bend_pt(x, y, bend) for x, y in pts]
    return "M" + " L".join(f"{PX + x:.1f} {PY + y:.1f}" for x, y in q) + "Z"


TIERS = [(-70, 225, -300), (-205, 188, -420), (-335, 148, -535), (-455, 108, -650)]   # (base, meia largura, topo)
BAUBLES = [(-150, -122, "#E5534B"), (60, -108, "#F6C343"), (158, -135, "#5AA9E6"), (-62, -165, "#F6C343"),
           (-112, -252, "#5AA9E6"), (98, -262, "#E5534B"), (18, -300, "#B77BD8"), (-72, -372, "#E5534B"),
           (74, -385, "#F6C343"), (-30, -490, "#5AA9E6"), (42, -515, "#E5534B"),
           (-130, -90, "#B77BD8"), (112, -192, "#F6C343")]          # as duas últimas são penduradas em cena
WIRES = [((-185, -122), (-20, -55), (190, -150)), ((-150, -262), (10, -190), (148, -290)),
         ((-112, -392), (0, -325), (104, -415)), ((-70, -500), (10, -455), (60, -540))]


def bauble(x, y, color, s=1.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s})"><rect x="-7" y="-27" width="14" height="10" rx="3" fill="#D9B25A" stroke="#5A3A1A" stroke-width="3"/>'
            f'<circle r="20" fill="{color}" stroke="#5A2A2A" stroke-width="4"/>'
            '<ellipse cx="-7" cy="-7" rx="6" ry="5" fill="#FFFFFF" opacity="0.75"/></g>')


def pine(t, bend=0.0, n_baubles=11, lights=0.55):
    out = ellipse(PX, PY + 6, 250, 30, "#0D2229", 0.4)
    out += f'<rect x="{PX - 30}" y="{PY - 85}" width="60" height="88" rx="10" fill="#7A4A32" stroke="#3E2418" stroke-width="6"/>'
    cols = [("#2F7A55", "#24624A"), ("#358660", "#286C4E"), ("#3C9269", "#2E7553"), ("#459E72", "#35815B")]
    for (y0, hw, yt), (c, cd) in zip(TIERS, cols):
        right = _qline((0, yt), (hw * 0.28, (yt + y0) / 2 + 30), (hw, y0))
        bottom = []
        k = 5
        for i in range(k):
            a, b = hw - 2 * hw * i / k, hw - 2 * hw * (i + 1) / k
            bottom += _qline((a, y0), ((a + b) / 2, y0 + 42), (b, y0), 6)
        left = _qline((-hw, y0), (-hw * 0.28, (yt + y0) / 2 + 30), (0, yt))
        out += f'<path d="{_poly(right + bottom + left, bend)}" fill="{c}" stroke="#163A2C" stroke-width="7" stroke-linejoin="round"/>'
        shade = _qline((0, yt + 30), (hw * 0.3, (yt + y0) / 2 + 40), (hw - 24, y0 - 6)) + _qline((hw - 24, y0 - 6), (hw * 0.45, y0 + 4), (8, y0 + 2))
        out += f'<path d="{_poly(shade, bend)}" fill="{cd}" opacity="0.8"/>'
    for w, (p0, p1, p2) in enumerate(WIRES):
        pts = [bend_pt(x, y, bend) for x, y in _qline(p0, p1, p2, 9)]
        out += ('<polyline points="' + " ".join(f"{PX + x:.1f},{PY + y:.1f}" for x, y in pts) +
                '" fill="none" stroke="#173428" stroke-width="4"/>')
        for i, (x, y) in enumerate(pts[1:-1]):
            c = ("#FFE08A", "#FF9E8A", "#9FE3FF")[(i + w) % 3]
            tw = clamp(lights * (0.8 + 0.2 * math.sin(t * 3 + i * 2 + w)))
            out += glow(PX + x, PY + y + 8, 30, c, tw * 2.2, 4)
            out += ellipse(PX + x, PY + y + 8, 7, 9, c, 0.45 + 0.55 * tw, 'stroke="#4A3018" stroke-width="2"')
    for i, (x, y, c) in enumerate(BAUBLES[:n_baubles]):
        bx, by = bend_pt(x, y, bend)
        out += bauble(PX + bx, PY + by + 4, c)
    return out


def star_slot(t, bend=0.0, op=1.0):
    """Contorno tracejado a piscar no topo: o sítio da estrela."""
    x, y = top_pos(bend)
    y -= 34
    k = 0.5 + 0.5 * math.sin(t * 6)
    return (glow(x, y, 100 + 20 * k, "#FFE58A", op * (0.6 + k), 6) +
            f'<path d="{star_path(x, y, 58 + 5 * k)}" fill="none" stroke="#FFE58A" stroke-width="7" stroke-dasharray="14 11" '
            f'stroke-linejoin="round" opacity="{op:.2f}"/>')


# ---------- estrela do céu ----------
def sky_star(t, x, y, s=1.0, wink=0.0, halo=1.0):
    k = 1 + 0.07 * math.sin(t * 4)
    out = glow(x, y, 150 * s * k, "#FFF0A8", 1.4 * halo, 7)
    out += f'<path d="{star_path(x, y, 80 * s * k, 0.12, 0, 4)}" fill="#FFF6C8" opacity="0.9"/>'
    out += f'<path d="{star_path(x, y, 42 * s * k, 0.48)}" fill="#FFE46B" stroke="#FFF8D8" stroke-width="{5 * s:.1f}" stroke-linejoin="round"/>'
    if wink > 0.3:
        out += f'<path d="M{x - 16 * s} {y} q{8 * s} {-9 * s} {16 * s} 0 M{x + 4 * s} {y + 1} h{12 * s}" fill="none" stroke="#7A5A1A" stroke-width="{4 * s:.1f}" stroke-linecap="round"/>'
    return out


# ---------- caixote ----------
def crate(x, y, rot=0.0, s=1.0, sq=1.0):
    """Caixote de madeira com a base centrada em (x, y); 190 x 150."""
    o = 'stroke="#4A2A14" stroke-width="7" stroke-linejoin="round"'
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f},0,{-75 * s:.0f}) scale({s * (2 - sq):.3f},{s * sq:.3f})">'
            f'<rect x="-95" y="-150" width="190" height="150" rx="10" fill="#B9793F" {o}/>'
            f'<rect x="-95" y="-150" width="190" height="34" rx="8" fill="#D4924F" {o}/>'
            f'<rect x="-95" y="-34" width="190" height="34" rx="8" fill="#D4924F" {o}/>'
            '<path d="M-72 -112 L72 -38" stroke="#D4924F" stroke-width="24"/><path d="M-72 -112 L72 -38" stroke="#4A2A14" stroke-width="3" opacity="0.5"/>'
            '<g fill="#4A2A14"><circle cx="-76" cy="-133" r="5"/><circle cx="76" cy="-133" r="5"/><circle cx="-76" cy="-17" r="5"/><circle cx="76" cy="-17" r="5"/></g></g>')


# ---------- poça ----------
def puddle(t, x, y, star=1.0, broken=0.0, ripple=()):
    """Poça com o reflexo da estrela. broken 0..1 desfaz o reflexo; ripple = instantes das ondulações."""
    out = ellipse(x, y, 300, 72, "#17263F", 1.0)
    out += ellipse(x, y - 4, 280, 62, "#2C4576", 1.0)
    out += ellipse(x, y - 9, 240, 46, "#3E5C92", 0.8)
    out += f'<path d="M{x - 230} {y - 16} Q{x - 150} {y - 46} {x - 40} {y - 50}" fill="none" stroke="#B9D0F2" stroke-width="5" stroke-linecap="round" opacity="0.6"/>'
    out += ellipse(x + 170, y - 20, 26, 9, "#FFF3CF", 0.75)
    if star > 0:
        out += glow(x + 30, y - 4, 70, "#FFF0A8", 2.2 * star * (1 - broken), 6)
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = 78 if i % 2 == 0 else 36
            wob = 1 + broken * 0.5 * math.sin(t * 9 + i * 2.7)
            px = x + 30 + math.cos(a) * r * wob + broken * 70 * math.sin(i * 4.1 + t * 5)
            py = y - 6 + (math.sin(a) * r * wob) * 0.55 + broken * 14 * math.sin(i * 2.2 + t * 7) + 2 * math.sin(t * 2.5 + i)
            pts.append(f"{px:.1f} {py:.1f}")
        out += (f'<path d="M{" L".join(pts)}Z" fill="#FFE46B" opacity="{star * (0.95 - 0.55 * broken):.2f}" '
                'stroke="#FFF8D8" stroke-width="4" stroke-linejoin="round"/>')
    for t0 in ripple:
        for k in range(3):
            u = (t - t0 - k * 0.28) / 1.3
            if 0 < u < 1:
                out += (f'<ellipse cx="{x}" cy="{y - 4}" rx="{40 + 250 * u:.0f}" ry="{10 + 55 * u:.0f}" fill="none" stroke="#CFE0FF" '
                        f'stroke-width="{6 * (1 - u) + 1:.1f}" opacity="{0.8 * (1 - u):.2f}"/>')
    return out


def drops(x, y, u, n=26, spread=260, height=250, color="#A9C8F5"):
    if not 0 < u < 1:
        return ""
    out = ""
    for i in range(n):
        vx = math.sin(i * 12.9) * spread
        vy = height * (0.45 + 0.55 * abs(math.sin(i * 7.3)))
        px = x + vx * u
        py = y - vy * 4 * u * (1 - u) + 30 * u * u
        out += ellipse(px, py, 7 + i % 4, 9 + i % 5, color, 0.95 * (1 - u * u), 'stroke="#2C4576" stroke-width="2"')
    return out


# ---------- os presentes e a estrela imperfeita ----------
STAR_R = [156, 136, 146, 128, 140]     # cada ponta tem o seu tamanho
STAR_A = [-90, -16, 56, 126, 199]
STAR_KIND = ["ouro", "folha", "cachecol", "pena", "azul"]


def piece(i, x, y, rot=None, s=1.0):
    """Ponta i da estrela, com a origem no centro da estrela; rot = direção da ponta em graus."""
    a = STAR_A[i] if rot is None else rot
    R = STAR_R[i]
    d = f"M0 0 L40 -36 Q{R * 0.62:.0f} -18 {R:.0f} 0 Q{R * 0.62:.0f} 18 40 36 Z"
    kind = STAR_KIND[i]
    fill, line = {"ouro": ("#F6C343", "#9A6A12"), "folha": ("#7CC463", "#33571F"), "cachecol": ("#D8343A", "#7A1C22"),
                  "pena": ("#AEB6CD", "#4A5270"), "azul": ("#5AA9E6", "#275A86")}[kind]
    out = f'<g transform="translate({x:.1f},{y:.1f}) rotate({a:.1f}) scale({s})"><path d="{d}" fill="{fill}" stroke="{line}" stroke-width="6" stroke-linejoin="round"/>'
    if kind == "ouro":
        out += f'<path d="M36 -24 L58 -6 L50 10 L78 14 M62 -18 L82 -6 L104 -6" fill="none" stroke="#FFF0A8" stroke-width="5" stroke-linejoin="round"/>'
    elif kind == "folha":
        out += f'<path d="M6 0 L{R - 14} 0 M46 0 L64 -18 M68 0 L88 18 M94 0 L108 -11" fill="none" stroke="#E2F5B8" stroke-width="4" stroke-linecap="round"/>'
    elif kind == "cachecol":
        out += (f'<path d="M46 -28 L46 28 M70 -20 L70 20 M94 -13 L94 13" stroke="#F58A8E" stroke-width="7" stroke-linecap="round"/>'
                f'<path d="M136 -8 l14 -6 M140 0 l16 0 M136 8 l14 6" stroke="#B8262C" stroke-width="5" stroke-linecap="round"/>')
    elif kind == "pena":
        out += (f'<path d="M0 0 L{R - 8} 0" stroke="#F1F3FA" stroke-width="5" stroke-linecap="round"/>'
                '<path d="M40 0 l18 -22 M40 0 l18 22 M66 0 l18 -16 M66 0 l18 16 M92 0 l16 -9 M92 0 l16 9" stroke="#6F7898" stroke-width="4" stroke-linecap="round"/>')
    else:
        out += "".join(f'<circle cx="{cx}" cy="{cy}" r="6" fill="#FFF6EA"/>' for cx, cy in ((48, -14), (56, 14), (80, 0), (104, -4)))
    return out + "</g>"


def star_core(x, y, s=1.0, lit=0.0):
    out = f'<g transform="translate({x:.1f},{y:.1f}) scale({s})">'
    out += f'<circle r="38" fill="{"#FFF0A8" if lit > 0.5 else "#E8B968"}" stroke="#7A4A14" stroke-width="6"/>'
    out += '<circle r="26" fill="none" stroke="#FFF6EA" stroke-width="4" stroke-dasharray="9 8"/>'
    out += '<g fill="#7A4A14"><circle cx="-9" cy="-7" r="4.5"/><circle cx="9" cy="-7" r="4.5"/><circle cx="-9" cy="9" r="4.5"/><circle cx="9" cy="9" r="4.5"/></g>'
    out += '<path d="M-9 -7 L9 9 M9 -7 L-9 9" stroke="#D8343A" stroke-width="3.5"/>'
    return out + "</g>"


def handmade_star(t, x, y, s=1.0, rot=0.0, lit=0.0):
    out = ""
    if lit > 0:
        out += glow(x, y, 250 * s * (1 + 0.05 * math.sin(t * 3)), "#FFE58A", 1.9 * lit, 8)
        for i in range(10):
            a = math.radians(i * 36 + t * 14)
            out += (f'<path d="M{x + math.cos(a) * 135 * s:.0f} {y + math.sin(a) * 135 * s:.0f} L{x + math.cos(a) * 175 * s:.0f} '
                    f'{y + math.sin(a) * 175 * s:.0f}" stroke="#FFE9A0" stroke-width="{6 * s:.1f}" stroke-linecap="round" opacity="{0.6 * lit:.2f}"/>')
    out += f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">'
    out += "".join(piece(i, 0, 0) for i in range(5))
    out += star_core(0, 0, 1.0, lit)
    return out + "</g>"


def fairy_lights(t, x, y, k=1.0, spin=0.0):
    """Fio de luzes enrolado à volta do Mochi (k = quantas voltas aparecem)."""
    out = ""
    loops = [(-90, 205, 34, -7), (-160, 190, 34, 6), (-228, 168, 30, -4), (-300, 180, 26, 9)]
    for j, (dy, rx, ry, a) in enumerate(loops):
        if k * len(loops) <= j:
            break
        cy = y + dy
        ang = a + 6 * math.sin(spin + j)
        out += f'<ellipse cx="{x:.0f}" cy="{cy:.0f}" rx="{rx}" ry="{ry}" transform="rotate({ang:.1f},{x:.0f},{cy:.0f})" fill="none" stroke="#1E3A30" stroke-width="7" opacity="0.95"/>'
        for i in range(8):
            th = math.radians(i * 45 + j * 17 + spin * 40)
            lx, ly = math.cos(th) * rx, math.sin(th) * ry
            ar = math.radians(ang)
            bx = x + lx * math.cos(ar) - ly * math.sin(ar)
            by = cy + lx * math.sin(ar) + ly * math.cos(ar)
            if j == 2 and math.sin(th) > 0 and abs(math.cos(th)) < 0.75:
                continue                                   # não tapar os olhos
            c = ("#FFE08A", "#FF9E8A", "#9FE3FF")[(i + j) % 3]
            out += glow(bx, by, 30, c, 1.6 + math.sin(t * 6 + i + j), 4)
            out += ellipse(bx, by, 10, 12, c, 1.0, 'stroke="#4A3018" stroke-width="2.5"')
    return out
