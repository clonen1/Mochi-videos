"""Cenário e objetos do Short 'espelho': quarto lilás ao fim do dia, espelho de pé, luzinhas, pelo eriçado, patinha e corações."""
import math

WOOD_O = "#8A4A1E"
GX0, GX1, GTOP, GBOT = 546, 1048, 735, 1566        # vidro do espelho
GCX, GR = (GX0 + GX1) / 2, (GX1 - GX0) / 2
TAU = 2 * math.pi


def arch(x0, x1, top, bot, r_corner=30):
    """Contorno em arco (topo redondo, base de cantos suaves)."""
    r = (x1 - x0) / 2
    ry = r * 0.72
    return (f"M{x0} {bot - r_corner} L{x0} {top + ry} A{r} {ry} 0 0 1 {x1} {top + ry} L{x1} {bot - r_corner} "
            f"Q{x1} {bot} {x1 - r_corner} {bot} L{x0 + r_corner} {bot} Q{x0} {bot} {x0} {bot - r_corner} Z")


def defs():
    return ('<defs>'
            '<linearGradient id="wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8E73B8"/>'
            '<stop offset="0.55" stop-color="#B79BD6"/><stop offset="1" stop-color="#D9BFE4"/></linearGradient>'
            '<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9B6A6E"/>'
            '<stop offset="1" stop-color="#C89283"/></linearGradient>'
            '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E5AA8"/>'
            '<stop offset="0.5" stop-color="#E88FA8"/><stop offset="1" stop-color="#FFC978"/></linearGradient>'
            '<linearGradient id="glass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9BCEB"/>'
            '<stop offset="0.6" stop-color="#E6DAF4"/><stop offset="1" stop-color="#EFDFF0"/></linearGradient>'
            '<linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE9B5"/>'
            '<stop offset="0.45" stop-color="#E6B45C"/><stop offset="1" stop-color="#B97E36"/></linearGradient>'
            f'<clipPath id="vidro"><path d="{arch(GX0, GX1, GTOP, GBOT)}"/></clipPath>'
            '</defs>')


def glow(x, y, r, color, op):
    return "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r * k:.0f}" fill="{color}" opacity="{op * o:.3f}"/>'
                   for k, o in ((1.0, 0.3), (0.72, 0.4), (0.48, 0.5), (0.28, 0.7)))


def fairy_lights(t, y0=565, sag=70, x0=-20, x1=1100, n=14, waves=2):
    """Fio de luzinhas em festões; o piscar fecha o ciclo em 10 s."""
    def yy(x):
        u = (x - x0) / (x1 - x0) * waves
        return y0 + sag * math.sin(math.pi * (u % 1))
    pts = " ".join(f"{x0 + (x1 - x0) * i / 80:.0f},{yy(x0 + (x1 - x0) * i / 80):.0f}" for i in range(81))
    out = f'<polyline points="{pts}" fill="none" stroke="#4E3A66" stroke-width="4"/>'
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        y = yy(x) + 20
        k = 0.75 + 0.25 * math.sin(TAU * t * (3 + i % 3) / 10 + i * 1.7)
        out += glow(x, y, 46, "#FFD98A", 0.55 * k)
        out += (f'<rect x="{x - 6:.0f}" y="{y - 22:.0f}" width="12" height="10" rx="3" fill="#4E3A66"/>'
                f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="11" ry="15" fill="#FFF0BC" opacity="{0.75 + 0.25 * k:.2f}"/>')
    return out


def star(x, y, r, op, color="#FFF3C4"):
    if op <= 0.01:
        return ""
    return (f'<path d="M{x} {y - r} Q{x} {y} {x + r} {y} Q{x} {y} {x} {y + r} Q{x} {y} {x - r} {y} Q{x} {y} {x} {y - r} Z" '
            f'fill="{color}" opacity="{op:.2f}"/>')


def window(t):
    x, y, w, h = 80, 690, 350, 430
    r = w / 2
    path = f"M{x} {y + h} L{x} {y + r} A{r} {r} 0 0 1 {x + w} {y + r} L{x + w} {y + h} Z"
    out = f'<path d="{path}" fill="url(#sky)"/>'
    out += glow(x + 245, y + 300, 95, "#FFE3A0", 0.9) + f'<circle cx="{x + 245}" cy="{y + 300}" r="38" fill="#FFF1C4"/>'
    # telhados e nuvens
    out += (f'<path d="M{x} {y + h} L{x} {y + 350} L{x + 60} {y + 305} L{x + 120} {y + 355} L{x + 120} {y + 335} L{x + 195} {y + 335} '
            f'L{x + 195} {y + 375} L{x + 275} {y + 325} L{x + w} {y + 372} L{x + w} {y + h} Z" fill="#6B4D86"/>')
    for cx, cy, s in ((x + 90, y + 185, 1.0), (x + 250, y + 120, 0.7)):
        out += (f'<g fill="#FFD3CE" opacity="0.75"><ellipse cx="{cx}" cy="{cy}" rx="{55 * s}" ry="{17 * s}"/>'
                f'<ellipse cx="{cx + 12 * s}" cy="{cy - 13 * s}" rx="{28 * s}" ry="{17 * s}"/></g>')
    for i, (sx, sy) in enumerate(((x + 130, y + 75), (x + 215, y + 55), (x + 70, y + 120))):
        out += star(sx, sy, 9, 0.6 + 0.4 * math.sin(TAU * t * (2 + i) / 10 + i))
    out += (f'<path d="{path}" fill="none" stroke="#F4E6F6" stroke-width="20"/>'
            f'<path d="M{x + r} {y} L{x + r} {y + h} M{x} {y + 240} L{x + w} {y + 240}" stroke="#F4E6F6" stroke-width="11"/>'
            f'<rect x="{x - 28}" y="{y + h - 2}" width="{w + 56}" height="30" rx="12" fill="#F4E6F6"/>')
    # cortina presa à esquerda
    out += (f'<path d="M-20 {y - 40} L{x + 40} {y - 40} Q{x + 45} {y + 190} {x - 25} {y + 300} Q{x + 25} {y + 420} {x + 5} {y + 600} L-20 {y + 610} Z" '
            f'fill="#7A5AA6"/><path d="M20 {y - 30} Q40 {y + 180} 30 {y + 300} Q45 {y + 450} 35 {y + 590}" fill="none" stroke="#66478F" stroke-width="12"/>'
            f'<rect x="-20" y="{y + 290}" width="85" height="24" rx="12" fill="#F2C76E"/>'
            f'<rect x="-20" y="{y - 52}" width="{x + w + 60}" height="20" rx="10" fill="#5C4280"/>')
    return out


def room(t):
    out = '<rect width="1080" height="1920" fill="url(#wall)"/>'
    for i in range(10):                                  # papel de parede discreto
        for j in range(11):
            x, y = i * 118 + (59 if j % 2 else 0) + 20, j * 130 + 70
            out += f'<circle cx="{x}" cy="{y}" r="6" fill="#FFFFFF" opacity="0.09"/>'
    out += glow(255, 940, 460, "#FFB98A", 0.22)
    out += window(t)
    # prateleira com moldura e vaso
    out += ('<rect x="30" y="150" width="240" height="18" rx="6" fill="#7B5478"/>'
            '<rect x="55" y="78" width="70" height="72" rx="8" fill="#F4E6F6"/><path d="M63 140 L84 108 L100 126 L108 118 L118 140 Z" fill="#B79BD6"/>'
            '<path d="M178 150 L170 108 L232 108 L224 150 Z" fill="#D9825F"/>')
    for a, l in ((-55, 62), (-20, 78), (18, 70), (52, 58)):
        ex, ey = 201 + l * math.sin(math.radians(a)), 108 - l * math.cos(math.radians(a))
        out += f'<ellipse cx="{(201 + ex) / 2:.0f}" cy="{(108 + ey) / 2:.0f}" rx="13" ry="{l / 2:.0f}" fill="#6FA37A" transform="rotate({a} {(201 + ex) / 2:.0f} {(108 + ey) / 2:.0f})"/>'
    # cama ao fundo, com almofadas
    out += ('<rect x="-60" y="1120" width="90" height="280" rx="30" fill="#7B5478"/>'
            '<ellipse cx="90" cy="1215" rx="105" ry="58" fill="#F7E9F4"/><ellipse cx="215" cy="1232" rx="90" ry="48" fill="#F2B8C8"/>'
            '<path d="M-20 1240 Q200 1205 470 1262 Q500 1275 500 1315 L500 1390 L-20 1390 Z" fill="#9C7BC4"/>'
            '<path d="M-20 1285 Q200 1255 500 1312" fill="none" stroke="#C4A8E2" stroke-width="20"/>'
            '<path d="M-20 1350 Q220 1325 500 1365" fill="none" stroke="#8464AC" stroke-width="10"/>')
    # chão, rodapé e tapete
    out += '<rect x="0" y="1380" width="1080" height="540" fill="url(#floor)"/>'
    for y in (1445, 1535, 1655, 1800):
        out += f'<path d="M0 {y} L1080 {y}" stroke="#7F5058" stroke-width="4" opacity="0.45"/>'
    for x, y0, y1 in ((150, 1380, 1445), (720, 1380, 1445), (420, 1445, 1535), (980, 1535, 1655), (230, 1655, 1800), (700, 1800, 1920)):
        out += f'<path d="M{x} {y0} L{x} {y1}" stroke="#7F5058" stroke-width="4" opacity="0.45"/>'
    out += '<rect x="0" y="1366" width="1080" height="22" fill="#E9D3EC"/>'
    out += ('<ellipse cx="420" cy="1565" rx="470" ry="118" fill="#F0DCEB"/><ellipse cx="420" cy="1563" rx="420" ry="100" fill="#D9A9CF"/>'
            '<ellipse cx="420" cy="1561" rx="355" ry="80" fill="#E9C6DF"/>')
    out += fairy_lights(t)
    # pó dourado a flutuar na luz
    for i in range(14):
        k = (t / 10 + i * 0.137) % 1
        x = 90 + (i * 173) % 900 + 22 * math.sin(TAU * k + i)
        y = 1330 - 650 * k - (i * 41) % 90
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3 + i % 3}" fill="#FFF1C4" opacity="{0.55 * math.sin(math.pi * k):.2f}"/>'
    return out


def mirror_stand():
    """Pés e sombra do espelho (ficam atrás de tudo o que é espelho)."""
    out = '<ellipse cx="805" cy="1668" rx="300" ry="40" fill="#3A2410" opacity="0.16"/><ellipse cx="805" cy="1668" rx="250" ry="28" fill="#3A2410" opacity="0.14"/>'
    for x, d in ((560, -1), (1032, 1)):
        out += (f'<path d="M{x} 1250 L{x} 1600 Q{x + 8 * d} 1645 {x + 44 * d} 1668" fill="none" stroke="#8A5A2A" stroke-width="36" stroke-linecap="round"/>'
                f'<path d="M{x} 1250 L{x} 1600 Q{x + 8 * d} 1645 {x + 44 * d} 1668" fill="none" stroke="#D9A452" stroke-width="22" stroke-linecap="round"/>')
    return out


def mirror_glass(t):
    """Vidro com o quarto refletido (o gato refletido é desenhado depois, recortado ao vidro)."""
    g = f'<path d="{arch(GX0, GX1, GTOP, GBOT)}" fill="url(#glass)"/><g clip-path="url(#vidro)">'
    g += glow(960, 1010, 230, "#FFC7A0", 0.45)
    # reflexo: porta de armário, candeeiro e chão
    g += ('<rect x="905" y="880" width="200" height="500" rx="14" fill="#A78CCB"/><rect x="928" y="910" width="150" height="200" rx="10" fill="#B7A0D8"/>'
          '<circle cx="935" cy="1145" r="11" fill="#F2C76E"/>'
          '<path d="M610 1380 L610 1140" stroke="#8D74A8" stroke-width="12"/><path d="M568 1150 L652 1150 L634 1070 L586 1070 Z" fill="#FFE0A8"/>')
    g += glow(610, 1125, 95, "#FFE0A8", 0.5)
    g += f'<rect x="{GX0}" y="1380" width="{GX1 - GX0}" height="200" fill="#BF8F92"/><rect x="{GX0}" y="1368" width="{GX1 - GX0}" height="18" fill="#F1E2F3"/>'
    g += '<ellipse cx="660" cy="1563" rx="470" ry="108" fill="#E9CBE2"/>'
    g += fairy_lights(t, y0=860, sag=50, x0=GX0, x1=GX1, n=6, waves=1)
    return g + "</g>"


def mirror_front(t, ripple=None, ry=1250):
    """Brilhos do vidro, ondas do toque e moldura dourada."""
    out = '<g clip-path="url(#vidro)">'
    out += (f'<path d="M{GX0 + 250} {GTOP} L{GX0 + 350} {GTOP} L{GX0} {GTOP + 520} L{GX0} {GTOP + 370} Z" fill="#FFFFFF" opacity="0.13"/>'
            f'<path d="M{GX1} {GTOP + 420} L{GX1} {GTOP + 500} L{GX1 - 300} {GBOT} L{GX1 - 355} {GBOT} Z" fill="#FFFFFF" opacity="0.11"/>')
    if ripple is not None and 0 <= ripple < 0.6:
        for i in range(3):
            k = ripple / 0.6 - i * 0.16
            if 0 < k < 1:
                out += (f'<ellipse cx="{GX0}" cy="{ry}" rx="{40 + 260 * k:.0f}" ry="{55 + 330 * k:.0f}" fill="none" '
                        f'stroke="#FFFFFF" stroke-width="{12 * (1 - k) + 2:.1f}" opacity="{0.9 * (1 - k):.2f}"/>')
    out += "</g>"
    outer = arch(GX0 - 28, GX1 + 26, GTOP - 32, GBOT + 30, 44)
    out += (f'<path d="{outer} {arch(GX0, GX1, GTOP, GBOT)}" fill="url(#gold)" fill-rule="evenodd" stroke="{WOOD_O}" stroke-width="6"/>'
            f'<path d="{arch(GX0 - 13, GX1 + 12, GTOP - 15, GBOT + 14, 36)}" fill="none" stroke="#FFF0C8" stroke-width="5" opacity="0.8"/>')
    for x in (GX0 - 14, GX1 + 13):
        out += f'<circle cx="{x}" cy="1250" r="20" fill="url(#gold)" stroke="{WOOD_O}" stroke-width="5"/>'
    out += star(GX1 - 40, GTOP + 70, 26, max(0.0, math.sin(TAU * t * 3 / 10)) ** 4, "#FFFFFF")
    return out


def shadow(x, y, s, op=1.0):
    return "".join(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx * s:.0f}" ry="{ry * s:.0f}" fill="#3A2410" opacity="{o * op:.3f}"/>'
                   for rx, ry, o in ((140, 25, .07), (115, 20, .09), (90, 15, .11)))


def _spiky(cx, cy, rx, ry, n, amp, phase, a0=0.0, a1=360.0):
    pts = []
    steps = n * 2
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        k = 1 + (amp * (1 + 0.25 * math.sin(phase + i * 2.3)) if i % 2 else 0)
        pts.append(f"{cx + math.cos(a) * rx * k:.0f},{cy + math.sin(a) * ry * k:.0f}")
    return (f'<polygon points="{" ".join(pts)}" fill="#F2A14A" stroke="#8A4A1E" stroke-width="5" '
            f'stroke-linejoin="round"/>')


def fluff(k, t):
    """Pelo eriçado, em coordenadas do desenho do Mochi (desenhar atrás dele)."""
    if k <= 0.02:
        return ""
    ph = t * 2 * math.pi * 6
    out = _spiky(190, 288, 88 + 8 * k, 70 + 8 * k, 24, 0.14 * k, ph)
    out += _spiky(190, 172, 86 + 7 * k, 72 + 7 * k, 22, 0.17 * k, ph + 1)
    for i, (x, y) in enumerate(((290, 312), (318, 310), (336, 294), (341, 272), (336, 250), (322, 236))):
        out += _spiky(x, y, 8 + 11 * k, 8 + 11 * k, 9, 0.45 * k, ph + i)
    return out


def arm(sx, sy, px, py, s):
    """Braço estendido com patinha (coordenadas do ecrã), do ombro (sx,sy) até à pata (px,py)."""
    mx, my = (sx + px) / 2, (sy + py) / 2 + 30
    d = f"M{sx:.0f} {sy:.0f} Q{mx:.0f} {my:.0f} {px:.0f} {py:.0f}"
    out = (f'<path d="{d}" fill="none" stroke="#8A4A1E" stroke-width="{34 * s + 12:.0f}" stroke-linecap="round"/>'
           f'<path d="{d}" fill="none" stroke="#F2A14A" stroke-width="{34 * s:.0f}" stroke-linecap="round"/>')
    out += f'<ellipse cx="{px:.0f}" cy="{py:.0f}" rx="{26 * s:.0f}" ry="{29 * s:.0f}" fill="#FFF6EA" stroke="#8A4A1E" stroke-width="7"/>'
    for dy in (-10, 6):
        out += (f'<path d="M{px + 10 * s:.0f} {py + dy * s:.0f} L{px + 23 * s:.0f} {py + (dy * 1.2) * s:.0f}" '
                f'stroke="#C9A173" stroke-width="5" stroke-linecap="round"/>')
    return out


def heart(x, y, r, op=1.0, rot=0.0):
    if op <= 0.01 or r <= 1:
        return ""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.1f}) scale({r / 50:.3f})" opacity="{op:.2f}">'
            '<path d="M0 40 C-20 24 -50 4 -50 -18 C-50 -36 -36 -46 -24 -46 C-12 -46 -4 -38 0 -28 C4 -38 12 -46 24 -46 '
            'C36 -46 50 -36 50 -18 C50 4 20 24 0 40 Z" fill="#F0607A" stroke="#FFFFFF" stroke-width="8" stroke-linejoin="round"/>'
            '<ellipse cx="-24" cy="-26" rx="10" ry="7" fill="#FFC4CF" transform="rotate(-30 -24 -26)"/></g>')


def question(x, y, k):
    if k <= 0.02:
        return ""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate(-10) scale({k:.2f})"><text x="0" y="0" font-family="DejaVu Sans" '
            f'font-weight="bold" font-size="150" fill="#FFE27A" stroke="#4E3A66" stroke-width="9" text-anchor="middle">?</text>'
            f'<text x="0" y="0" font-family="DejaVu Sans" font-weight="bold" font-size="150" fill="#FFE27A" text-anchor="middle">?</text></g>')
