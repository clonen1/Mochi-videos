"""Loja de brinquedos à noite (1920x1080), ursinhos e adereços de 'Brinquedos'."""
import math

from mochi_longo import FONT, H, W, clamp

O = "#4A2A14"
FLOOR = 800


def mix(c1, c2, u):
    u = clamp(u)
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (c1, c2))
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


def star(x, y, r, c="#FFE08A", rot=0.0, sw=4):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5 + rot
        rr = r if i % 2 == 0 else r * 0.48
        pts.append(f"{x + math.cos(a) * rr:.1f},{y + math.sin(a) * rr:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{c}" stroke="{O}" stroke-width="{sw}" stroke-linejoin="round"/>'


# ---------- janela da montra ----------
def _window(t, manha):
    x0, y0, x1, y1 = 640, 120, 1180, 620
    arch = f"M{x0} {y1} V330 Q{x0} {y0} {(x0 + x1) / 2} {y0} Q{x1} {y0} {x1} 330 V{y1}Z"
    top, low = mix("#15204A", "#8EC3EE", manha), mix("#3B4C86", "#FFD7A8", manha)
    out = (f'<defs><linearGradient id="br_ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
           f'<stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="br_vid"><path d="{arch}"/></clipPath></defs>'
           f'<path d="{arch}" fill="url(#br_ceu)"/><g clip-path="url(#br_vid)">')
    for i in range(22):
        sx, sy = x0 + 20 + (i * 137) % 500, y0 + 20 + (i * 83) % 330
        k = (0.55 + 0.45 * math.sin(t * 1.7 + i * 2)) * (1 - manha)
        out += f'<circle cx="{sx}" cy="{sy}" r="{2.2 + i % 3}" fill="#FFF6D0" opacity="{max(k, 0):.2f}"/>'
    mx, my = 1060, 265 + 330 * manha
    out += f'<g opacity="{max(0.0, 1 - 1.8 * manha):.2f}">'
    for r, op in ((100, 0.06), (76, 0.1), (60, 0.17)):
        out += f'<circle cx="{mx}" cy="{my:.0f}" r="{r}" fill="#FFF3C4" opacity="{op}"/>'
    out += (f'<circle cx="{mx}" cy="{my:.0f}" r="46" fill="#FFF3C4"/><circle cx="{mx - 14}" cy="{my - 10:.0f}" r="9" fill="#E8D9A0"/>'
            f'<circle cx="{mx + 14}" cy="{my + 14:.0f}" r="6" fill="#E8D9A0"/></g>')
    if manha > 0.01:
        sy = 660 - 250 * manha
        for r, op in ((150, 0.15), (105, 0.22), (76, 0.35)):
            out += f'<circle cx="790" cy="{sy:.0f}" r="{r}" fill="#FFF3B0" opacity="{op * manha:.2f}"/>'
        out += f'<circle cx="790" cy="{sy:.0f}" r="55" fill="#FFF6C8" opacity="{manha:.2f}"/>'
    h1, h2 = mix("#202E55", "#9CCB96", manha), mix("#17223F", "#6FAE72", manha)
    out += (f'<path d="M{x0} 530 Q760 450 880 515 Q1010 430 {x1} 505 V{y1} H{x0}Z" fill="{h1}"/>'
            f'<path d="M{x0} 580 Q790 520 920 575 Q1060 520 {x1} 565 V{y1} H{x0}Z" fill="{h2}"/>'
            '<path d="M690 430 Q730 270 860 180" stroke="#FFFFFF" stroke-width="18" fill="none" stroke-linecap="round" opacity="0.14"/></g>')
    out += (f'<path d="{arch}" fill="none" stroke="{O}" stroke-width="40"/><path d="{arch}" fill="none" stroke="#B9744A" stroke-width="28"/>'
            f'<path d="M910 126 V620 M640 380 H1180" stroke="{O}" stroke-width="20"/><path d="M910 126 V620 M640 380 H1180" stroke="#B9744A" stroke-width="11"/>'
            f'<rect x="610" y="612" width="600" height="34" rx="12" fill="#C98A58" stroke="{O}" stroke-width="6"/>')
    # toldo às riscas por cima
    for i in range(9):
        x = 604 + i * 68
        c = "#C9575A" if i % 2 == 0 else "#F6E3C2"
        out += f'<path d="M{x} 62 H{x + 68} V128 Q{x + 34} 168 {x} 128Z" fill="{c}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
    out += f'<rect x="590" y="44" width="640" height="26" rx="12" fill="#8A5230" stroke="{O}" stroke-width="5"/>'
    return out


# ---------- brinquedos pequenos ----------
def block(x, y, s, c, ch):
    return (f'<g transform="translate({x},{y})"><rect x="{-s / 2}" y="{-s}" width="{s}" height="{s}" rx="10" fill="{c}" stroke="{O}" stroke-width="5"/>'
            f'<rect x="{-s / 2 + 10}" y="{-s + 10}" width="{s - 20}" height="{s - 20}" rx="7" fill="#FFF6EA" opacity="0.9"/>'
            f'<text x="0" y="{-s * 0.28:.0f}" font-family="{FONT}" font-weight="bold" font-size="{s * 0.52:.0f}" fill="{c}" text-anchor="middle">{ch}</text></g>')


def ball(x, y, r=48, rot=0.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><circle r="{r}" fill="#E8685A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M{-r} 0 Q0 {r * 0.55:.0f} {r} 0" fill="none" stroke="#F6E3C2" stroke-width="{r * 0.34:.0f}"/>'
            + star(0, -r * 0.42, r * 0.3, sw=3) +
            f'<circle cx="{-r * 0.38:.0f}" cy="{-r * 0.45:.0f}" r="{r * 0.13:.0f}" fill="#FFFFFF" opacity="0.8"/></g>')


def _rocket(x, y):
    return (f'<g transform="translate({x},{y})"><path d="M-28 -22 L-52 0 H-26Z M28 -22 L52 0 H26Z" fill="#C9575A" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-28 -8 Q-38 -96 0 -134 Q38 -96 28 -8Z" fill="#EAF0F6" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="0" cy="-76" r="15" fill="#8EC3EE" stroke="{O}" stroke-width="5"/></g>')


def _duck(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="-30" rx="50" ry="30" fill="#F8CE4A" stroke="{O}" stroke-width="5"/>'
            f'<circle cx="26" cy="-70" r="27" fill="#F8CE4A" stroke="{O}" stroke-width="5"/>'
            f'<path d="M48 -72 L76 -64 L48 -56Z" fill="#F28C45" stroke="{O}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="33" cy="-78" r="4.5" fill="{O}"/><path d="M-26 -36 Q-4 -12 20 -34" fill="none" stroke="{O}" stroke-width="4"/></g>')


def _drum(x, y):
    out = (f'<g transform="translate({x},{y})"><rect x="-55" y="-76" width="110" height="76" rx="10" fill="#5F8FBF" stroke="{O}" stroke-width="5"/>'
           f'<ellipse cx="0" cy="-76" rx="55" ry="14" fill="#F6E3C2" stroke="{O}" stroke-width="5"/>')
    out += f'<path d="M-52 -64 L-30 -6 L-8 -62 L14 -4 L36 -62 L52 -12" fill="none" stroke="#F8CE4A" stroke-width="6"/>'
    return out + "</g>"


def _rings(x, y):
    out = f'<g transform="translate({x},{y})"><rect x="-6" y="-128" width="12" height="128" rx="6" fill="#C98A58" stroke="{O}" stroke-width="4"/>'
    for i, (w, c) in enumerate(((104, "#E8685A"), (88, "#F6B04A"), (72, "#F8CE4A"), (56, "#7FBF8E"), (40, "#7FA8E0"))):
        out += f'<rect x="{-w / 2}" y="{-24 - i * 22}" width="{w}" height="24" rx="12" fill="{c}" stroke="{O}" stroke-width="4"/>'
    return out + f'<circle cx="0" cy="-132" r="12" fill="#E8685A" stroke="{O}" stroke-width="4"/></g>'


def _plank(x, y, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="22" rx="8" fill="#C98A58" stroke="{O}" stroke-width="5"/>'
            f'<path d="M{x + 36} {y + 22} v34 l34 -34 M{x + w - 36} {y + 22} v34 l-34 -34" fill="none" stroke="{O}" stroke-width="7" stroke-linejoin="round"/>')


def _shelves():
    out = _plank(1270, 236, 610) + _plank(1270, 440, 610)
    out += _rocket(1350, 236) + _duck(1485, 236) + _drum(1640, 236) + _rings(1800, 236)
    out += (block(1340, 440, 84, "#5F8FBF", "A") + block(1432, 440, 70, "#7FBF8E", "B") + block(1380, 356, 62, "#E8685A", "C")
            + ball(1560, 394, 46, 20) + _duck(1690, 440) + _rocket(1818, 440))
    return out


# ---------- comboio no carril alto ----------
def train(t, x):
    out = ""
    for i, c in enumerate(("#C9575A", "#5F8FBF", "#F6B04A", "#7FBF8E")):
        cx = x - i * 112
        bob = 2 * math.sin(t * 14 + i)
        out += f'<g transform="translate({cx:.0f},{688 + bob:.1f})">'
        if i == 0:
            out += (f'<rect x="-48" y="-52" width="92" height="42" rx="14" fill="{c}" stroke="{O}" stroke-width="5"/>'
                    f'<rect x="-48" y="-88" width="46" height="44" rx="8" fill="{c}" stroke="{O}" stroke-width="5"/>'
                    f'<rect x="-38" y="-78" width="26" height="22" rx="5" fill="#FFE9A0"/>'
                    f'<rect x="16" y="-80" width="20" height="30" rx="4" fill="#3A3A52" stroke="{O}" stroke-width="4"/>')
            for k in range(3):
                u = (t * 0.9 + k / 3) % 1
                out += f'<circle cx="{26 - 90 * u:.0f}" cy="{-92 - 56 * u:.0f}" r="{8 + 16 * u:.0f}" fill="#E8EEF8" opacity="{0.7 * (1 - u):.2f}"/>'
        else:
            out += (f'<rect x="-46" y="-56" width="92" height="46" rx="10" fill="{c}" stroke="{O}" stroke-width="5"/>'
                    + [ball(0, -66, 20), block(0, -52, 36, "#E8685A", "M"), star(0, -72, 24)][i - 1])
        out += f'<rect x="-60" y="-22" width="14" height="8" fill="{O}"/>'
        for wx in (-26, 26):
            out += f'<circle cx="{wx}" cy="-6" r="15" fill="#3A3A52" stroke="{O}" stroke-width="4"/><circle cx="{wx}" cy="-6" r="5" fill="#F6E3C2"/>'
        out += "</g>"
    return out


def balloons(t):
    out = ""
    for i, (x, y, c) in enumerate(((505, 270, "#E8685A"), (575, 340, "#F8CE4A"), (470, 390, "#7FA8E0"))):
        dx, dy = 9 * math.sin(t * 0.9 + i * 2), 7 * math.sin(t * 1.2 + i)
        out += (f'<path d="M{x + dx:.0f} {y + 62 + dy:.0f} Q{x + 30} {y + 210} 520 660" fill="none" stroke="#E8D9C0" stroke-width="3" opacity="0.8"/>'
                f'<ellipse cx="{x + dx:.0f}" cy="{y + dy:.0f}" rx="46" ry="58" fill="{c}" stroke="{O}" stroke-width="5"/>'
                f'<path d="M{x + dx - 9:.0f} {y + dy + 66:.0f} L{x + dx:.0f} {y + dy + 56:.0f} L{x + dx + 9:.0f} {y + dy + 66:.0f}Z" fill="{c}" stroke="{O}" stroke-width="4"/>'
                f'<ellipse cx="{x + dx - 17:.0f}" cy="{y + dy - 22:.0f}" rx="9" ry="17" fill="#FFFFFF" opacity="0.55"/>')
    return out


LAMP_POS = [(560, 150), (1250, 120), (1890, 150)]


def _lamp(x, y, on):
    shade = mix("#8D7A6A", "#E8A25A", on)
    out = (f'<line x1="{x}" y1="0" x2="{x}" y2="{y - 40}" stroke="{O}" stroke-width="7"/>'
           f'<path d="M{x - 30} {y - 46} H{x + 30} L{x + 66} {y + 14} H{x - 66}Z" fill="{shade}" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
           f'<ellipse cx="{x}" cy="{y + 18}" rx="30" ry="14" fill="{mix("#B9AE9C", "#FFF3C0", on)}" stroke="{O}" stroke-width="4"/>')
    return out


# ---------- sala ----------
def shop_back(t, manha, lamps, tx=None):
    out = ('<defs><linearGradient id="br_par" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6D6396"/>'
           '<stop offset="1" stop-color="#9B86A8"/></linearGradient>'
           '<linearGradient id="br_chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#92603F"/>'
           '<stop offset="1" stop-color="#C99264"/></linearGradient></defs>'
           f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#br_par)"/>')
    for x in range(-170, W + 200, 110):
        out += f'<rect x="{x}" y="-200" width="38" height="1000" fill="#FFFFFF" opacity="0.045"/>'
    for i in range(46):
        x, y = (i * 263) % 1900 + 10, 40 + (i * 149) % 590
        out += star(x, y, 9, "#E8D2B0", i, 0).replace("<polygon", '<polygon opacity="0.22"')
    out += _window(t, manha) + _shelves() + balloons(t)
    out += "".join(_lamp(x, y, k) for (x, y), k in zip(LAMP_POS, lamps))
    # carril do comboio
    out += _plank(470, 690, 800)
    out += f'<path d="M470 688 H1270" stroke="#5A5A70" stroke-width="7"/>'
    if tx is not None:
        out += f'<defs><clipPath id="br_carril"><rect x="470" y="450" width="800" height="250"/></clipPath></defs><g clip-path="url(#br_carril)">{train(t, tx)}</g>'
    # chão aos quadrados em perspetiva
    out += (f'<rect x="-200" y="{FLOOR}" width="{W + 400}" height="{H - FLOOR + 200}" fill="url(#br_chao)"/>'
            f'<rect x="-200" y="{FLOOR - 24}" width="{W + 400}" height="28" fill="#7A4A34" stroke="{O}" stroke-width="5"/>')
    for y in (842, 900, 976, 1070):
        out += f'<line x1="-200" y1="{y}" x2="{W + 200}" y2="{y}" stroke="#6B4023" stroke-width="3" opacity="0.5"/>'
    for i in range(-10, 11):
        out += f'<line x1="{960 + i * 140}" y1="{FLOOR + 4}" x2="{960 + i * 270}" y2="{H + 120}" stroke="#6B4023" stroke-width="3" opacity="0.5"/>'
    for rx, ry, c in ((520, 100, "#6F8FB8"), (440, 83, "#F0D6A8"), (340, 62, "#7E9C8E")):
        out += f'<ellipse cx="880" cy="944" rx="{rx}" ry="{ry}" fill="{c}" stroke="{O}" stroke-width="3"/>'
    return out


# o armário grande: o vão por baixo fica entre y=800 e y=905
CUP_X = 225


def cupboard_shadow():
    return (f'<rect x="30" y="760" width="390" height="140" fill="#1B1020"/>'
            f'<ellipse cx="{CUP_X}" cy="902" rx="215" ry="16" fill="#1B1020" opacity="0.6"/>')


def cupboard():
    out = (f'<rect x="16" y="330" width="418" height="468" rx="22" fill="#8E5E8A" stroke="{O}" stroke-width="7"/>'
           f'<rect x="0" y="308" width="450" height="46" rx="18" fill="#A9749F" stroke="{O}" stroke-width="7"/>')
    for x in (40, 232):
        out += (f'<rect x="{x}" y="376" width="178" height="282" rx="16" fill="#9F6C99" stroke="{O}" stroke-width="5"/>'
                + star(x + 89, 505, 44, "#F8CE4A"))
    out += (f'<circle cx="198" cy="545" r="11" fill="#F8CE4A" stroke="{O}" stroke-width="4"/><circle cx="254" cy="545" r="11" fill="#F8CE4A" stroke="{O}" stroke-width="4"/>'
            f'<rect x="40" y="678" width="370" height="92" rx="14" fill="#9F6C99" stroke="{O}" stroke-width="5"/>'
            f'<rect x="190" y="714" width="70" height="20" rx="10" fill="#F8CE4A" stroke="{O}" stroke-width="4"/>')
    for x in (20, 396):
        out += f'<path d="M{x} 794 H{x + 34} L{x + 28} 904 H{x + 6}Z" fill="#7A4C77" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
    return out + _duck(105, 308) + block(330, 308, 80, "#F6B04A", "?") + ball(235, 272, 36)


def basket(front=True):
    """Cesto de peluches. Origem no centro da base."""
    if not front:
        return ('<ellipse cx="0" cy="6" rx="210" ry="22" fill="#2A160A" opacity="0.25"/>'
                f'<ellipse cx="0" cy="-130" rx="180" ry="34" fill="#8A5A2E" stroke="{O}" stroke-width="6"/>'
                f'<circle cx="-130" cy="-170" r="46" fill="#F7B6C8" stroke="{O}" stroke-width="5"/><ellipse cx="-150" cy="-230" rx="13" ry="36" fill="#F7B6C8" stroke="{O}" stroke-width="5"/>'
                f'<ellipse cx="-112" cy="-232" rx="13" ry="36" fill="#F7B6C8" stroke="{O}" stroke-width="5"/>'
                f'<circle cx="-146" cy="-172" r="5" fill="{O}"/><circle cx="-114" cy="-172" r="5" fill="{O}"/>'
                f'<circle cx="132" cy="-166" r="50" fill="#8FC8A8" stroke="{O}" stroke-width="5"/><circle cx="108" cy="-216" r="20" fill="#8FC8A8" stroke="{O}" stroke-width="5"/>'
                f'<circle cx="160" cy="-214" r="20" fill="#8FC8A8" stroke="{O}" stroke-width="5"/>'
                f'<circle cx="116" cy="-172" r="5" fill="{O}"/><circle cx="148" cy="-172" r="5" fill="{O}"/>')
    out = f'<path d="M-182 -130 Q0 -92 182 -130 L150 -6 Q0 20 -150 -6Z" fill="#D9A066" stroke="{O}" stroke-width="7" stroke-linejoin="round"/>'
    for i in range(-4, 5):
        out += f'<path d="M{i * 36} -108 L{i * 31} 2" stroke="#A9743F" stroke-width="8"/>'
    for y, hw in ((-70, 163), (-32, 155)):
        out += f'<path d="M{-hw} {y} Q0 {y + 36} {hw} {y}" fill="none" stroke="#EBC08A" stroke-width="11"/>'
    return out + f'<path d="M-184 -132 Q0 -90 184 -132" fill="none" stroke="{O}" stroke-width="28" stroke-linecap="round"/><path d="M-184 -132 Q0 -90 184 -132" fill="none" stroke="#E8B87C" stroke-width="17" stroke-linecap="round"/>'


# ---------- ursinhos ----------
ROSA, AZUL = "#EF6F9A", "#4F9BE0"


def laco(x, y, c, s=1.0, rot=0.0):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f}) scale({s:.2f})">'
            f'<path d="M0 0 L-38 -22 Q-48 0 -38 22Z M0 0 L38 -22 Q48 0 38 22Z" fill="{c}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            f'<circle r="12" fill="{c}" stroke="{O}" stroke-width="5"/><circle cx="-26" cy="-4" r="4.5" fill="#FFF6EA"/><circle cx="26" cy="-4" r="4.5" fill="#FFF6EA"/></g>')


def ursinho(bow=AZUL, mood="triste", tilt=0.0, arm=0.0, lado=1, po=0.0, bow_on=True):
    """Ursinho sentado, origem no centro da base, ~230 de altura. arm: braço do lado `lado` estendido (abraço)."""
    c, c2 = "#C98F5E", "#F2D3AC"
    o = f'stroke="{O}" stroke-width="6"'
    out = '<ellipse cx="0" cy="2" rx="86" ry="12" fill="#2A160A" opacity="0.2"/>'
    out += f'<ellipse cx="0" cy="-62" rx="58" ry="60" fill="{c}" {o}/><ellipse cx="0" cy="-54" rx="32" ry="36" fill="{c2}"/>'
    for s in (-1, 1):
        out += (f'<ellipse cx="{s * 48}" cy="-16" rx="30" ry="21" fill="{c}" {o}/><ellipse cx="{s * 52}" cy="-15" rx="14" ry="11" fill="{c2}"/>')
        a = arm if s == lado else 0.0
        out += (f'<g transform="translate({s * 44},-94) rotate({s * (24 - 112 * a):.0f})"><ellipse cx="0" cy="30" rx="19" ry="38" fill="{c}" {o}/></g>')
    out += f'<g transform="translate(0,-108) rotate({tilt:.1f})">'
    for s in (-1, 1):
        out += f'<circle cx="{s * 50}" cy="-96" r="25" fill="{c}" {o}/><circle cx="{s * 50}" cy="-96" r="11" fill="{c2}"/>'
    out += f'<ellipse cx="0" cy="-52" rx="68" ry="60" fill="{c}" {o}/><ellipse cx="0" cy="-30" rx="32" ry="25" fill="{c2}"/>'
    if mood == "feliz":
        out += f'<path d="M-37 -57 Q-26 -73 -15 -57 M15 -57 Q26 -73 37 -57" fill="none" stroke="{O}" stroke-width="6" stroke-linecap="round"/>'
        out += f'<path d="M-15 -25 Q0 -2 15 -25Z" fill="#C2414E" stroke="{O}" stroke-width="4" stroke-linejoin="round"/>'
    else:
        out += (f'<circle cx="-26" cy="-60" r="9" fill="{O}"/><circle cx="26" cy="-60" r="9" fill="{O}"/>'
                '<circle cx="-23" cy="-63" r="3" fill="#FFF"/><circle cx="29" cy="-63" r="3" fill="#FFF"/>')
        if mood == "triste":
            out += (f'<path d="M-40 -74 L-18 -84 M40 -74 L18 -84" stroke="{O}" stroke-width="5" stroke-linecap="round"/>'
                    f'<path d="M-11 -15 Q0 -25 11 -15" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>')
        else:
            out += f'<path d="M-11 -20 Q0 -10 11 -20" fill="none" stroke="{O}" stroke-width="4" stroke-linecap="round"/>'
    out += f'<ellipse cx="0" cy="-39" rx="12" ry="8" fill="{O}"/>'
    out += '<ellipse cx="-46" cy="-34" rx="11" ry="7" fill="#F29A90" opacity="0.7"/><ellipse cx="46" cy="-34" rx="11" ry="7" fill="#F29A90" opacity="0.7"/></g>'
    if bow_on:
        out += laco(0, -107, bow, 0.95)
    if po > 0.01:
        out += f'<g opacity="{po:.2f}"><ellipse cx="0" cy="-110" rx="86" ry="118" fill="#B8B4BE" opacity="0.38"/>'
        for i in range(15):
            x, y = ((i * 53) % 130) - 65, -12 - (i * 71) % 205
            r = 13 + i % 4 * 5
            out += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#BDB9C4" opacity="0.92"/><circle cx="{x + r * 0.7:.0f}" cy="{y - 5}" r="{r * 0.6:.0f}" fill="#D4D0DA" opacity="0.9"/>'
        out += '<path d="M-78 -150 q-22 -8 -30 8 M70 -60 q26 -4 30 14 M40 -226 q14 -20 32 -12" fill="none" stroke="#D4D0DA" stroke-width="5" stroke-linecap="round"/></g>'
    return out


# ---------- a caixa dos dois ----------
BOX_X, BOX_Y = 1500, 912
SLOT_L, SLOT_R = -106, 106      # centros dos lugares


def pairbox_back():
    o = f'stroke="{O}" stroke-width="7" stroke-linejoin="round"'
    out = (f'<ellipse cx="0" cy="6" rx="260" ry="22" fill="#2A160A" opacity="0.25"/>'
           f'<rect x="-230" y="-330" width="460" height="330" rx="22" fill="#4E8C8A" {o}/>')
    for x in (SLOT_L, SLOT_R):
        out += (f'<rect x="{x - 96}" y="-308" width="192" height="270" rx="80" fill="#F6E3C2" stroke="{O}" stroke-width="5"/>'
                # contorno de ursinho em cada lugar
                f'<g fill="none" stroke="#C9A87C" stroke-width="5" stroke-dasharray="12 12"><circle cx="{x}" cy="-195" r="62"/>'
                f'<circle cx="{x - 48}" cy="-246" r="22"/><circle cx="{x + 48}" cy="-246" r="22"/><ellipse cx="{x}" cy="-100" rx="58" ry="52"/></g>')
    return out


def pairbox_front():
    o = f'stroke="{O}" stroke-width="7" stroke-linejoin="round"'
    return (f'<rect x="-244" y="-44" width="488" height="64" rx="16" fill="#5FA3A0" {o}/>'
            f'<rect x="-120" y="-34" width="240" height="44" rx="12" fill="#FFF4DC" stroke="{O}" stroke-width="4"/>'
            f'<text x="0" y="-1" font-family="{FONT}" font-weight="bold" font-size="30" fill="#6B2E1E" text-anchor="middle">SEMPRE DOIS</text>'
            + star(-182, -12, 20) + star(182, -12, 20))


def heart(x, y, s, op=1.0, c="#F06A8A"):
    if op <= 0.01:
        return ""
    return (f'<path transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{op:.2f}" d="M0 -8 C-22 -34 -48 -6 0 28 C48 -6 22 -34 0 -8Z" '
            f'fill="{c}" stroke="{O}" stroke-width="4" stroke-linejoin="round"/>')


# ---------- luz ----------
def light(t, manha, lamps, apagada):
    """apagada: 0 loja aberta (clara), 1 luz da loja desligada (noite)."""
    out = ""
    dark = apagada * (1 - manha)
    if dark > 0.01:
        out += (f'<defs><radialGradient id="br_noite" gradientUnits="userSpaceOnUse" cx="960" cy="640" r="1300">'
                f'<stop offset="0" stop-color="#0E1440" stop-opacity="{0.15 * dark:.2f}"/>'
                f'<stop offset="1" stop-color="#0A0C2A" stop-opacity="{0.50 * dark:.2f}"/></radialGradient>'
                f'<linearGradient id="br_luar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFD4FF" stop-opacity="{0.20 * dark:.2f}"/>'
                '<stop offset="1" stop-color="#BFD4FF" stop-opacity="0.03"/></linearGradient></defs>'
                f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#br_noite)"/>'
                '<path d="M660 330 H1160 L1000 1040 H330Z" fill="url(#br_luar)"/>')
    if apagada < 0.99:
        out += f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#FFD08A" opacity="{0.12 * (1 - apagada):.2f}"/>'
    for i, ((x, y), k) in enumerate(zip(LAMP_POS, lamps)):
        k *= 1 - 0.8 * manha
        if k <= 0.01:
            continue
        fl = 1 + 0.03 * math.sin(t * 2.7 + i * 2)
        out += (f'<defs><radialGradient id="br_q{i}"><stop offset="0" stop-color="#FFC66A" stop-opacity="{0.42 * k * fl:.2f}"/>'
                '<stop offset="1" stop-color="#FFB05A" stop-opacity="0"/></radialGradient>'
                f'<linearGradient id="br_c{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE29A" stop-opacity="{0.24 * k:.2f}"/>'
                '<stop offset="1" stop-color="#FFE29A" stop-opacity="0.02"/></linearGradient></defs>'
                f'<circle cx="{x}" cy="{y + 40}" r="230" fill="url(#br_q{i})"/>'
                f'<path d="M{x - 40} {y + 22} H{x + 40} L{x + 270} 960 H{x - 270}Z" fill="url(#br_c{i})"/>'
                f'<ellipse cx="{x}" cy="940" rx="270" ry="80" fill="url(#br_q{i})" opacity="0.6"/>')
    if manha > 0.01:
        out += (f'<defs><linearGradient id="br_raio" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFE7A0" stop-opacity="{0.38 * manha:.2f}"/>'
                '<stop offset="1" stop-color="#FFE7A0" stop-opacity="0"/></linearGradient></defs>'
                f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="#FFB87A" opacity="{0.07 * manha:.2f}"/>')
        for dx, w in ((0, 130), (180, 80), (320, 120)):
            out += f'<path d="M{660 + dx} 260 H{660 + dx + w} L{1250 + dx + 2 * w} 1080 H{950 + dx}Z" fill="url(#br_raio)"/>'
    # pó a flutuar
    for i in range(24):
        u = (t * 0.03 + i * 0.137) % 1
        x = 180 + (i * 211) % 1600 + 24 * math.sin(t * 0.7 + i)
        y = 930 - 700 * u
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{2 + i % 3}" fill="{"#FFF2C0" if i % 2 else "#CFE0FF"}" opacity="{0.55 * math.sin(math.pi * u):.2f}"/>'
    return out


# ---------- debaixo do armário ----------
def under_bg(t):
    out = ('<defs><linearGradient id="un_fundo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#241830"/>'
           '<stop offset="1" stop-color="#4A3550"/></linearGradient>'
           '<linearGradient id="un_chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A3A30"/>'
           '<stop offset="1" stop-color="#9A6A48"/></linearGradient></defs>'
           f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#un_fundo)"/>'
           f'<rect x="-200" y="760" width="{W + 400}" height="520" fill="url(#un_chao)"/>')
    for y in (800, 860, 940, 1050):
        out += f'<line x1="-200" y1="{y}" x2="{W + 200}" y2="{y}" stroke="#3A241C" stroke-width="4" opacity="0.6"/>'
    for i in range(-9, 10):
        out += f'<line x1="{960 + i * 150}" y1="762" x2="{960 + i * 300}" y2="1200" stroke="#3A241C" stroke-width="4" opacity="0.6"/>'
    # barriga do armário (teto) e pernas
    out += (f'<path d="M-200 -200 H{W + 200} V200 H-200Z" fill="#6C4569" stroke="{O}" stroke-width="9"/>'
            f'<rect x="-200" y="200" width="{W + 400}" height="46" fill="#7A4C77" stroke="{O}" stroke-width="7"/>')
    for x in (120, 640, 1160, 1680):
        out += f'<line x1="{x}" y1="0" x2="{x}" y2="196" stroke="#4E2F4C" stroke-width="8"/><circle cx="{x + 60}" cy="150" r="9" fill="#B9AFC0" stroke="{O}" stroke-width="4"/>'
    for x in (40, 1810):
        out += f'<path d="M{x} 240 H{x + 100} L{x + 82} 790 H{x + 18}Z" fill="#5C3A5A" stroke="{O}" stroke-width="8" stroke-linejoin="round"/>'
    # teia
    out += '<g stroke="#D8D0E8" stroke-width="2.5" fill="none" opacity="0.45"><path d="M1810 250 L1610 262 M1810 250 L1660 380 M1810 250 L1790 455"/><path d="M1670 258 Q1700 310 1710 340 Q1750 355 1795 372 M1730 255 Q1750 285 1753 305 Q1775 312 1800 318"/></g>'
    # coisas perdidas
    out += (f'<circle cx="420" cy="800" r="26" fill="#7FA8E0" stroke="{O}" stroke-width="5"/><circle cx="412" cy="793" r="7" fill="#FFF" opacity="0.7"/>'
            + star(690, 790, 30, "#C9A84A", 0.3) + block(1700, 830, 66, "#7FBF8E", "Z")
            + f'<g transform="translate(980,780)"><circle r="28" fill="#C9575A" stroke="{O}" stroke-width="5"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="4.5" fill="{O}"/>' for a in (-8, 8) for b in (-8, 8)) + '</g>')
    for i, (x, y, s) in enumerate(((250, 880, 1.0), (760, 820, 0.7), (1580, 960, 1.2), (1150, 790, 0.6), (130, 1010, 0.8))):
        out += dust(x + 4 * math.sin(t * 1.3 + i), y, s)
    return out


def dust(x, y, s=1.0, op=1.0):
    out = f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{op:.2f}">'
    for a, b, r in ((-30, 0, 26), (0, -14, 34), (32, 2, 24), (6, 8, 28)):
        out += f'<circle cx="{a}" cy="{b}" r="{r}" fill="#A8A2B4" opacity="0.8"/>'
    return out + '<path d="M-52 -16 q-16 -8 -22 4 M46 -18 q16 -14 24 -2 M4 -48 q4 -16 18 -14" fill="none" stroke="#A8A2B4" stroke-width="4" stroke-linecap="round"/></g>'


def under_light(t, ax, ay):
    """Escuridão com o clarão da antena em (ax, ay) e um foco para a direita."""
    fl = 1 + 0.03 * math.sin(t * 5)
    return (f'<defs><radialGradient id="un_esc" gradientUnits="userSpaceOnUse" cx="{ax + 420:.0f}" cy="720" r="{1150 * fl:.0f}">'
            '<stop offset="0" stop-color="#0A0718" stop-opacity="0"/><stop offset="0.45" stop-color="#0A0718" stop-opacity="0.18"/>'
            '<stop offset="1" stop-color="#0A0718" stop-opacity="0.72"/></radialGradient>'
            '<radialGradient id="un_ant"><stop offset="0" stop-color="#9FE8FF" stop-opacity="0.5"/><stop offset="1" stop-color="#9FE8FF" stop-opacity="0"/></radialGradient>'
            '<linearGradient id="un_foco" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFF0B8" stop-opacity="0.32"/>'
            '<stop offset="1" stop-color="#FFF0B8" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="-200" y="-200" width="{W + 400}" height="{H + 400}" fill="url(#un_esc)"/>'
            f'<circle cx="{ax:.0f}" cy="{ay:.0f}" r="170" fill="url(#un_ant)"/>'
            f'<path d="M{ax:.0f} {ay:.0f} L{ax + 1000:.0f} 560 L{ax + 1000:.0f} 990Z" fill="url(#un_foco)"/>')
