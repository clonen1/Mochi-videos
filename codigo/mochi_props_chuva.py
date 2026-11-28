"""Sótão com janela redonda e adereços de 'Chuva' (1920x1080).

Luz: `noite` 0..1 (fim de tarde -> noite), `manha` 0..1 (noite -> manhã), `lampada` 0..1, `chuva` 0..1.
"""
import math

from mochi_longo import FONT, H, W, clamp

O = "#4A2A14"
WX, WY, WR = 960, 430, 300        # janela redonda
FLOOR = 790


def mix(c1, c2, u):
    u = clamp(u)
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (c1, c2))
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


def mix3(c, noite, manha):
    return mix(mix(c[0], c[1], noite), c[2], manha)


# ---------- janela ----------
def window(t, noite, manha, chuva, lua=0.0):
    top = mix3(("#7C8BA8", "#141C3A", "#8FC8EE"), noite, manha)
    mid = mix3(("#B9A9B4", "#26315A", "#FFD9B0"), noite, manha)
    low = mix3(("#E8BE9A", "#35406A", "#FFF0C4"), noite, manha)
    h1 = mix3(("#6E8890", "#1D2A48", "#9CCB96"), noite, manha)
    h2 = mix3(("#4F6E6C", "#16213A", "#6FAE72"), noite, manha)
    leaf = mix3(("#3F5C52", "#101A30", "#4C8F55"), noite, manha)
    out = (f'<defs><linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/>'
           f'<stop offset="0.6" stop-color="{mid}"/><stop offset="1" stop-color="{low}"/></linearGradient>'
           f'<clipPath id="vidro"><circle cx="{WX}" cy="{WY}" r="{WR}"/></clipPath></defs>'
           f'<circle cx="{WX}" cy="{WY}" r="{WR + 48}" fill="#2E1A0C" opacity="0.18"/>'
           f'<g clip-path="url(#vidro)"><rect x="{WX - WR}" y="{WY - WR}" width="{2 * WR}" height="{2 * WR}" fill="url(#ceu)"/>')
    if lua > 0.01:
        for i in range(14):
            sx, sy = WX - 250 + (i * 137) % 500, WY - 250 + (i * 89) % 280
            out += f'<circle cx="{sx}" cy="{sy}" r="{2.5 + i % 3}" fill="#FFF6D0" opacity="{lua * (0.55 + 0.45 * math.sin(t * 2 + i)):.2f}"/>'
        mx = WX - 200 + 130 * lua
        my = WY - 40 - 130 * lua
        for r, op in ((84, 0.07), (66, 0.1), (53, 0.16)):
            out += f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="{r}" fill="#FFF3C4" opacity="{op * lua:.2f}"/>'
        out += (f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="40" fill="#FFF3C4" opacity="{lua:.2f}"/>'
                f'<circle cx="{mx - 12:.0f}" cy="{my - 8:.0f}" r="8" fill="#E8D9A0" opacity="{lua:.2f}"/>')
    if manha > 0.01:
        sy = WY + 170 - 270 * manha
        for r, op in ((150, 0.12), (110, 0.18), (80, 0.3)):
            out += f'<circle cx="{WX - 120}" cy="{sy:.0f}" r="{r}" fill="#FFF3B0" opacity="{op * manha:.2f}"/>'
        out += f'<circle cx="{WX - 120}" cy="{sy:.0f}" r="56" fill="#FFF6C8" opacity="{manha:.2f}"/>'
    # nuvens
    cc = mix3(("#8D93AC", "#2A335A", "#FFFFFF"), noite, manha)
    cop = (0.85 - 0.6 * lua) * (1 - 0.25 * manha)
    for i, (cx, cy, s) in enumerate([(760, 220, 1.1), (1090, 175, 0.9), (1010, 330, 0.8), (780, 390, 0.6)]):
        x = (cx - 560 + t * (7 + i * 2)) % 800 + 560
        out += (f'<g transform="translate({x:.0f},{cy}) scale({s})" fill="{cc}" opacity="{cop * (1 - 0.35 * (i == 3)):.2f}"><ellipse rx="120" ry="30"/>'
                '<ellipse cx="-45" cy="-20" rx="56" ry="36"/><ellipse cx="34" cy="-28" rx="62" ry="42"/></g>')
    # colinas e árvore
    out += (f'<path d="M640 590 Q770 490 900 560 Q1040 470 1180 540 Q1240 515 1300 550 L1300 760 L640 760Z" fill="{h1}"/>'
            f'<path d="M640 650 Q800 570 960 630 Q1120 575 1300 625 L1300 760 L640 760Z" fill="{h2}"/>')
    sw = 7 * math.sin(t * 1.1)
    out += f'<path d="M705 760 Q712 620 694 540" stroke="{leaf}" stroke-width="22" fill="none" stroke-linecap="round"/>'
    for i, (cx, cy, r) in enumerate([(660, 520, 70), (735, 500, 62), (700, 450, 66), (760, 560, 48), (645, 585, 52)]):
        out += f'<circle cx="{cx + sw * (1 - i * 0.12):.1f}" cy="{cy}" r="{r}" fill="{leaf}"/>'
    # chuva
    if chuva > 0.01:
        col = mix("#E8F2FF", "#AFC6F0", noite)
        for i in range(90):
            sp = 620 + (i * 37) % 260
            x = WX - 340 + (i * 79.7) % 680
            y = WY - 340 + (i * 131.3 + t * sp) % 680
            ln = 22 + i % 4 * 7
            out += (f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x - ln * 0.18:.0f}" y2="{y + ln:.0f}" stroke="{col}" stroke-width="{2 + i % 2}" '
                    f'stroke-linecap="round" opacity="{(0.25 + 0.3 * (i % 3) / 2) * chuva:.2f}"/>')
    # gotas paradas e a escorrer no vidro
    wetness = max(chuva, 0.9 * manha)
    for i in range(34):
        x = WX - 270 + (i * 163.3) % 540
        y = WY - 270 + (i * 97.7) % 540
        if i % 5 == 0 and chuva > 0.01:
            u = (t * 0.12 + i * 0.173) % 1
            y = WY - 250 + 500 * u
            out += (f'<line x1="{x:.0f}" y1="{y - 50:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="#FFFFFF" stroke-width="3" opacity="{0.28 * chuva:.2f}"/>')
        r = 4 + i % 4 * 1.6
        out += (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r * 0.8:.1f}" ry="{r:.1f}" fill="#DDEEFF" opacity="{0.42 * wetness:.2f}"/>'
                f'<circle cx="{x - r * 0.25:.0f}" cy="{y - r * 0.35:.0f}" r="{r * 0.28:.1f}" fill="#FFFFFF" opacity="{0.9 * wetness:.2f}"/>')
        if manha > 0.5 and i % 6 == 2:
            k = max(0.0, math.sin(t * 2.2 + i))
            out += (f'<path transform="translate({x:.0f},{y:.0f}) scale({0.8 * k:.2f})" d="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20Z" fill="#FFFFFF"/>')
    out += (f'<path d="M{WX - 230} {WY - 60} Q{WX - 190} {WY - 200} {WX - 60} {WY - 245}" stroke="#FFFFFF" stroke-width="18" fill="none" '
            'stroke-linecap="round" opacity="0.18"/></g>')
    return out


def window_frame():
    wood = "#8A5230"
    out = ""
    for d, w, c in ((f"M{WX} {WY - WR} V{WY + WR}", 18, wood), (f"M{WX - WR} {WY} H{WX + WR}", 18, wood)):
        out += (f'<path d="{d}" stroke="{O}" stroke-width="{w + 8}"/><path d="{d}" stroke="{c}" stroke-width="{w}"/>')
    out += (f'<circle cx="{WX}" cy="{WY}" r="{WR + 16}" fill="none" stroke="{O}" stroke-width="44"/>'
            f'<circle cx="{WX}" cy="{WY}" r="{WR + 16}" fill="none" stroke="#A5663C" stroke-width="32"/>'
            f'<circle cx="{WX}" cy="{WY}" r="{WR + 24}" fill="none" stroke="#C98A58" stroke-width="6" opacity="0.8"/>'
            f'<circle cx="{WX}" cy="{WY}" r="18" fill="#A5663C" stroke="{O}" stroke-width="5"/>')
    for i in range(8):
        a = math.pi / 8 + i * math.pi / 4
        out += f'<circle cx="{WX + math.cos(a) * (WR + 16):.0f}" cy="{WY + math.sin(a) * (WR + 16):.0f}" r="6" fill="#5A3318"/>'
    # parapeito
    out += (f'<rect x="{WX - 250}" y="{WY + WR + 22}" width="500" height="30" rx="10" fill="#B97848" stroke="{O}" stroke-width="6"/>'
            f'<rect x="{WX - 230}" y="{WY + WR + 28}" width="460" height="7" rx="3" fill="#DDA06C" opacity="0.8"/>')
    return out


# ---------- sótão ----------
def _wall():
    out = ('<defs><linearGradient id="parede" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7F93AC"/>'
           '<stop offset="1" stop-color="#A9B3BE"/></linearGradient>'
           '<linearGradient id="telhado" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E4026"/>'
           '<stop offset="1" stop-color="#A86C43"/></linearGradient>'
           '<linearGradient id="chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8D5A36"/>'
           '<stop offset="1" stop-color="#C08A5A"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#parede)"/>')
    for x in range(40, W, 120):
        out += f'<line x1="{x}" y1="0" x2="{x}" y2="{FLOOR}" stroke="#6F819A" stroke-width="3" opacity="0.45"/>'
    return out


def _roof():
    out = ""
    for side in (1, -1):
        g = "" if side == 1 else f' transform="translate({W},0) scale(-1,1)"'
        out += f'<g{g}><path d="M0 0 H640 L0 520 Z" fill="url(#telhado)"/>'
        for k in range(1, 6):
            f = k / 6
            out += f'<line x1="{640 * f:.0f}" y1="0" x2="0" y2="{520 * f:.0f}" stroke="#4A2A14" stroke-width="4" opacity="0.5"/>'
        out += (f'<path d="M640 -6 L692 -6 L0 556 L0 514 Z" fill="#7A4728" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
                '<path d="M662 2 L6 536" stroke="#B47A4C" stroke-width="7" opacity="0.7"/></g>')
    return out


def _floor():
    out = (f'<rect y="{FLOOR}" width="{W}" height="{H - FLOOR}" fill="url(#chao)"/>'
           f'<rect y="{FLOOR - 22}" width="{W}" height="26" fill="#7A4728" stroke="{O}" stroke-width="5"/>')
    for i in range(-8, 9):
        out += f'<line x1="{960 + i * 150}" y1="{FLOOR + 4}" x2="{960 + i * 290}" y2="{H}" stroke="#6B4023" stroke-width="3" opacity="0.65"/>'
    # tapete redondo entrançado
    for rx, ry, c in ((640, 118, "#B5534A"), (580, 104, "#E8C08A"), (500, 87, "#C96A55"), (390, 66, "#F0D6A8"), (260, 43, "#B5534A")):
        out += f'<ellipse cx="960" cy="940" rx="{rx}" ry="{ry}" fill="{c}" stroke="{O}" stroke-width="3"/>'
    return out


def _books(x, y):
    out = ""
    yy = y
    for w, h, c, dx in ((190, 34, "#4F7A8C", 0), (170, 30, "#C25A4A", 14), (180, 28, "#E0B45A", -6), (140, 32, "#6E8F62", 10)):
        yy -= h
        out += (f'<rect x="{x + dx - w / 2:.0f}" y="{yy}" width="{w}" height="{h}" rx="6" fill="{c}" stroke="{O}" stroke-width="5"/>'
                f'<rect x="{x + dx + w / 2 - 26:.0f}" y="{yy + 6}" width="18" height="{h - 12}" fill="#FBEBD0"/>')
    return out


def _trunk(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="2" rx="190" ry="18" fill="#2A160A" opacity="0.2"/>'
            f'<rect x="-170" y="-150" width="340" height="150" rx="16" fill="#8E5532" stroke="{O}" stroke-width="6"/>'
            f'<path d="M-170 -150 Q-170 -214 -110 -214 H110 Q170 -214 170 -150 Z" fill="#A5663C" stroke="{O}" stroke-width="6"/>'
            f'<rect x="-112" y="-212" width="26" height="212" fill="#D9A94E" stroke="{O}" stroke-width="4"/>'
            f'<rect x="86" y="-212" width="26" height="212" fill="#D9A94E" stroke="{O}" stroke-width="4"/>'
            f'<rect x="-22" y="-162" width="44" height="44" rx="8" fill="#E8C266" stroke="{O}" stroke-width="5"/>'
            # manta dobrada por cima
            f'<path d="M-82 -226 Q-20 -246 62 -224 L70 -118 Q30 -104 4 -120 Q-40 -100 -76 -118 Z" fill="#6F8FB8" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M-78 -190 Q-10 -204 66 -188 M-77 -156 Q-10 -170 68 -154" stroke="#F3E3C8" stroke-width="9" fill="none"/></g>')


def _shelf(x, y):
    out = (f'<rect x="{x - 150}" y="{y}" width="300" height="18" rx="7" fill="#A5663C" stroke="{O}" stroke-width="5"/>'
           f'<path d="M{x - 120} {y + 18} l0 36 l36 -36 M{x + 120} {y + 18} l0 36 l-36 -36" fill="none" stroke="{O}" stroke-width="7" stroke-linejoin="round"/>')
    for dx, w, h, c in ((-122, 34, 92, "#C25A4A"), (-84, 28, 104, "#E0B45A"), (-52, 32, 84, "#4F7A8C")):
        out += f'<rect x="{x + dx}" y="{y - h}" width="{w}" height="{h}" rx="5" fill="{c}" stroke="{O}" stroke-width="5"/>'
    for dx, c in ((34, "#F3B36A"), (100, "#BFA3F0")):
        out += (f'<rect x="{x + dx - 26}" y="{y - 70}" width="52" height="70" rx="14" fill="#DCEAF2" opacity="0.85" stroke="{O}" stroke-width="5"/>'
                f'<rect x="{x + dx - 18}" y="{y - 38}" width="36" height="32" rx="9" fill="{c}"/>'
                f'<rect x="{x + dx - 20}" y="{y - 84}" width="40" height="16" rx="5" fill="#8A5230" stroke="{O}" stroke-width="4"/>')
    return out


def _cushion(x, y, w, h, c, c2):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="{h * 0.45:.0f}" rx="{w * 0.55:.0f}" ry="12" fill="#2A160A" opacity="0.2"/>'
            f'<path d="M{-w / 2} {-h / 2} Q0 {-h * 0.28} {w / 2} {-h / 2} Q{w * 0.4} 0 {w / 2} {h / 2} Q0 {h * 0.32} {-w / 2} {h / 2} Q{-w * 0.4} 0 {-w / 2} {-h / 2}Z" '
            f'fill="{c}" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            f'<circle r="12" fill="{c2}" stroke="{O}" stroke-width="4"/></g>')


LAMP_X = 1690
LAMP_Y = 470


def lamp_body(on, puxao=0.0):
    shade = mix("#C9A878", "#FFD983", on)
    cord = 42 * puxao
    out = (f'<ellipse cx="{LAMP_X}" cy="906" rx="86" ry="18" fill="#6B4023" stroke="{O}" stroke-width="5"/>'
           f'<rect x="{LAMP_X - 9}" y="{LAMP_Y + 30}" width="18" height="{874 - LAMP_Y}" fill="#8A6A3A" stroke="{O}" stroke-width="4"/>'
           f'<line x1="{LAMP_X - 62}" y1="{LAMP_Y + 56}" x2="{LAMP_X - 62}" y2="{LAMP_Y + 150 + cord:.0f}" stroke="{O}" stroke-width="5"/>'
           f'<circle cx="{LAMP_X - 62}" cy="{LAMP_Y + 162 + cord:.0f}" r="13" fill="#E8C266" stroke="{O}" stroke-width="4"/>')
    if on > 0.01:
        out += f'<ellipse cx="{LAMP_X}" cy="{LAMP_Y + 62}" rx="84" ry="20" fill="#FFF6C8" opacity="{on:.2f}"/>'
    out += (f'<path d="M{LAMP_X - 62} {LAMP_Y - 72} H{LAMP_X + 62} L{LAMP_X + 108} {LAMP_Y + 56} H{LAMP_X - 108} Z" fill="{shade}" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M{LAMP_X - 92} {LAMP_Y + 34} H{LAMP_X + 92}" stroke="#C96A55" stroke-width="10"/>')
    return out


def _garland_pts():
    pts = []
    for side in (1, -1):
        for k in range(11):
            f = (k + 0.5) / 11
            x = 668 - 650 * f
            y = 14 + 532 * f + 26 * abs(math.sin(f * math.pi * 3))
            pts.append((x if side == 1 else W - x, y))
    return pts


def garland(t, on):
    pts = _garland_pts()
    out = ""
    for half in (pts[:11], pts[11:]):
        out += '<polyline points="' + " ".join(f"{x:.0f},{y - 8:.0f}" for x, y in half) + '" fill="none" stroke="#3A2414" stroke-width="3"/>'
    for i, (x, y) in enumerate(pts):
        c = ["#FFE08A", "#FFC27A", "#FFF1C0"][i % 3]
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{mix("#C9B89A", c, on)}" stroke="{O}" stroke-width="3"/>'
    return out


def garland_glow(t, on):
    if on <= 0.01:
        return ""
    out = ""
    for i, (x, y) in enumerate(_garland_pts()):
        k = on * (0.85 + 0.15 * math.sin(t * 2.2 + i * 1.3))
        for r, op in ((30, 0.07), (19, 0.12)):
            out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#FFD98A" opacity="{op * k:.2f}"/>'
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="#FFF3C4" opacity="{k:.2f}"/>'
    return out


STOOL_X, STOOL_TOP = 1300, 862


def stool():
    x, y = STOOL_X, STOOL_TOP
    return (f'<ellipse cx="{x}" cy="936" rx="128" ry="15" fill="#2A160A" opacity="0.2"/>'
            f'<path d="M{x - 76} {y + 10} L{x - 96} 932 M{x + 76} {y + 10} L{x + 96} 932 M{x} {y + 10} V926" stroke="{O}" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M{x - 76} {y + 10} L{x - 96} 932 M{x + 76} {y + 10} L{x + 96} 932 M{x} {y + 10} V926" stroke="#A5663C" stroke-width="16" stroke-linecap="round"/>'
            f'<rect x="{x - 112}" y="{y - 6}" width="224" height="30" rx="14" fill="#C98A58" stroke="{O}" stroke-width="6"/>')


def room(t, noite, manha, chuva, lampada, lua=0.0, puxao=0.0):
    return (_wall() + window(t, noite, manha, chuva, lua) + window_frame() + _roof() + garland(t, lampada) + _floor()
            + _shelf(330, 600) + _trunk(240, 905) + _cushion(1850, 905, 210, 110, "#7E9C6E", "#F3E3C8")
            + _cushion(1480, 842, 150, 92, "#D9854F", "#F3E3C8") + lamp_body(lampada, puxao))


def light(t, noite, manha, lampada):
    """Camada de luz por cima de tudo (cena e personagens)."""
    out = ""
    dusk = 0.10 * (1 - noite) * (1 - manha)
    if dusk > 0.01:
        out += f'<rect width="{W}" height="{H}" fill="#4A4470" opacity="{dusk:.2f}"/>'
    dark = noite * (1 - manha)
    if dark > 0.01:
        cx, cy = (LAMP_X - 330, 640)
        edge = 0.68 - 0.1 * lampada
        centre = 0.5 - 0.46 * lampada
        out += (f'<defs><radialGradient id="escuro" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="1350">'
                f'<stop offset="0" stop-color="#0D1030" stop-opacity="{centre * dark:.2f}"/>'
                f'<stop offset="0.3" stop-color="#0D1030" stop-opacity="{(centre + 0.07) * dark:.2f}"/>'
                f'<stop offset="1" stop-color="#0D1030" stop-opacity="{edge * dark:.2f}"/></radialGradient></defs>'
                f'<rect width="{W}" height="{H}" fill="url(#escuro)"/>')
    warm = lampada * (1 - 0.8 * manha)
    if warm > 0.01:
        fl = 1 + 0.025 * math.sin(t * 3.1)
        out += (f'<defs><radialGradient id="quente"><stop offset="0" stop-color="#FFC15A" stop-opacity="{0.34 * warm * fl:.2f}"/>'
                '<stop offset="0.55" stop-color="#FF9E4A" stop-opacity="0.08"/><stop offset="1" stop-color="#FF9E4A" stop-opacity="0"/></radialGradient>'
                f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE29A" stop-opacity="{0.30 * warm:.2f}"/>'
                '<stop offset="1" stop-color="#FFE29A" stop-opacity="0"/></linearGradient></defs>'
                f'<ellipse cx="{LAMP_X - 180}" cy="620" rx="{820 * (0.4 + 0.6 * warm):.0f}" ry="560" fill="url(#quente)"/>'
                f'<path d="M{LAMP_X - 100} {LAMP_Y + 60} H{LAMP_X + 100} L{LAMP_X + 230} 960 H{LAMP_X - 260} Z" fill="url(#cone)"/>')
    if manha > 0.01:
        out += (f'<defs><linearGradient id="raio" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0B0" stop-opacity="{0.27 * manha:.2f}"/>'
                '<stop offset="1" stop-color="#FFF0B0" stop-opacity="0"/></linearGradient></defs>')
        for dx, w in ((0, 120), (170, 80), (300, 140)):
            out += f'<path d="M{760 + dx} 230 L{760 + dx + w} 210 L{1380 + dx + w * 1.7:.0f} 1080 L{1080 + dx} 1080 Z" fill="url(#raio)"/>'
        for i in range(26):
            u = (t * 0.045 + i * 0.131) % 1
            x = 850 + (i * 97) % 640 + 20 * math.sin(t * 0.8 + i)
            y = 960 - 640 * u
            out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{3 + i % 3}" fill="#FFF6C8" opacity="{manha * math.sin(math.pi * u) * 0.8:.2f}"/>'
    out += garland_glow(t, lampada * (1 - 0.7 * manha))
    return out


# ---------- adereços da história ----------
def drop(x, y, s=1.0, happy_glint=True):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})"><circle r="40" fill="#FFFFFF" opacity="0.18"/>'
            '<path d="M0 -32 Q22 -2 22 12 A22 22 0 0 1 -22 12 Q-22 -2 0 -32Z" fill="#9FD6FA" stroke="#2F6C9E" stroke-width="5" stroke-linejoin="round"/>'
            '<ellipse cx="-8" cy="8" rx="5" ry="9" fill="#FFFFFF"/></g>')


def box_back(w=1.0):
    """Caixa de cartão pequena (origem no centro da base). Metade de trás: interior e abas."""
    return ('<ellipse cx="0" cy="4" rx="150" ry="15" fill="#2A160A" opacity="0.2"/>'
            f'<path d="M-104 -112 L104 -112 L90 -132 L-90 -132 Z" fill="#8A5A2E" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>')


def box_front(bulge=0.0):
    b = 36 * bulge
    return (f'<path d="M-104 -112 L104 -112 Q{108 + b:.0f} -56 104 0 L-104 0 Q{-108 - b:.0f} -56 -104 -112Z" fill="#D9A465" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-104 -112 L-148 {-96 + b * 0.4:.0f} L-128 {-64 + b * 0.4:.0f} L-102 -86Z M104 -112 L148 {-96 + b * 0.4:.0f} L128 {-64 + b * 0.4:.0f} L102 -86Z" fill="#E8B878" stroke="{O}" stroke-width="5" stroke-linejoin="round"/>'
            '<rect x="-17" y="-112" width="34" height="112" fill="#F0CE96" opacity="0.8"/>'
            f'<text x="62" y="-32" font-family="{FONT}" font-weight="bold" font-size="26" fill="#8A5A2E" text-anchor="middle">XS</text>')


def box_flat(u):
    """Caixa rebentada: espalma-se no chão."""
    s = 0.7 + 0.3 * clamp(u * 3)
    return (f'<g transform="scale({s:.2f})"><path d="M-250 -6 L-110 -34 L110 -34 L250 -6 L170 22 L40 8 L-40 24 L-180 14Z" fill="#D9A465" stroke="{O}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-110 -34 L-60 12 M110 -34 L62 10" stroke="{O}" stroke-width="4"/>'
            '<rect x="-18" y="-33" width="36" height="46" fill="#F0CE96" opacity="0.8"/></g>')


def yarn(x, y, r=52, rot=0.0):
    out = (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f})"><circle r="{r}" fill="#5FA8B8" stroke="{O}" stroke-width="5"/>'
           f'<circle cx="{-r * 0.3:.0f}" cy="{-r * 0.3:.0f}" r="{r * 0.32:.0f}" fill="#9BD3DC" opacity="0.55"/>')
    for k in (-0.55, -0.15, 0.25, 0.62):
        out += (f'<path d="M{-r * 0.84:.0f} {r * k * 0.8:.0f} Q0 {r * (k + 0.55):.0f} {r * 0.84:.0f} {r * k * 0.5:.0f}" fill="none" '
                'stroke="#2F6E7E" stroke-width="4" stroke-linecap="round"/>')
    out += f'<path d="M{-r * 0.5:.0f} {-r * 0.82:.0f} Q{r * 0.55:.0f} 0 {-r * 0.15:.0f} {r * 0.95:.0f}" fill="none" stroke="#C6ECF2" stroke-width="4"/></g>'
    return out


def thread(d, k=1.0, w=9):
    if k <= 0.01:
        return ""
    dash = f' stroke-dasharray="{k * 1400:.0f} 3000"'
    return (f'<path d="{d}" fill="none" stroke="{O}" stroke-width="{w + 6}" stroke-linecap="round"{dash}/>'
            f'<path d="{d}" fill="none" stroke="#6FBAC9" stroke-width="{w}" stroke-linecap="round"{dash}/>')


def wraps(x, y, k):
    """Fio enrolado no corpo do Mochi (pés em x, y; escala 1.6). Fica abaixo da cara."""
    out = ""
    for i, (a, b, c) in enumerate([(-152, -170, -136), (-146, -92, -122), (-150, -120, -58), (-134, -44, -72)]):
        kk = clamp(k * 4 - i)
        out += thread(f"M{x + a} {y + b} Q{x} {y + (b + c) / 2 + 54:.0f} {x + 150} {y + c}", kk, 8)
    return out


def switch_click(x, y, op):
    if op <= 0.01:
        return ""
    return (f'<text x="{x}" y="{y - 20 * (1 - op):.0f}" font-family="{FONT}" font-weight="bold" font-size="64" fill="#FFF3B0" '
            f'stroke="{O}" stroke-width="3" text-anchor="middle" opacity="{op:.2f}">clic!</text>')


def thought(x, y, inner, k, tail_to):
    """Balão de pensamento: nuvem com bolinhas até `tail_to`."""
    if k <= 0.01:
        return ""
    tx, ty = tail_to
    out = ""
    for u, r in ((0.2, 12), (0.5, 20)):
        out += (f'<circle cx="{tx + (x - tx) * u:.0f}" cy="{ty + (y + 100 - ty) * u:.0f}" r="{r * clamp(k * 2):.0f}" fill="#FFFDF6" stroke="{O}" stroke-width="5"/>')
    puffs = [(-130, 10, 72), (-70, -52, 80), (40, -62, 86), (128, -8, 78), (70, 52, 76), (-52, 56, 78), (0, 0, 118)]
    cloud = "".join(f'<circle cx="{a}" cy="{b}" r="{r + 6}" fill="{O}"/>' for a, b, r in puffs)
    cloud += "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="#FFFDF6"/>' for a, b, r in puffs)
    out += f'<g transform="translate({x},{y}) scale({max(k, 0.001):.3f})">{cloud}{inner}</g>'
    return out


# ---------- a lista ----------
ITEMS = ["Apanhar a gota", "Caber na caixa", "Animar a planta", "NÃO DORMIR"]


def cross(x, y, k, s=1.0):
    if k <= 0.01:
        return ""
    a, b = clamp(k * 2), clamp(k * 2 - 1)
    out = f'<g transform="translate({x},{y}) scale({s})" stroke="#D8343A" stroke-width="10" stroke-linecap="round">'
    out += f'<line x1="-20" y1="-20" x2="{-20 + 40 * a:.0f}" y2="{-20 + 40 * a:.0f}"/>'
    if b > 0:
        out += f'<line x1="20" y1="-20" x2="{20 - 40 * b:.0f}" y2="{-20 + 40 * b:.0f}"/>'
    return out + "</g>"


def check(x, y, k, s=1.0):
    if k <= 0.01:
        return ""
    return (f'<path transform="translate({x},{y}) scale({s})" d="M-24 0 L-6 20 L30 -28" fill="none" stroke="#3E9A4E" stroke-width="12" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{110 * k:.0f} 300"/>')


def _paper(w, h):
    return (f'<rect x="{-w / 2 + 8:.0f}" y="10" width="{w}" height="{h:.0f}" rx="10" fill="#000" opacity="0.18"/>'
            f'<rect x="{-w / 2:.0f}" y="0" width="{w}" height="{h:.0f}" rx="10" fill="#FFF4DC" stroke="{O}" stroke-width="6"/>')


def hud(op, marks, atual=-1, t=0.0):
    """Lista pequena no canto. `marks` = progresso (0..1) da cruz de cada tarefa."""
    if op <= 0.01:
        return ""
    out = f'<g opacity="{op:.2f}" transform="translate({290 - (1 - op) * 80:.0f},48) rotate(-2)">' + _paper(450, 332)
    out += (f'<text x="0" y="54" font-family="{FONT}" font-weight="bold" font-size="34" fill="#8A3B2A" text-anchor="middle">TAREFAS DE GATO</text>'
            f'<text x="0" y="91" font-family="{FONT}" font-size="27" fill="#8A3B2A" text-anchor="middle">(muito importantes)</text>')
    for i, name in enumerate(ITEMS):
        y = 140 + i * 52
        if i == atual:
            out += f'<rect x="-208" y="{y - 24}" width="416" height="48" rx="12" fill="#F6C343" opacity="{0.45 + 0.15 * math.sin(t * 4):.2f}"/>'
        out += (f'<rect x="-190" y="{y - 17}" width="34" height="34" rx="6" fill="#FFFFFF" stroke="{O}" stroke-width="4"/>'
                f'<text x="-138" y="{y + 12}" font-family="{FONT}" font-weight="bold" font-size="33" fill="#3A2414">{name}</text>')
        out += cross(-173, y, marks[i], 0.95)
    return out + "</g>"


def big_list(x, y, unroll, reveal, marks=(0, 0, 0, 0), strike=0.0, descanso=0.0, tick=0.0, op=1.0):
    """Lista grande que se desenrola. `reveal` = quantas linhas já apareceram (float)."""
    if op <= 0.01:
        return ""
    h = 70 + 592 * unroll
    w = 640
    out = f'<g opacity="{op:.2f}" transform="translate({x},{y})">' + _paper(w, h)
    rows = []
    if h > 150:
        rows.append(f'<text x="0" y="82" font-family="{FONT}" font-weight="bold" font-size="48" fill="#8A3B2A" text-anchor="middle">TAREFAS DE GATO</text>'
                    f'<text x="0" y="130" font-family="{FONT}" font-size="36" fill="#8A3B2A" text-anchor="middle">(muito importantes)</text>'
                    f'<line x1="-260" y1="158" x2="260" y2="158" stroke="#D9B98A" stroke-width="5"/>')
    out += "".join(rows)
    for i, name in enumerate(ITEMS):
        yy = 224 + i * 88
        k = clamp(reveal - i)
        if k <= 0.01 or h < yy + 30:
            continue
        col = "#B8262C" if i == 3 else "#3A2414"
        out += (f'<g opacity="{k:.2f}" transform="translate({(1 - k) * -30:.0f},0)"><rect x="-270" y="{yy - 24}" width="48" height="48" rx="8" fill="#FFFFFF" stroke="{O}" stroke-width="5"/>'
                f'<text x="-198" y="{yy + 17}" font-family="{FONT}" font-weight="bold" font-size="48" fill="{col}">{name}</text></g>')
        out += cross(-246, yy, marks[i], 1.2)
    if strike > 0.01:
        out += f'<path d="M-206 {224 + 3 * 88 + 2} q100 -14 200 0 t{200} -4" fill="none" stroke="#3A2414" stroke-width="9" stroke-linecap="round" stroke-dasharray="{440 * strike:.0f} 800"/>'
    if descanso > 0.01:
        yy = 224 + 4 * 88
        word = "Descansar"
        out += (f'<rect x="-270" y="{yy - 24}" width="48" height="48" rx="8" fill="#FFFFFF" stroke="{O}" stroke-width="5"/>'
                f'<text x="-198" y="{yy + 17}" font-family="{FONT}" font-weight="bold" font-size="52" fill="#2F6E3A">{word[:max(1, int(len(word) * descanso + 0.5))]}</text>')
        out += check(-246, yy, tick, 1.25)
    # rolo no fundo
    out += (f'<rect x="{-w / 2 - 22}" y="{h - 18:.0f}" width="{w + 44}" height="40" rx="20" fill="#EBD3A6" stroke="{O}" stroke-width="6"/>'
            f'<rect x="{-w / 2 - 22}" y="-18" width="{w + 44}" height="36" rx="18" fill="#EBD3A6" stroke="{O}" stroke-width="6"/></g>')
    return out
