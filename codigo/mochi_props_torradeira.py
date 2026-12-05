"""Adereços do Short 'torradeira': cozinha de azulejos azul-claro numa manhã fresca, bancada, torradeira e torradas."""
import math

OUT = "#4A2E22"
W, H = 1080, 1920
TX, TY = 735, 1425            # torradeira: centro x, base y
SLOT_Y = 1118                 # altura das ranhuras
SLOTS = (TX - 78, TX + 78)


def defs():
    def lin(i, a, b, x2=0, y2=1):
        return (f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
                f'<stop offset="1" stop-color="{b}"/></linearGradient>')
    return ("<defs>" + lin("tqParede", "#D9F0FA", "#B2D8EC") + lin("tqCeu", "#9FD0F5", "#EAF8FF")
            + lin("tqMadeira", "#E3AE72", "#C98B50") + lin("tqArmario", "#F7FBFD", "#D3E4EE")
            + lin("tqCorpo", "#F58A72", "#C94A45") + lin("tqCromo", "#F4F7FA", "#AEBBC8")
            + lin("tqMiolo", "#FFE7AE", "#EDB460")
            + '<radialGradient id="tqSol"><stop offset="0" stop-color="#FFFFFF" stop-opacity="0.75"/>'
              '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="tqRanhura"><rect x="0" y="-600" width="{W}" height="{SLOT_Y + 600}"/></clipPath></defs>')


def _vapor(t, x, y):
    out = ""
    for i in range(3):
        u = (t / 2.5 + i / 3) % 1
        xx = x + 18 * math.sin(2 * math.pi * (u * 1.5 + i / 3))
        out += (f'<path d="M{xx:.0f} {y - 110 * u:.0f} q-16 -22 0 -42 q16 -20 0 -40" fill="none" stroke="#FFFFFF" stroke-width="9" '
                f'stroke-linecap="round" opacity="{0.85 * math.sin(math.pi * u):.2f}"/>')
    return out


def fundo(t):
    out = f'<rect width="{W}" height="{H}" fill="url(#tqParede)"/>'
    step = 135
    for row in range(11):
        for col in range(8):
            x, y = col * step, row * step - 20
            c = ("#C6E6F5", "#BBDFF1", "#CFEBF8")[(row * 3 + col * 5) % 3]
            out += (f'<rect x="{x + 4}" y="{y + 4}" width="{step - 8}" height="{step - 8}" rx="14" fill="{c}" stroke="#F4FBFF" stroke-width="5"/>'
                    f'<path d="M{x + 18} {y + 44} Q{x + 20} {y + 20} {x + 46} {y + 18}" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.7"/>')
    # janela com manhã fresca
    out += (f'<rect x="80" y="545" width="360" height="330" rx="22" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="102" y="567" width="316" height="286" rx="8" fill="url(#tqCeu)" stroke="{OUT}" stroke-width="5"/>'
            '<circle cx="345" cy="640" r="80" fill="url(#tqSol)"/><circle cx="345" cy="640" r="32" fill="#FFF3B8"/>'
            '<path d="M105 790 Q180 730 262 780 Q340 725 416 775 L416 850 L105 850 Z" fill="#9CCFB4"/>'
            f'<path d="M260 567 L260 853 M102 710 L418 710" stroke="{OUT}" stroke-width="6"/>'
            f'<rect x="62" y="862" width="396" height="28" rx="10" fill="#FFFFFF" stroke="{OUT}" stroke-width="6"/>')
    # prateleira com frascos
    out += f'<rect x="650" y="835" width="450" height="24" rx="8" fill="url(#tqMadeira)" stroke="{OUT}" stroke-width="6"/>'
    for x, h, c in [(690, 118, "#E9A23B"), (815, 92, "#D8554E"), (940, 135, "#8CBF8A")]:
        out += (f'<rect x="{x}" y="{835 - h}" width="90" height="{h}" rx="22" fill="{c}" stroke="{OUT}" stroke-width="6"/>'
                f'<rect x="{x + 8}" y="{835 - h - 20}" width="74" height="26" rx="9" fill="#F4F1EA" stroke="{OUT}" stroke-width="5"/>'
                f'<rect x="{x + 18}" y="{835 - h * .62:.0f}" width="54" height="{h * .35:.0f}" rx="8" fill="#FFF6E4"/>')
    # bancada e armários
    out += (f'<path d="M-10 1330 L1090 1330 L1090 1505 L-10 1505 Z" fill="url(#tqMadeira)" stroke="{OUT}" stroke-width="7"/>'
            '<path d="M30 1368 Q300 1352 520 1370 M600 1474 Q820 1458 1050 1478 M80 1462 Q220 1450 330 1462" fill="none" stroke="#B87C45" stroke-width="5" stroke-linecap="round"/>'
            f'<rect x="-10" y="1505" width="1100" height="42" fill="#A96C3A" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="-10" y="1547" width="1100" height="380" fill="url(#tqArmario)" stroke="{OUT}" stroke-width="7"/>')
    for x in (30, 560):
        out += (f'<rect x="{x}" y="1590" width="490" height="300" rx="22" fill="none" stroke="#9FBDD0" stroke-width="8"/>'
                f'<rect x="{x + 195}" y="1620" width="100" height="22" rx="11" fill="url(#tqCromo)" stroke="{OUT}" stroke-width="5"/>')
    # caneca com vapor
    out += _vapor(t, 1005, 1235)
    out += (f'<path d="M1050 1282 q48 4 38 40 q-8 30 -44 22" fill="none" stroke="{OUT}" stroke-width="20"/>'
            '<path d="M1050 1282 q48 4 38 40 q-8 30 -44 22" fill="none" stroke="#FFD772" stroke-width="9"/>'
            f'<path d="M955 1252 L1055 1252 L1048 1365 Q1005 1388 962 1365 Z" fill="#FFD772" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>')
    return out


def torrada(x, y, rot=0.0, s=1.0, clip=False):
    """Fatia de pão torrado; (x, y) = centro."""
    d = "M-52 70 L-54 -14 C-82 -26 -76 -76 -30 -72 Q0 -86 30 -72 C76 -76 82 -26 54 -14 L52 70 Q0 82 -52 70 Z"
    g = (f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s})">'
         f'<path d="{d}" fill="#C57A35" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
         f'<path d="{d}" transform="scale(0.76)" fill="url(#tqMiolo)"/>'
         '<ellipse cx="-16" cy="-18" rx="13" ry="8" fill="#D99445" opacity="0.8"/><ellipse cx="18" cy="14" rx="15" ry="9" fill="#D99445" opacity="0.7"/>'
         '<circle cx="-14" cy="30" r="5" fill="#D99445"/></g>')
    return f'<g clip-path="url(#tqRanhura)">{g}</g>' if clip else g


def torradeira(lever, glow, dx=0.0, dy=0.0, squash=0.0):
    """lever: 0 em cima, 1 em baixo. glow: brilho das resistências (0 a 1)."""
    out = ""
    for i, (rx, op) in enumerate([(245, .07), (220, .1), (198, .13)]):
        out += f'<ellipse cx="{TX}" cy="{TY + 6}" rx="{rx}" ry="{30 - 6 * i}" fill="#3A2410" opacity="{op}"/>'
    sx, sy = 1 + 0.07 * squash, 1 - 0.09 * squash
    out += f'<g transform="translate({TX + dx:.1f},{TY + dy:.1f}) scale({sx:.3f},{sy:.3f}) translate({-TX},{-TY})">'
    for x in (TX - 140, TX + 100):
        out += f'<rect x="{x}" y="{TY - 30}" width="42" height="34" rx="10" fill="#5B4A48" stroke="{OUT}" stroke-width="6"/>'
    out += (f'<path d="M{TX - 185} {TY - 22} L{TX - 185} 1190 Q{TX - 185} 1092 {TX - 90} 1092 L{TX + 90} 1092 Q{TX + 185} 1092 {TX + 185} 1190 '
            f'L{TX + 185} {TY - 22} Z" fill="url(#tqCorpo)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M{TX - 154} 1250 Q{TX - 160} 1140 {TX - 80} 1134" fill="none" stroke="#FFC4B0" stroke-width="14" stroke-linecap="round"/>'
            f'<rect x="{TX - 185}" y="{TY - 78}" width="370" height="56" rx="12" fill="url(#tqCromo)" stroke="{OUT}" stroke-width="7"/>')
    for x in SLOTS:
        out += (f'<rect x="{x - 70}" y="1102" width="140" height="30" rx="15" fill="url(#tqCromo)" stroke="{OUT}" stroke-width="5"/>'
                f'<rect x="{x - 60}" y="1110" width="120" height="14" rx="7" fill="#3B2622"/>'
                f'<rect x="{x - 54}" y="1113" width="108" height="8" rx="4" fill="#FF9A3C" opacity="{glow:.2f}"/>')
    # alavanca e botão
    ly = 1190 + 105 * lever
    out += (f'<rect x="{TX - 128}" y="1180" width="20" height="150" rx="10" fill="#7E2F33" stroke="{OUT}" stroke-width="5"/>'
            f'<rect x="{TX - 158}" y="{ly:.0f}" width="82" height="40" rx="18" fill="url(#tqCromo)" stroke="{OUT}" stroke-width="6"/>'
            f'<circle cx="{TX + 70}" cy="1250" r="46" fill="url(#tqCromo)" stroke="{OUT}" stroke-width="7"/>'
            f'<path d="M{TX + 70} 1250 L{TX + 92} 1224" stroke="{OUT}" stroke-width="9" stroke-linecap="round"/>')
    return out + "</g>"


def gota(x, y, op):
    if op <= 0.02:
        return ""
    return (f'<path d="M{x:.0f} {y - 34:.0f} Q{x + 28:.0f} {y + 6:.0f} {x + 14:.0f} {y + 22:.0f} Q{x:.0f} {y + 36:.0f} {x - 14:.0f} {y + 22:.0f} '
            f'Q{x - 28:.0f} {y + 6:.0f} {x:.0f} {y - 34:.0f} Z" fill="#7EC8F2" stroke="{OUT}" stroke-width="5" opacity="{op:.2f}"/>')


def tracos(x, y, op, r=70):
    """Risquinhos de susto/impacto à volta de um ponto."""
    if op <= 0.02:
        return ""
    out = ""
    for a in (-165, -130, -50, -15):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out += (f'<path d="M{x + c * r:.0f} {y + s * r:.0f} L{x + c * (r + 48):.0f} {y + s * (r + 48):.0f}" stroke="{OUT}" '
                f'stroke-width="11" stroke-linecap="round" opacity="{op:.2f}"/>')
    return out


def migalhas(u, x, y):
    """Migalhas a saltar; u vai de 0 a 1."""
    if u <= 0 or u >= 1:
        return ""
    out = ""
    for i in range(12):
        a = math.pi * (1.05 + 0.9 * i / 11)
        sp = 130 + 70 * (i % 3)
        out += (f'<circle cx="{x + math.cos(a) * sp * u:.0f}" cy="{y + math.sin(a) * sp * u + 260 * u * u:.0f}" r="{8 + i % 3 * 3}" '
                f'fill="#E0A45A" stroke="{OUT}" stroke-width="3" opacity="{1 - u * u:.2f}"/>')
    return out
