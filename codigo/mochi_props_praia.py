"""Praia fora de época e adereços de 'Praia' (1920x1080).

Luz: `ouro` 0..1 (manhã cinzenta -> pôr do sol dourado). `vento` 0..1.
"""
import math

from mochi_longo import H, W, clamp, lerp

O = "#4A2A14"
HOR = 500           # horizonte
SHORE = 700         # linha de água


def mix(c1, c2, u):
    u = clamp(u)
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (c1, c2))
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


def mix3(c, u):
    """manhã cinzenta -> tarde a abrir -> dourado."""
    return mix(c[0], c[1], u * 2) if u < 0.5 else mix(c[1], c[2], u * 2 - 1)


def _grad(i, stops, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def cloud(x, y, s, color, op):
    puffs = [(0, 0, 150, 40), (-70, -26, 74, 46), (36, -38, 86, 56), (110, -6, 80, 34), (-130, 8, 70, 24)]
    body = "".join(f'<ellipse cx="{a}" cy="{b}" rx="{c}" ry="{d}"/>' for a, b, c, d in puffs)
    return f'<g transform="translate({x:.0f},{y}) scale({s})" fill="{color}" opacity="{op:.2f}">{body}</g>'


def sky(t, ouro, sun_y):
    top = mix3(("#8793A3", "#7C93B8", "#5D5A98"), ouro)
    mid = mix3(("#A9B3BC", "#BFC8D6", "#E8877A"), ouro)
    low = mix3(("#CDD2D4", "#F1DEC4", "#FFD57E"), ouro)
    out = "<defs>" + _grad("ceuPr", [(0, top), (0.62, mid), (1, low)]) + "</defs>"
    out += f'<rect x="-200" y="-200" width="{W + 400}" height="{HOR + 210}" fill="url(#ceuPr)"/>'
    k = clamp((ouro - 0.3) / 0.5)
    if k > 0.01:
        sx = 1330
        for r, op in ((330, 0.07), (240, 0.1), (170, 0.15), (125, 0.25)):
            out += f'<circle cx="{sx}" cy="{sun_y:.0f}" r="{r}" fill="#FFE49A" opacity="{op * k:.2f}"/>'
        out += f'<circle cx="{sx}" cy="{sun_y:.0f}" r="92" fill="{mix("#FFF6D0", "#FFC25C", ouro)}" opacity="{k:.2f}"/>'
    cc = mix3(("#7F8896", "#EDEBEE", "#C9718A"), ouro)
    cc2 = mix3(("#95A0AC", "#FFF6EE", "#F7A87C"), ouro)
    speed = 1.0
    for i, (cx, cy, s, op) in enumerate([(120, 120, 1.5, 0.95), (620, 230, 1.0, 0.85), (1010, 90, 1.8, 0.9), (1500, 250, 1.2, 0.85),
                                         (1830, 130, 1.3, 0.9), (350, 340, 0.8, 0.7), (1220, 385, 0.7, 0.65), (780, 40, 1.4, 0.8)]):
        x = (cx + t * speed * (16 + i * 3) + 300) % 2520 - 300
        out += cloud(x, cy, s, cc if i % 2 == 0 else cc2, op * (1 - 0.45 * ouro * (i % 3 != 0)))
    return out


def sea(t, ouro, vento):
    a = mix3(("#66808A", "#5E93A8", "#8A6C96"), ouro)
    b = mix3(("#86A0A4", "#86BCC0", "#E79A78"), ouro)
    out = "<defs>" + _grad("marPr", [(0, a), (1, b)]) + "</defs>"
    out += f'<rect x="-200" y="{HOR}" width="{W + 400}" height="{SHORE - HOR + 60}" fill="url(#marPr)"/>'
    k = clamp((ouro - 0.45) / 0.4)
    if k > 0.01:
        for i in range(16):
            y = HOR + 8 + i * 11
            w = (40 + i * 13) * (0.7 + 0.3 * math.sin(t * 2.3 + i * 1.9))
            x = 1330 + 22 * math.sin(t * 1.3 + i)
            out += f'<rect x="{x - w / 2:.0f}" y="{y}" width="{w:.0f}" height="5" rx="2.5" fill="#FFE29A" opacity="{0.75 * k:.2f}"/>'
    foam = mix3(("#DCE6E8", "#F2FAFA", "#FFE2C4"), ouro)
    for row, (y, n, amp) in enumerate([(522, 14, 0.5), (556, 11, 0.7), (602, 9, 0.9), (655, 7, 1.2)]):
        for i in range(n):
            x = (i * 2200 / n + row * 97 + t * (18 + row * 14)) % 2200 - 140
            s = amp * (0.7 + 0.3 * math.sin(t * 1.7 + i * 2 + row)) * (0.8 + 0.5 * vento)
            out += (f'<path d="M{x:.0f} {y} q{34 * s:.0f} {-16 * s:.0f} {68 * s:.0f} 0 q{20 * s:.0f} {9 * s:.0f} {44 * s:.0f} 0" fill="none" '
                    f'stroke="{foam}" stroke-width="{3 + row * 1.5:.1f}" stroke-linecap="round" opacity="{0.45 + 0.1 * row:.2f}"/>')
    return out


def sand(t, ouro):
    a = mix3(("#B9AC98", "#D9C49E", "#E9AE72"), ouro)
    b = mix3(("#CFC2AA", "#EEDAB0", "#F6C682"), ouro)
    wet = mix3(("#968C7E", "#B39F82", "#B67C66"), ouro)
    out = "<defs>" + _grad("areiaPr", [(0, a), (1, b)]) + "</defs>"
    edge = [(x, SHORE + 10 * math.sin(x / 190 + t * 0.9) + 5 * math.sin(x / 71 - t * 1.4)) for x in range(-200, 2160, 80)]
    line = " L".join(f"{x} {y:.0f}" for x, y in edge)
    out += f'<path d="M{line} L2120 1300 L-200 1300Z" fill="url(#areiaPr)"/>'
    low = " L".join(f"{x} {y + 52 + 8 * math.sin(x / 130):.0f}" for x, y in edge[::-1])
    out += f'<path d="M{line} L{low}Z" fill="{wet}" opacity="0.8"/>'
    out += f'<path d="M{line}" fill="none" stroke="#FFF8EE" stroke-width="9" stroke-linecap="round" opacity="0.85"/>'
    dot = mix3(("#8F826E", "#A98F68", "#A8683F"), ouro)
    for i in range(110):
        x, y = (i * 191.7) % 1980 - 30, 778 + (i * 83.3) % 320
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{3 + i % 4}" ry="{2 + i % 2}" fill="{dot}" opacity="0.45"/>'
    for i, (x, y, s) in enumerate([(420, 1010, 1.0), (1660, 960, 0.8), (880, 1050, 0.7)]):
        out += shell(x, y, s * 0.55, ["#F2C9C0", "#EBD7C0", "#D9C0D6"][i])
    return out


def hut(ouro):
    """Barraca de praia fechada (fora de época)."""
    r = mix3(("#8E6F72", "#B57672", "#C0604F"), ouro)
    w = mix3(("#C7C6C2", "#EDE4D4", "#F6CFA0"), ouro)
    wood = mix3(("#7E6A58", "#97714F", "#8C5238"), ouro)
    out = f'<g transform="translate(190,790)"><ellipse cx="0" cy="6" rx="175" ry="18" fill="#000" opacity="0.14"/>'
    for x in (-110, 94):
        out += f'<rect x="{x}" y="-60" width="18" height="66" fill="{wood}" stroke="{O}" stroke-width="5"/>'
    for i in range(6):
        out += f'<rect x="{-132 + i * 44}" y="-290" width="44" height="240" fill="{r if i % 2 == 0 else w}"/>'
    out += (f'<rect x="-132" y="-290" width="264" height="240" fill="none" stroke="{O}" stroke-width="7"/>'
            f'<path d="M-158 -286 L0 -396 L158 -286 Z" fill="{wood}" stroke="{O}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="-56" y="-232" width="112" height="182" rx="6" fill="{wood}" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-52 -218 L52 -66 M52 -218 L-52 -66" stroke="{O}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-52 -218 L52 -66 M52 -218 L-52 -66" stroke="{w}" stroke-width="5" stroke-linecap="round"/>'
            '</g>')
    return out


def dunes(t, ouro, vento):
    g = mix3(("#7F8566", "#94995C", "#8E6E3C"), ouro)
    d = mix3(("#B3A690", "#D2BD94", "#D99860"), ouro)
    out = f'<path d="M1600 830 Q1720 715 1830 735 Q1920 690 2120 720 L2120 860 Q1860 885 1600 830Z" fill="{d}" stroke="{O}" stroke-width="5" opacity="0.97"/>'
    for i in range(26):
        x, y = 1668 + (i * 53) % 270, 746 + (i * 29) % 70
        bend = 14 + 44 * vento + 9 * math.sin(t * (3 + 3 * vento) + i)
        out += (f'<path d="M{x} {y} q{bend * 0.3:.0f} {-40} {bend:.0f} {-62 - i % 3 * 14 + bend * 0.35:.0f}" fill="none" stroke="{g}" '
                'stroke-width="6" stroke-linecap="round"/>')
    # estacas com corda
    wood = mix3(("#75665A", "#8F6E50", "#8A5036"), ouro)
    posts = [(1710, 850), (1830, 872), (1950, 892)]
    for x, y in posts:
        out += f'<rect x="{x - 11}" y="{y - 96}" width="22" height="100" rx="8" fill="{wood}" stroke="{O}" stroke-width="5"/>'
    for (a, b), (c, e) in zip(posts, posts[1:]):
        out += f'<path d="M{a} {b - 78} Q{(a + c) / 2} {(b + e) / 2 - 46 + 6 * math.sin(t * 2.5) * vento:.0f} {c} {e - 78}" fill="none" stroke="{O}" stroke-width="5"/>'
    return out


def beach(t, ouro, vento, sun_y):
    return sky(t, ouro, sun_y) + sea(t, ouro, vento) + sand(t, ouro) + hut(ouro) + dunes(t, ouro, vento)


def light(ouro):
    """Véu de cor por cima de tudo (menos texto)."""
    out = ""
    if ouro < 0.5:
        out += f'<rect x="-200" y="-200" width="2320" height="1480" fill="#5A6C86" opacity="{0.13 * (1 - ouro * 2):.3f}"/>'
    k = clamp((ouro - 0.4) / 0.6)
    if k > 0.01:
        out += ('<defs><radialGradient id="douroPr" gradientUnits="userSpaceOnUse" cx="1330" cy="480" r="1500">'
                '<stop offset="0" stop-color="#FFC558" stop-opacity="0.28"/><stop offset="0.55" stop-color="#FF8A48" stop-opacity="0.13"/>'
                '<stop offset="1" stop-color="#5A2A6A" stop-opacity="0.24"/></radialGradient></defs>'
                f'<rect x="-200" y="-200" width="2320" height="1480" fill="url(#douroPr)" opacity="{k:.2f}"/>')
    return out


def gust(t, k):
    """Rajadas de vento e grãos no ar."""
    if k <= 0.01:
        return ""
    out = ""
    for i in range(11):
        u = (t * (0.62 + 0.05 * (i % 4)) + i * 0.137) % 1
        x, y = -500 + 2700 * u, 240 + (i * 173) % 720
        out += (f'<path d="M{x:.0f} {y} q120 -30 240 0 t230 -6 q60 -14 36 -40 q-30 -14 -40 14" fill="none" stroke="#F4F7F8" stroke-width="{5 + i % 3}" '
                f'stroke-linecap="round" opacity="{0.55 * k * math.sin(math.pi * u):.2f}"/>')
    for i in range(80):
        x = (i * 131 + t * (900 + i % 7 * 90)) % 2100 - 90
        y = 640 + (i * 67) % 380 + 26 * math.sin(t * 5 + i)
        out += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{6 + i % 4}" ry="3" fill="#E9D3A6" stroke="#8A6A44" stroke-width="1" opacity="{0.85 * k:.2f}"/>'
    return out


def wave(t, reach, x0=420, x1=1720):
    """Língua de água que sobe pela areia. reach 0..1 (1 chega a y≈960)."""
    if reach <= 0.01:
        return ""
    base = SHORE - 5
    depth = 265 * reach
    n = 26
    pts = []
    for i in range(n + 1):
        u = i / n
        x = lerp(x0, x1, u)
        y = base + depth * math.sin(math.pi * u) ** 0.45 + (14 * math.sin(u * 23 + t * 5) + 8 * math.sin(u * 51 - t * 3)) * math.sin(math.pi * u)
        pts.append((x, y))
    line = " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    out = ('<defs>' + _grad("ondaPr", [(0, "#7FA8B4"), (1, "#BFE0E2")]) + '</defs>'
           f'<path d="M{x0} {base} L{line} L{x1} {base}Z" fill="url(#ondaPr)" opacity="0.8"/>'
           f'<path d="M{line}" fill="none" stroke="#FFFDF8" stroke-width="20" stroke-linecap="round" stroke-linejoin="round" opacity="0.95"/>')
    for i, (x, y) in enumerate(pts[1:-1]):
        out += f'<circle cx="{x + 7 * math.sin(i * 3 + t * 4):.0f}" cy="{y - 12 - i % 3 * 9:.0f}" r="{5 + i % 4 * 3}" fill="#FFFDF8" opacity="0.8"/>'
    return out


def splash(x, y, u):
    if not 0 < u < 1:
        return ""
    out = ""
    for i in range(22):
        a = -math.pi * (0.05 + 0.9 * i / 21)
        r = 260 + (i * 47) % 130
        px, py = x + math.cos(a) * r * u, y + math.sin(a) * r * u + 280 * u * u
        out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{(9 + i % 4 * 4) * (1 - u * 0.5):.0f}" fill="#E6F6FA" stroke="#4F7F92" stroke-width="3" opacity="{1 - u * u:.2f}"/>'
    return out


def crumbs(x, y, u, spread=170):
    """Areia que salta."""
    if not 0 < u < 1:
        return ""
    out = ""
    for i in range(12):
        a = -math.pi * (0.06 + 0.88 * i / 11)
        px = x + math.cos(a) * spread * u * (0.7 + (i % 3) * 0.2)
        py = y + math.sin(a) * 120 * u + 130 * u * u
        out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{6 + i % 3 * 3}" fill="#E6C88F" stroke="{O}" stroke-width="3" opacity="{1 - u * u:.2f}"/>'
    return out


def _sdefs():
    return "<defs>" + _grad("castPr", [(0, "#F1D69C"), (1, "#C99F63")], 0.4, 1) + "</defs>"


def _tower(x, base, w, h, k):
    """Torre moldada por balde, com ameias. k 0..1 altura."""
    if k <= 0.02:
        return ""
    hh = h * k
    top = base - hh
    d = f"M{x - w / 2} {base} L{x - w * 0.4} {top:.0f} L{x + w * 0.4} {top:.0f} L{x + w / 2} {base} Z"
    out = f'<path d="{d}" fill="url(#castPr)" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
    if k > 0.7:
        for i in (-1, 0, 1):
            out += f'<rect x="{x + i * w * 0.31 - w * 0.11:.0f}" y="{top - 22:.0f}" width="{w * 0.22:.0f}" height="26" rx="4" fill="url(#castPr)" stroke="{O}" stroke-width="5"/>'
        out += f'<path d="M{x - 11} {top + hh * 0.52:.0f} v-14 q11 -18 22 0 v14 Z" fill="#8A6236" stroke="{O}" stroke-width="3"/>'
    return out


def flag(t, wind=0.3, ang=0.0, s=1.0):
    """Bandeirinha; (0,0) é a ponta de baixo do pau."""
    f = 9 * math.sin(t * (5 + 7 * wind)) * (0.35 + wind)
    return (f'<g transform="rotate({ang:.1f}) scale({s})"><path d="M0 0 L0 -132" stroke="{O}" stroke-width="13" stroke-linecap="round"/>'
            '<path d="M0 0 L0 -132" stroke="#C99159" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M4 -130 Q40 {-142 + f:.0f} 86 {-112 + f:.0f} Q44 {-104 - f:.0f} 4 -82 Z" fill="#D8343A" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-137" r="9" fill="#F6C343" stroke="{O}" stroke-width="4"/></g>')


def castle(base=1.0, left=1.0, right=1.0, mid=1.0, erode=0.0, melt=0.0):
    """Castelo grande; (0,0) centro da base. melt 0..1 transforma-o num montinho."""
    if base <= 0.02:
        return ""
    e = 1 - erode
    keep = 1 - melt
    out = _sdefs() + '<ellipse cx="0" cy="8" rx="215" ry="22" fill="#3A2410" opacity="0.18"/>'
    if keep > 0.03:
        out += f'<g transform="scale({1 + 0.25 * melt:.3f},{keep:.3f})">'
        out += _tower(0, -58, 112, 158, mid * (1 - 0.5 * erode))
        out += _tower(-122, -40, 90, 122, left * (1 - 0.22 * erode))
        out += _tower(122, -40, 90, 122, right * (0.35 + 0.65 * e))
        out += (f'<path d="M-180 0 L-164 {-72 * base:.0f} L164 {-72 * base:.0f} L180 0 Z" fill="url(#castPr)" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>')
        if base > 0.8:
            out += f'<path d="M-32 0 v-26 q32 -42 64 0 v26 Z" fill="#8A6236" stroke="{O}" stroke-width="5"/>'
        out += "</g>"
    if melt > 0.03:
        out += (f'<path d="M-230 4 Q-150 {-20 * melt:.0f} -80 {-66 * melt:.0f} Q0 {-100 * melt:.0f} 74 {-62 * melt:.0f} Q150 {-16 * melt:.0f} 236 4 Q0 22 -230 4Z" '
                f'fill="url(#castPr)" stroke="{O}" stroke-width="6" stroke-linejoin="round" opacity="{clamp(melt * 2):.2f}"/>')
    if erode > 0.05 and melt < 0.5:
        out += (f'<path d="M110 2 Q190 {-52 * erode:.0f} 262 4 Z" fill="url(#castPr)" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>')
    return out


def little_castle(k=0.0, shell_k=0.0):
    """O castelinho a dois: montinho torto e uma concha. Topo em y≈-128."""
    if k <= 0.02:
        return ""
    out = _sdefs() + '<ellipse cx="0" cy="8" rx="130" ry="16" fill="#3A2410" opacity="0.18"/>'
    out += (f'<g transform="scale({0.45 + 0.55 * k:.3f},{k:.3f})">'
            f'<path d="M-122 4 Q-104 -56 -58 -62 L-44 -120 Q-4 -138 42 -124 L54 -66 Q106 -54 126 4 Q0 20 -122 4Z" fill="url(#castPr)" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-56 -62 Q-2 -50 52 -66" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-16 6 v-18 q16 -24 32 0 v18" fill="#8A6236" stroke="{O}" stroke-width="4"/></g>')
    if shell_k > 0.01:
        out += shell(4, -88, 0.62 * shell_k)
    return out


def shell(x, y, s=1.0, c="#F6C3BC"):
    ribs = "".join(f'<path d="M0 20 L{a} {b}" stroke="{O}" stroke-width="3" opacity="0.6"/>' for a, b in ((-27, -12), (-13, -23), (0, -27), (13, -23), (27, -12)))
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.3f})"><path d="M-10 24 Q-46 -2 -34 -22 Q-24 -24 -18 -30 Q-8 -28 0 -36 Q8 -28 18 -30 Q24 -24 34 -22 Q46 -2 10 24 Z" '
            f'fill="{c}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>{ribs}</g>')


def bucket(rot=0.0, s=1.0):
    """Balde azul-petróleo; (0,0) centro. rot 180 = virado."""
    return (f'<g transform="rotate({rot:.1f}) scale({s})"><path d="M-48 -40 Q0 -112 48 -40" fill="none" stroke="{O}" stroke-width="12"/>'
            '<path d="M-48 -40 Q0 -112 48 -40" fill="none" stroke="#F6C343" stroke-width="5"/>'
            f'<path d="M-52 -42 L52 -42 L38 48 Q0 58 -38 48 Z" fill="#3F9AA6" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="-60" y="-52" width="120" height="20" rx="10" fill="#6CC3C9" stroke="{O}" stroke-width="5"/>'
            '<path d="M-28 -20 L-20 32" stroke="#BFEDEA" stroke-width="9" stroke-linecap="round"/></g>')
