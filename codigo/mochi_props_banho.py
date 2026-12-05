"""Adereços do Short 'banho': casa de banho rosa e menta, banheira com espuma, vapor, varão, chuveiro, banco e pato."""
import math
import random

OUT = "#4A2E22"
W, H = 1080, 1920
ROD_Y = 600                      # varão da cortina
RIM_Y = 1290                     # bordo da frente da banheira
STOOL_X, STOOL_Y = 880, 1330     # assento do banco
PIPE_X = 712
HEAD_X, HEAD_Y = 880, 640        # chuveiro
LEVER_Y = 1085


def _lin(i, a, b):
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient>')


def defs():
    return ("<defs>" + _lin("bhParede", "#FFD9E4", "#F7AFC6") + _lin("bhMenta", "#BDEBD9", "#8FD3BC")
            + _lin("bhChao", "#A6DCCB", "#6FB7A2") + _lin("bhBanheira", "#FFFFFF", "#E3D6E6")
            + _lin("bhAgua", "#A9E6EE", "#62BCD0") + _lin("bhMetal", "#F4F7FB", "#A9B6C9")
            + _lin("bhCortina", "#C8F0E0", "#84CDB6") + _lin("bhPato", "#FFE768", "#F5B829")
            + _lin("bhMadeira", "#E8B578", "#B97B45") + "</defs>")


def parede():
    out = f'<rect width="{W}" height="{H}" fill="url(#bhParede)"/>'
    for y in range(0, 1000, 135):
        out += f'<path d="M0 {y} L1080 {y}" stroke="#FFF0F4" stroke-width="6" opacity="0.8"/>'
    for x in range(0, 1081, 135):
        out += f'<path d="M{x} 0 L{x} 1000" stroke="#FFF0F4" stroke-width="6" opacity="0.8"/>'
    out += f'<rect x="-10" y="1000" width="1100" height="560" fill="url(#bhMenta)"/>'
    for i, y in enumerate(range(1030, 1560, 90)):
        out += f'<path d="M0 {y} L1080 {y}" stroke="#E4FAF1" stroke-width="5" opacity="0.8"/>'
        for x in range(-90 + 60 * (i % 2), 1100, 120):
            out += f'<path d="M{x} {y} L{x} {y + 90}" stroke="#E4FAF1" stroke-width="5" opacity="0.8"/>'
    out += f'<rect x="-10" y="978" width="1100" height="34" rx="12" fill="#F28FB0" stroke="{OUT}" stroke-width="6"/>'
    # chão axadrezado
    out += f'<rect x="-10" y="1550" width="1100" height="380" fill="url(#bhChao)" stroke="{OUT}" stroke-width="7"/>'
    ys = [1553, 1610, 1690, 1790, 1920]
    for r in range(4):
        for c in range(-6, 7):
            if (r + c) % 2:
                continue
            k0, k1 = 1 + (ys[r] - 1553) / 420, 1 + (ys[r + 1] - 1553) / 420
            out += (f'<polygon points="{540 + c * 140 * k0:.0f},{ys[r]} {540 + (c + 1) * 140 * k0:.0f},{ys[r]} '
                    f'{540 + (c + 1) * 140 * k1:.0f},{ys[r + 1]} {540 + c * 140 * k1:.0f},{ys[r + 1]}" fill="#FFE3EC" opacity="0.7"/>')
    return out


def varao(swing=0.0):
    out = (f'<path d="M-10 {ROD_Y} L660 {ROD_Y}" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
           f'<path d="M-10 {ROD_Y} L660 {ROD_Y}" stroke="url(#bhMetal)" stroke-width="16" stroke-linecap="round"/>'
           f'<path d="M-10 {ROD_Y - 3} L660 {ROD_Y - 3}" stroke="#FFFFFF" stroke-width="4"/>'
           f'<circle cx="665" cy="{ROD_Y}" r="22" fill="#D9E0EC" stroke="{OUT}" stroke-width="6"/>')
    s = swing
    out += (f'<path d="M-10 {ROD_Y + 8} L120 {ROD_Y + 8} Q{96 + s:.0f} 850 {135 + s:.0f} 1000 Q{120 + s:.0f} 1120 {150 + s * 1.4:.0f} 1215 '
            f'Q{80 + s:.0f} 1245 -10 1220 Z" fill="url(#bhCortina)" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M35 {ROD_Y + 20} Q{20 + s:.0f} 900 {45 + s:.0f} 1215 M82 {ROD_Y + 20} Q{62 + s:.0f} 880 {98 + s:.0f} 1215" '
            'fill="none" stroke="#6FB7A2" stroke-width="7" stroke-linecap="round"/>')
    for x in (15, 62, 108):
        out += f'<circle cx="{x}" cy="{ROD_Y}" r="17" fill="none" stroke="#E5739A" stroke-width="9"/>'
    return out


def _bolha(x, y, r, op=1.0):
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" stroke="#C9A9C4" stroke-width="3" opacity="{op:.2f}"/>'
            f'<ellipse cx="{x - r * .35:.1f}" cy="{y - r * .38:.1f}" rx="{r * .24:.1f}" ry="{r * .15:.1f}" fill="#CDEFF6" opacity="{op:.2f}"/>')


_rng = random.Random(5)
_FOAM_BACK = [(x + _rng.uniform(-12, 12), _rng.uniform(1160, 1200), _rng.uniform(24, 50), _rng.uniform(0, 6.28))
              for x in range(60, 700, 44)]
_FOAM_FRONT = [(x + _rng.uniform(-10, 10), _rng.uniform(1262, 1282), _rng.uniform(18, 36), _rng.uniform(0, 6.28))
               for x in range(45, 725, 46)]


def banheira_tras(t):
    out = f'<ellipse cx="370" cy="1215" rx="385" ry="105" fill="url(#bhBanheira)" stroke="{OUT}" stroke-width="8"/>'
    out += f'<ellipse cx="370" cy="1224" rx="352" ry="80" fill="url(#bhAgua)" stroke="{OUT}" stroke-width="5"/>'
    for x, y, r, ph in _FOAM_BACK:
        out += _bolha(x, y + 5 * math.sin(2 * math.pi * 3 * t / 10 + ph), r)
    return out


def banheira_frente(t):
    out = ""
    for x in (95, 640):
        out += f'<path d="M{x - 38} 1535 Q{x - 50} 1610 {x - 12} 1612 L{x + 30} 1612 Q{x + 50} 1585 {x + 36} 1535 Z" fill="#F2C14E" stroke="{OUT}" stroke-width="7"/>'
    out += (f'<path d="M-15 1230 Q370 1370 755 1230 Q760 1500 620 1555 Q370 1600 120 1555 Q-20 1500 -15 1230 Z" fill="url(#bhBanheira)" '
            f'stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>')
    out += f'<path d="M-15 1230 Q370 1370 755 1230" fill="none" stroke="{OUT}" stroke-width="44" stroke-linecap="round"/>'
    out += '<path d="M-15 1230 Q370 1370 755 1230" fill="none" stroke="#FFFFFF" stroke-width="30" stroke-linecap="round"/>'
    out += '<path d="M60 1390 Q70 1480 150 1515" fill="none" stroke="#FFFFFF" stroke-width="18" stroke-linecap="round"/>'
    for x, y, r in [(300, 1440, 15), (370, 1480, 10), (445, 1435, 15), (520, 1478, 10)]:
        out += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#F7AFC6"/>'
    # espuma a transbordar nas pontas
    for x, y, r in [(30, 1262, 38), (72, 1290, 30), (34, 1315, 22), (690, 1270, 34), (728, 1248, 28), (655, 1298, 22)]:
        out += _bolha(x, y + 3 * math.sin(2 * math.pi * 2 * t / 10 + x), r)
    return out


def rim_y(x):
    """Altura do bordo da frente da banheira em x (curva quadrática de -15 a 755)."""
    u = (x + 15) / 770
    return 1230 + 280 * u * (1 - u) - 8


def cano(lever):
    """Cano com alavanca (lever 0 fechada, 1 aberta) e chuveiro por cima do banco."""
    d = f"M{PIPE_X} 1260 L{PIPE_X} 640 Q{PIPE_X} 590 {PIPE_X + 55} 590 L{HEAD_X - 30} 590 Q{HEAD_X} 590 {HEAD_X} 625"
    out = (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="30" stroke-linecap="round"/>'
           f'<path d="{d}" fill="none" stroke="#C3CDDD" stroke-width="18" stroke-linecap="round"/>')
    out += (f'<path d="M{HEAD_X - 30} 612 L{HEAD_X + 30} 612 L{HEAD_X + 82} 672 Q{HEAD_X} 696 {HEAD_X - 82} 672 Z" fill="url(#bhMetal)" '
            f'stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>')
    for i in range(-3, 4):
        out += f'<circle cx="{HEAD_X + i * 20}" cy="{678 - abs(i) * 1.5:.0f}" r="4" fill="#5E6B82"/>'
    ang = -35 + 80 * lever
    out += (f'<g transform="translate({PIPE_X},{LEVER_Y}) rotate({ang:.1f})">'
            f'<path d="M0 0 L-62 0" stroke="{OUT}" stroke-width="28" stroke-linecap="round"/>'
            '<path d="M0 0 L-62 0" stroke="#E5739A" stroke-width="15" stroke-linecap="round"/>'
            f'<circle cx="-66" cy="0" r="20" fill="#F7AFC6" stroke="{OUT}" stroke-width="6"/></g>'
            f'<circle cx="{PIPE_X}" cy="{LEVER_Y}" r="28" fill="url(#bhMetal)" stroke="{OUT}" stroke-width="7"/>')
    return out


def banco():
    out = '<ellipse cx="880" cy="1640" rx="175" ry="30" fill="#2F6E60" opacity="0.18"/>'
    for a, b in ((815, 778), (945, 982)):
        out += (f'<path d="M{a} 1360 L{b} 1635" stroke="{OUT}" stroke-width="40" stroke-linecap="round"/>'
                f'<path d="M{a} 1360 L{b} 1635" stroke="#C98C55" stroke-width="26" stroke-linecap="round"/>')
    out += f'<path d="M800 1500 L960 1500" stroke="{OUT}" stroke-width="22"/><path d="M800 1500 L960 1500" stroke="#C98C55" stroke-width="11"/>'
    out += f'<rect x="740" y="{STOOL_Y - 8}" width="285" height="58" rx="27" fill="url(#bhMadeira)" stroke="{OUT}" stroke-width="8"/>'
    out += f'<path d="M770 {STOOL_Y + 7} L995 {STOOL_Y + 7}" stroke="#F6D2A2" stroke-width="7" stroke-linecap="round"/>'
    return out


def frascos():
    """Prateleira pequena com frascos, à direita."""
    out = f'<rect x="900" y="905" width="190" height="26" rx="10" fill="url(#bhMadeira)" stroke="{OUT}" stroke-width="6"/>'
    for x, h, c in ((925, 105, "#8FD3BC"), (987, 75, "#F6C343"), (1045, 125, "#C9A6E8")):
        out += (f'<rect x="{x}" y="{905 - h}" width="45" height="{h}" rx="15" fill="{c}" stroke="{OUT}" stroke-width="6"/>'
                f'<rect x="{x + 12}" y="{905 - h - 22}" width="21" height="24" rx="6" fill="#FFFFFF" stroke="{OUT}" stroke-width="5"/>')
    return out


def pato(x, y, rot=0.0, s=1.0, squash=0.0, olhar=-1):
    """Pato de borracha; (x, y) é a base. olhar=-1 virado para a esquerda, 1 para a direita."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({-olhar * s * (1 + .18 * squash):.3f},{s * (1 - .22 * squash):.3f})">'
            f'<path d="M-62 -48 Q-86 -92 -52 -78 Q-30 -66 -8 -70 Q-20 -112 20 -130 Q62 -142 68 -100 Q70 -78 52 -66 Q86 -40 54 -12 Q20 8 -28 -2 Q-62 -12 -62 -48 Z" '
            f'fill="url(#bhPato)" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M62 -104 Q100 -108 102 -92 Q86 -78 62 -86 Z" fill="#F2833A" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
            '<circle cx="38" cy="-105" r="9" fill="#2B2B2B"/><circle cx="41" cy="-108" r="3" fill="#fff"/>'
            f'<path d="M24 -122 L50 -118" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M-38 -45 Q-10 -18 24 -42" fill="none" stroke="#D89516" stroke-width="7" stroke-linecap="round"/></g>')


def vapor(t, total, frente):
    """Nuvens de vapor a subir, em ciclo exato."""
    r = random.Random(21 if frente else 33)
    out = ""
    for _ in range(7 if frente else 15):
        x, y0, rad, ph = r.uniform(-40, 1100), r.random(), r.uniform(55, 105), r.uniform(0, 6.28)
        u = (y0 + t / total) % 1
        y = 1560 - 1300 * u
        xx = x + 45 * math.sin(2 * math.pi * t / total + ph)
        op = math.sin(math.pi * u) * (0.06 if frente else 0.12)
        for k in (1.0, 0.75, 0.5):
            out += (f'<ellipse cx="{xx:.0f}" cy="{y:.0f}" rx="{rad * k * 1.35:.0f}" ry="{rad * k:.0f}" fill="#FFFFFF" opacity="{op:.3f}"/>'
                    f'<circle cx="{xx + rad * .8:.0f}" cy="{y - rad * .35:.0f}" r="{rad * k * .7:.0f}" fill="#FFFFFF" opacity="{op:.3f}"/>')
    return out


def bolhas_ar(t, total):
    r = random.Random(8)
    out = ""
    for _ in range(11):
        x, y0, rad, ph = r.uniform(40, 700), r.random(), r.uniform(9, 22), r.uniform(0, 6.28)
        u = (y0 + 2 * t / total) % 1
        out += _bolha(x + 22 * math.sin(2 * math.pi * 3 * t / total + ph), 1180 - 560 * u, rad, 0.8 * math.sin(math.pi * u))
    return out


def chuva(t, forca, y1=1330):
    """Jato do chuveiro (forca de 0 a 1)."""
    if forca <= 0.01:
        return ""
    r = random.Random(3)
    out = (f'<path d="M{HEAD_X - 70} 686 L{HEAD_X + 70} 686 L{HEAD_X + 150} {y1} L{HEAD_X - 150} {y1} Z" fill="#9FDCF2" opacity="{0.22 * forca:.2f}"/>')
    for i in range(70):
        k = r.uniform(-1, 1)
        u = (r.random() + t * r.uniform(2.2, 2.9)) % 1
        y = 690 + (y1 - 700) * u
        x = HEAD_X + k * (65 + 80 * u)
        out += (f'<path d="M{x:.0f} {y:.0f} L{x + k * 5:.0f} {y + 42:.0f}" stroke="{"#4FAFDB" if i % 2 else "#FFFFFF"}" stroke-width="8" '
                f'stroke-linecap="round" opacity="{0.9 * forca:.2f}"/>')
    return out


def salpicos(u, x, y, seed=3, n=18, power=1.0, todos=False):
    """Gotas a saltar de (x, y); u de 0 a 1."""
    if u <= 0 or u >= 1:
        return ""
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        ang = r.uniform(0, 2 * math.pi) if todos else r.uniform(math.pi * 1.05, math.pi * 1.95)
        sp = r.uniform(110, 300) * power
        xx = x + math.cos(ang) * sp * (0.35 + u if todos else u)
        yy = y + math.sin(ang) * sp * (0.35 + u if todos else u) + 260 * u * u * power
        out += (f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{r.uniform(8, 17) * (1 - 0.45 * u):.1f}" fill="#8FD6EF" '
                f'stroke="#2F7FA8" stroke-width="3" opacity="{1 - u * u:.2f}"/>')
    return out


def molhado(t, k):
    """Gotas, pingos e espuma na cabeça, no espaço do desenho do Mochi (380x400)."""
    if k <= 0.01:
        return ""
    out = ""
    for i, (x, y) in enumerate([(112, 135), (160, 112), (222, 108), (270, 140), (105, 232), (272, 236), (150, 300), (232, 295), (190, 250), (298, 300)]):
        u = (t * 2.4 + i * 0.37) % 1
        yy = y + 40 * u
        out += (f'<path d="M{x} {yy - 13:.0f} Q{x + 10} {yy + 2:.0f} {x} {yy + 6:.0f} Q{x - 10} {yy + 2:.0f} {x} {yy - 13:.0f} Z" '
                f'fill="#8FD6EF" stroke="#2F7FA8" stroke-width="2.5" opacity="{k * (1 - 0.6 * u):.2f}"/>')
    for x, y, r in [(160, 92, 20), (190, 80, 26), (220, 92, 19), (203, 62, 14)]:
        out += _bolha(x, y, r, k)
    return out


def brilhos(op, t):
    if op <= 0.01:
        return ""
    out = ""
    for i, (x, y, r) in enumerate([(675, 900, 36), (1035, 1090, 30), (730, 1190, 24), (1000, 840, 22)]):
        rr = r * (0.75 + 0.25 * math.sin(t * 11 + i * 2))
        out += (f'<path d="M{x} {y - rr:.0f} Q{x + 6} {y - 6} {x + rr:.0f} {y} Q{x + 6} {y + 6} {x} {y + rr:.0f} Q{x - 6} {y + 6} {x - rr:.0f} {y} '
                f'Q{x - 6} {y - 6} {x} {y - rr:.0f} Z" fill="#FFF3A8" stroke="{OUT}" stroke-width="4" stroke-linejoin="round" opacity="{op:.2f}"/>')
    return out
