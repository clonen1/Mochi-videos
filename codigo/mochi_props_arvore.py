"""Adereços do Short 'arvore': sala de manhã com janela grande, árvore de Natal com luzes, mesinha da planta."""
import math

from mochi_props_planta import _leaf, planta

OUT = "#4A2A18"
W, H = 1080, 1920
TREE_X, TREE_BASE = 700, 1500
APEX = (700, 872)
HOOK = (592, 1335)            # gancho da bola que o Mochi quer
BALL_R = 58
TABLE_X, TABLE_Y = 165, 1085
TOTAL = 10.0

# (topo, base, meia largura) de cima para baixo
TIERS = [(885, 1075, 152), (975, 1215, 222), (1095, 1365, 292), (1225, 1505, 352)]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def _lin(i, a, b, x2=0, y2=1):
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient>')


def _rad(i, a, b, cx=0.35, cy=0.3):
    return (f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="0.85"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></radialGradient>')


def defs():
    return ("<defs>" + _lin("xParede", "#F9E3C4", "#EFC9A0") + _lin("xCeu", "#9CCBF0", "#FFF1D6")
            + _lin("xChao", "#C98F5E", "#A96F45") + _lin("xPinho", "#4FA66B", "#1F6647")
            + _lin("xCortina", "#D9575A", "#A8323E", 1, 0) + _lin("xOuro", "#FFF0A8", "#E9A91F")
            + _rad("xVerm", "#FF8A80", "#B8242C") + _rad("xAzul", "#9AD4FF", "#2F6FB5")
            + _rad("xDour", "#FFF2AE", "#D99A17") + _rad("xRosa", "#FFC4D6", "#D4587F")
            + '<radialGradient id="xLuz"><stop offset="0" stop-color="#FFF3B8" stop-opacity="0.85"/>'
              '<stop offset="1" stop-color="#FFF3B8" stop-opacity="0"/></radialGradient>'
            + "</defs>")


def sala(t):
    out = f'<rect width="{W}" height="{H}" fill="url(#xParede)"/>'
    for x in range(20, W, 110):
        out += f'<rect x="{x}" y="0" width="34" height="1470" fill="#FFF2DC" opacity="0.30"/>'
    # janela grande
    out += (f'<rect x="70" y="560" width="600" height="640" rx="26" fill="#FFF9EF" stroke="{OUT}" stroke-width="8"/>'
            f'<rect x="100" y="590" width="540" height="580" rx="10" fill="url(#xCeu)" stroke="{OUT}" stroke-width="6"/>')
    for x, y, r in [(480, 720, 125), (480, 720, 80)]:
        out += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#xLuz)"/>'
    out += '<circle cx="480" cy="720" r="46" fill="#FFF6BE"/>'
    dx = 9 * math.sin(2 * math.pi * t / TOTAL)
    for x, y, s in [(200, 700, 1.0), (340, 830, 0.7)]:
        out += (f'<g transform="translate({x + dx * s:.1f},{y}) scale({s})" fill="#FFFFFF" opacity="0.9"><ellipse cx="0" cy="0" rx="70" ry="26"/>'
                '<circle cx="-18" cy="-18" r="30"/><circle cx="24" cy="-12" r="24"/></g>')
    out += ('<path d="M103 1010 Q200 920 310 990 Q420 900 530 975 Q600 940 637 965 L637 1167 L103 1167 Z" fill="#A8D39A"/>'
            '<path d="M103 1090 Q230 1020 380 1085 Q520 1035 637 1075 L637 1167 L103 1167 Z" fill="#79B87D"/>'
            f'<path d="M370 590 L370 1170 M100 880 L640 880" stroke="#FFF9EF" stroke-width="18"/>'
            f'<path d="M370 590 L370 1170 M100 880 L640 880" stroke="{OUT}" stroke-width="3" opacity="0.5"/>'
            f'<rect x="48" y="1188" width="644" height="34" rx="12" fill="#FFF9EF" stroke="{OUT}" stroke-width="7"/>')
    # varão e cortinas
    out += f'<rect x="20" y="528" width="720" height="20" rx="10" fill="url(#xOuro)" stroke="{OUT}" stroke-width="5"/>'
    for x0, sg in [(34, 1), (722, -1)]:
        out += (f'<path d="M{x0} 545 L{x0 + sg * 108} 545 C{x0 + sg * 96} 760 {x0 + sg * 40} 880 {x0 + sg * 34} 960 '
                f'C{x0 + sg * 60} 1080 {x0 + sg * 70} 1200 {x0 + sg * 66} 1300 L{x0} 1300 Z" fill="url(#xCortina)" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
                f'<path d="M{x0 + sg * 34} 560 Q{x0 + sg * 40} 800 {x0 + sg * 12} 930" fill="none" stroke="#8E2632" stroke-width="7" stroke-linecap="round" opacity="0.6"/>'
                f'<ellipse cx="{x0 + sg * 22}" cy="962" rx="34" ry="14" fill="url(#xOuro)" stroke="{OUT}" stroke-width="5"/>')
    # meias penduradas à direita
    out += f'<rect x="850" y="580" width="220" height="22" rx="9" fill="#B8784A" stroke="{OUT}" stroke-width="5"/>'
    for x, c, f in [(880, "#C93B42", 0.0), (975, "#3F8F62", 1.7)]:
        a = 3 * math.sin(2 * math.pi * 2 * t / TOTAL + f)
        out += (f'<g transform="translate({x + 30},600) rotate({a:.2f})"><path d="M-30 14 L28 14 L28 100 Q70 112 64 138 Q56 164 14 156 Q-30 146 -30 108 Z" '
                f'fill="{c}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/><rect x="-36" y="2" width="70" height="30" rx="10" fill="#FFF6EA" stroke="{OUT}" stroke-width="5"/></g>')
    # rodapé, chão e tapete
    out += (f'<rect x="-10" y="1440" width="1100" height="42" fill="#FFF4E2" stroke="{OUT}" stroke-width="6"/>'
            f'<rect x="-10" y="1480" width="1100" height="450" fill="url(#xChao)" stroke="{OUT}" stroke-width="6"/>')
    for y in (1540, 1640, 1760, 1880):
        out += f'<path d="M0 {y} L{W} {y}" stroke="#8C5732" stroke-width="4" opacity="0.6"/>'
    out += '<path d="M230 1482 L190 1540 M760 1540 L780 1640 M180 1640 L130 1760 M900 1760 L930 1880" stroke="#8C5732" stroke-width="4" opacity="0.6"/>'
    out += (f'<ellipse cx="510" cy="1660" rx="520" ry="145" fill="#B93A43" stroke="{OUT}" stroke-width="7"/>'
            '<ellipse cx="510" cy="1660" rx="470" ry="122" fill="none" stroke="#FBE3B8" stroke-width="14"/>'
            '<ellipse cx="510" cy="1660" rx="400" ry="96" fill="none" stroke="#E58A74" stroke-width="9"/>')
    # faixa de sol no chão
    out += '<path d="M150 1482 L520 1482 L720 1900 L170 1900 Z" fill="#FFF3C4" opacity="0.14"/>'
    return out


def mesa():
    x, y = TABLE_X, TABLE_Y
    out = ""
    for dx, ex in [(-72, -96), (72, 96)]:
        out += (f'<path d="M{x + dx} {y + 20} L{x + ex} 1525" stroke="{OUT}" stroke-width="30" stroke-linecap="round"/>'
                f'<path d="M{x + dx} {y + 20} L{x + ex} 1525" stroke="#B8784A" stroke-width="17" stroke-linecap="round"/>')
    out += (f'<rect x="{x - 130}" y="{y - 4}" width="260" height="36" rx="14" fill="#C98B57" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M{x - 112} {y + 8} L{x + 60} {y + 8}" stroke="#E9B786" stroke-width="7" stroke-linecap="round"/>')
    return out


def planta_vigia(tp, t, olho=0.0, tremor=0.0, cansada=0.0, s=0.92):
    """A planta na mesinha; `olho` 0..1 estica as folhas na direção do Mochi (apontam)."""
    body = planta(tp, atencao=olho * 0.5, tremor=tremor, descanso=cansada * 0.55, folha_nova=1, flor=1, uid="vig")
    k = clamp(olho)
    if k > 0.02:
        for y0, ang, ln, wd, ph in [(-262, 48, 262, 46, 0.0), (-205, 70, 215, 40, 1.3), (-335, 30, 215, 38, 2.6)]:
            a = ang + 2.5 * math.sin(t * 30 + ph) * (1 if k < 0.99 else 0.4)
            body += _leaf("vig", 0, y0, -30 + (a + 30) * k, ln * (0.45 + 0.55 * k), wd, 0.0, petiole=40 * k + 14)
    # enfeite pendurado e laço no vaso
    a = 8 * math.sin(tp * 2.6) + 14 * tremor * math.sin(t * 27)
    body += (f'<g transform="translate(-96,-292) rotate({a:.1f})"><path d="M0 0 L0 36" stroke="#8A5A1E" stroke-width="4"/>'
             f'<rect x="-9" y="30" width="18" height="14" rx="4" fill="url(#xOuro)" stroke="{OUT}" stroke-width="4"/>'
             f'<circle cx="0" cy="68" r="28" fill="url(#xAzul)" stroke="{OUT}" stroke-width="5"/>'
             '<circle cx="-9" cy="59" r="7" fill="#FFFFFF" opacity="0.85"/></g>')
    body += (f'<g transform="translate(0,-140)" stroke="{OUT}" stroke-width="5" stroke-linejoin="round" fill="url(#xVerm)">'
             '<path d="M0 0 L-44 -20 L-40 22 Z"/><path d="M0 0 L44 -20 L40 22 Z"/><circle r="12"/></g>')
    return f'<g transform="translate({TABLE_X},{TABLE_Y}) scale({s})">{body}</g>'


def bola(x, y, grad="xVerm", r=BALL_R, rot=0.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f})">'
            f'<rect x="{-r * .28:.1f}" y="{-r - 13:.1f}" width="{r * .56:.1f}" height="17" rx="5" fill="url(#xOuro)" stroke="{OUT}" stroke-width="4"/>'
            f'<circle r="{r}" fill="url(#{grad})" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M{-r * .86:.1f} {r * .12:.1f} Q0 {r * .5:.1f} {r * .86:.1f} {r * .12:.1f}" fill="none" stroke="#FFF2C4" stroke-width="{r * .16:.1f}" opacity="0.9"/>'
            f'<ellipse cx="{-r * .36:.1f}" cy="{-r * .4:.1f}" rx="{r * .2:.1f}" ry="{r * .14:.1f}" fill="#FFFFFF" opacity="0.85"/></g>')


def estrela(x, y, r=62, rot=0.0, glow=1.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.5
        pts.append(f"{math.cos(a) * rr:.1f},{math.sin(a) * rr:.1f}")
    return (f'<g transform="translate({x:.1f},{y:.1f})"><circle r="{r * 1.9:.0f}" fill="url(#xLuz)" opacity="{glow:.2f}"/>'
            f'<polygon transform="rotate({rot:.1f})" points="{" ".join(pts)}" fill="url(#xOuro)" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<circle cx="{-r * .14:.1f}" cy="{-r * .2:.1f}" r="{r * .11:.1f}" fill="#FFFFFF" opacity="0.9"/></g>')


def _tier_path(top, bot, hw, cx):
    n = 6
    d = f"M{cx} {top} C{cx + hw * .25:.0f} {top + (bot - top) * .45:.0f} {cx + hw * .6:.0f} {bot - (bot - top) * .25:.0f} {cx + hw} {bot - 14}"
    step = 2 * hw / n
    for i in range(n):
        x1 = cx + hw - step * (i + 1)
        mid = cx + hw - step * (i + .5)
        y1 = bot - 14 if i == n - 1 else bot - 26
        d += f" Q{mid:.0f} {bot + 36} {x1:.0f} {y1}"
    d += f" C{cx - hw * .6:.0f} {bot - (bot - top) * .25:.0f} {cx - hw * .25:.0f} {top + (bot - top) * .45:.0f} {cx} {top}Z"
    return d


def presentes():
    out = ""
    for x, y, w, h, c, f in [(850, 1470, 150, 112, "#3F7FC4", "#FFE08A"), (975, 1520, 105, 88, "#D8444C", "#FFF6EA"),
                             (452, 1462, 112, 76, "#8C62B5", "#FFE08A")]:
        out += (f'<ellipse cx="{x}" cy="{y + h}" rx="{w * .62}" ry="12" fill="#2A160A" opacity="0.22"/>'
                f'<rect x="{x - w / 2}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}" stroke="{OUT}" stroke-width="6"/>'
                f'<rect x="{x - 12}" y="{y}" width="24" height="{h}" fill="{f}"/>'
                f'<g stroke="{OUT}" stroke-width="5" fill="{f}" stroke-linejoin="round"><path d="M{x} {y} q-52 -40 -34 -4 Z"/>'
                f'<path d="M{x} {y} q52 -40 34 -4 Z"/></g>')
    return out


def arvore(t, shake=0.0, luz_extra=0.0):
    """Árvore toda menos a bola do gancho e a estrela. `shake` 0..1 abana."""
    out = (f'<ellipse cx="{TREE_X}" cy="1578" rx="250" ry="30" fill="#2A160A" opacity="0.22"/>'
           f'<rect x="{TREE_X - 34}" y="1470" width="68" height="60" fill="#7A4A28" stroke="{OUT}" stroke-width="6"/>'
           f'<path d="M{TREE_X - 105} 1515 L{TREE_X + 105} 1515 L{TREE_X + 82} 1575 Q{TREE_X} 1592 {TREE_X - 82} 1575 Z" fill="url(#xVerm)" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
           f'<rect x="{TREE_X - 118}" y="1502" width="236" height="26" rx="10" fill="url(#xOuro)" stroke="{OUT}" stroke-width="5"/>')
    grads = ["xDour", "xAzul", "xRosa", "xVerm"]
    decor = {
        3: [(-20, 1447, 1), (165, 1418, 2), (255, 1462, 0)],
        2: [(12, 1262, 2), (95, 1308, 0), (200, 1328, 1)],
        1: [(-105, 1165, 1), (55, 1140, 3), (135, 1185, 0)],
        0: [(-55, 1030, 0), (62, 1040, 2)],
    }
    luzes = ["#FFE27A", "#FF7F8E", "#8FD8FF", "#FFF4C9"]
    for i in (3, 2, 1, 0):
        top, bot, hw = TIERS[i]
        amp = shake * (30 - 4 * i)
        ox = amp * math.sin(t * 27 + i * 1.9)
        rot = shake * 4.5 * math.sin(t * 23 + i * 2.4)
        g = f'<g transform="translate({ox:.1f},0) rotate({rot:.2f} {TREE_X} {bot})">'
        d = _tier_path(top, bot, hw, TREE_X)
        g += f'<path d="{d}" fill="url(#xPinho)" stroke="#123F2C" stroke-width="7" stroke-linejoin="round"/>'
        for j in range(-2, 3):
            px = TREE_X + j * hw * .33
            g += (f'<path d="M{px - 14:.0f} {bot - 42 - 10 * (j % 2)} l14 20 l14 -20" fill="none" stroke="#7CC58A" stroke-width="6" '
                  'stroke-linecap="round" stroke-linejoin="round" opacity="0.75"/>')
        # fio de luzes
        y0 = bot - (bot - top) * .38
        a, b = (TREE_X - hw * .62, y0 - 6), (TREE_X + hw * .66, y0 + 26)
        c = (TREE_X, y0 + 75)
        g += f'<path d="M{a[0]:.0f} {a[1]:.0f} Q{c[0]} {c[1]:.0f} {b[0]:.0f} {b[1]:.0f}" fill="none" stroke="#123F2C" stroke-width="5"/>'
        for k in range(3 + (3 - abs(i - 3)) + 1):
            u = (k + .5) / (4 + (3 - abs(i - 3)))
            lx = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0]
            ly = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1] + 9
            on = 0.55 + 0.45 * math.sin(2 * math.pi * 8 * t / TOTAL + k * 2.1 + i)
            on = clamp(on + luz_extra)
            col = luzes[(k + i) % 4]
            g += (f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="{28 + 8 * on:.0f}" fill="{col}" opacity="{0.28 * on:.2f}"/>'
                  f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="11" fill="{col}" stroke="#123F2C" stroke-width="3"/>'
                  f'<circle cx="{lx - 3:.0f}" cy="{ly - 3:.0f}" r="3.5" fill="#FFFFFF" opacity="{on:.2f}"/>')
        for dx, y, gi in decor[i]:
            sw = 9 * math.sin(2 * math.pi * 3 * t / TOTAL + dx) * 0.4 + shake * 26 * math.sin(t * 31 + dx)
            g += (f'<path d="M{TREE_X + dx} {y - 58} L{TREE_X + dx + sw:.1f} {y - 30}" stroke="#D9B45A" stroke-width="4"/>'
                  + bola(TREE_X + dx + sw, y, grads[gi], 29))
        out += g + "</g>"
    return out


def agulhas(u, x, y, seed=0, n=26):
    """Agulhas de pinheiro e brilhos que saltam (u 0..1)."""
    if not 0 <= u <= 1:
        return ""
    out = ""
    for i in range(n):
        a = (i * 2.399 + seed) % (2 * math.pi)
        v = 180 + (i * 67 + seed * 13) % 240
        px = x + math.cos(a) * v * u * 1.2
        py = y + math.sin(a) * v * u + 420 * u * u
        col = ("#2F8156", "#2F8156", "#4FA66B", "#F6C343")[i % 4]
        out += (f'<path d="M{px:.0f} {py:.0f} l{18 * math.cos(a + u * 7):.0f} {18 * math.sin(a + u * 7):.0f}" stroke="{col}" '
                f'stroke-width="9" stroke-linecap="round" opacity="{1 - u ** 3:.2f}"/>')
    return out


def pata(sx, sy, px, py, lift=60):
    """Braço esticado do Mochi, do ombro (sx, sy) até à pata (px, py), no traço do desenho dele."""
    mx, my = (sx + px) / 2, min(sy, py) + (abs(sy - py) / 2) + lift
    d = f"M{sx:.1f} {sy:.1f} Q{mx:.1f} {my:.1f} {px:.1f} {py:.1f}"
    ang = math.degrees(math.atan2(py - my, px - mx))
    return (f'<path d="{d}" fill="none" stroke="#8A4A1E" stroke-width="72" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#F2A14A" stroke-width="58" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#E08A34" stroke-width="58" stroke-dasharray="12 52" stroke-dashoffset="-48" opacity="0.8"/>'
            f'<g transform="translate({px:.1f},{py:.1f}) rotate({ang:.1f})">'
            '<ellipse cx="6" cy="0" rx="47" ry="40" fill="#FFF6EA" stroke="#8A4A1E" stroke-width="10"/>'
            '<path d="M32 -16 L49 -13 M36 3 L52 4 M31 21 L47 20" stroke="#C9A173" stroke-width="5" stroke-linecap="round"/></g>')


def nota(x, y, s, op, col="#8A4A1E"):
    if op <= 0.01:
        return ""
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})" opacity="{op:.2f}" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round">'
            f'<path d="M14 14 L14 -44 Q34 -40 40 -22 Q28 -30 24 -28 L24 14 Z" fill="{col}"/><ellipse cx="6" cy="16" rx="19" ry="14" fill="{col}"/></g>'
            f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.2f})" opacity="{op:.2f}" fill="{col}"><rect x="14" y="-42" width="10" height="56"/>'
            '<ellipse cx="6" cy="16" rx="19" ry="14"/></g>')


def brilho(x, y, r, op):
    if op <= 0.01:
        return ""
    return (f'<path transform="translate({x:.0f},{y:.0f})" d="M0 {-r} Q{r * .18:.0f} {-r * .18:.0f} {r} 0 Q{r * .18:.0f} {r * .18:.0f} 0 {r} '
            f'Q{-r * .18:.0f} {r * .18:.0f} {-r} 0 Q{-r * .18:.0f} {-r * .18:.0f} 0 {-r}Z" fill="#FFF7C2" stroke="#D99A17" stroke-width="4" opacity="{op:.2f}"/>')


def ramos(x, y, t):
    """Tufo de ramos à frente da base do Mochi quando está no topo, com um fio de luzes."""
    d = (f"M{x - 150} {y - 22} Q{x - 118} {y - 50} {x - 90} {y - 28} Q{x - 60} {y - 62} {x - 30} {y - 34} Q{x} {y - 58} {x + 30} {y - 34} "
         f"Q{x + 60} {y - 62} {x + 90} {y - 28} Q{x + 118} {y - 50} {x + 150} {y - 22} Q{x + 122} {y + 34} {x + 90} {y + 14} "
         f"Q{x + 60} {y + 52} {x + 30} {y + 24} Q{x} {y + 56} {x - 30} {y + 24} Q{x - 60} {y + 52} {x - 90} {y + 14} Q{x - 122} {y + 34} {x - 150} {y - 22}Z")
    out = f'<path d="{d}" fill="url(#xPinho)" stroke="#123F2C" stroke-width="7" stroke-linejoin="round"/>'
    out += f'<path d="M{x - 60} {y - 16} l14 20 l14 -20 M{x + 30} {y - 10} l14 20 l14 -20" fill="none" stroke="#7CC58A" stroke-width="6" stroke-linecap="round"/>'
    return out


def fio_no_gato(x, y, t):
    """Fio de luzes enrolado na barriga do Mochi-enfeite; (x, y) = centro do peito."""
    out = f'<path d="M{x - 118} {y - 16} Q{x} {y + 82} {x + 122} {y - 34}" fill="none" stroke="#123F2C" stroke-width="7" stroke-linecap="round"/>'
    for k, col in enumerate(["#FFE27A", "#8FD8FF", "#FF7F8E", "#FFE27A", "#8FD8FF"]):
        u = (k + .5) / 5
        lx = (1 - u) ** 2 * (x - 118) + 2 * u * (1 - u) * x + u * u * (x + 122)
        ly = (1 - u) ** 2 * (y - 16) + 2 * u * (1 - u) * (y + 82) + u * u * (y - 34) + 11
        on = 0.6 + 0.4 * math.sin(2 * math.pi * 14 * t / TOTAL + k * 2)
        out += (f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="{26 + 8 * on:.0f}" fill="{col}" opacity="{0.35 * on:.2f}"/>'
                f'<circle cx="{lx:.0f}" cy="{ly:.0f}" r="14" fill="{col}" stroke="#123F2C" stroke-width="4"/>')
    return out
