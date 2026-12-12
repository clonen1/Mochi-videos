"""Adereços do Short 'laser' (o ponto vermelho): corredor de casa à noite, abajur, cómoda, tapete comprido,
ponteiro laser e a patinha extra do Mochi.

Coordenadas do ecrã 1080x1920. Parede do fundo entre x=230 e x=850; o chão começa em y=1150.
"""
import math

from mochi_kit import INK

W, H = 1080, 1920
BACK_L, BACK_R, FLOOR_Y = 230, 850, 1150
OUT = "#3A231A"
LAMP_X, LAMP_Y = 340, 850          # centro do abajur


def _lerp(a, b, k):
    return a + (b - a) * k


def defs():
    return ('<defs>'
            '<linearGradient id="lzWall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E1B3A"/>'
            '<stop offset="1" stop-color="#4A3F63"/></linearGradient>'
            '<linearGradient id="lzSideL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#19152E"/>'
            '<stop offset="1" stop-color="#4B3A55"/></linearGradient>'
            '<linearGradient id="lzSideR" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#14122A"/>'
            '<stop offset="1" stop-color="#352F52"/></linearGradient>'
            '<linearGradient id="lzFloor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A3A34"/>'
            '<stop offset="1" stop-color="#2E1D22"/></linearGradient>'
            '<linearGradient id="lzRug" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A3B4C"/>'
            '<stop offset="1" stop-color="#6D2640"/></linearGradient>'
            '<radialGradient id="lzGlow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFD58A" stop-opacity="0.75"/>'
            '<stop offset="0.45" stop-color="#FFB45E" stop-opacity="0.28"/><stop offset="1" stop-color="#FFA24A" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lzDot" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FF2A2A" stop-opacity="0.9"/>'
            '<stop offset="0.4" stop-color="#FF2A2A" stop-opacity="0.45"/><stop offset="1" stop-color="#FF2A2A" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lzDark" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#0A0818" stop-opacity="0.955"/>'
            '<stop offset="0.68" stop-color="#0A0818" stop-opacity="0.92"/><stop offset="1" stop-color="#0A0818" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lzSpot" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFF0C0" stop-opacity="0.6"/>'
            '<stop offset="1" stop-color="#FFE09A" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="lzVig" cx="0.5" cy="0.62" r="0.7"><stop offset="0.55" stop-color="#070512" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#070512" stop-opacity="0.7"/></radialGradient>'
            '<linearGradient id="lzShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE7B0"/>'
            '<stop offset="1" stop-color="#F2A556"/></linearGradient>'
            '<linearGradient id="lzWood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9A5F3E"/>'
            '<stop offset="1" stop-color="#5C3529"/></linearGradient>'
            '</defs>')


def _window(t):
    """Janela do fundo com noite, lua, estrelas e cortinas."""
    x, y, w, h = 500, 640, 240, 330
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#1B2A5C"/>'
           f'<circle cx="{x + 165}" cy="{y + 85}" r="62" fill="#FFF4C8" opacity="0.12"/>'
           f'<circle cx="{x + 165}" cy="{y + 85}" r="36" fill="#FFF4C8"/>'
           f'<circle cx="{x + 150}" cy="{y + 76}" r="31" fill="#1B2A5C"/>')
    for i, (sx, sy) in enumerate([(40, 50), (90, 130), (60, 220), (190, 200), (140, 270), (205, 40)]):
        op = 0.55 + 0.45 * math.sin(2 * math.pi * (3 + i % 3) * t / 10 + i * 1.7)
        out += f'<circle cx="{x + sx}" cy="{y + sy}" r="3.5" fill="#FFFFFF" opacity="{op:.2f}"/>'
    out += (f'<path d="M{x} {y + h - 60} L{x + 50} {y + h - 92} L{x + 92} {y + h - 60} L{x + 140} {y + h - 110} L{x + 196} {y + h - 56} '
            f'L{x + w} {y + h - 82} L{x + w} {y + h} L{x} {y + h} Z" fill="#111A3C"/>'
            f'<path d="M{x} {y} L{x + w} {y} L{x + w} {y + h} L{x} {y + h} Z M{x + w / 2} {y} L{x + w / 2} {y + h} M{x} {y + h / 2} L{x + w} {y + h / 2}" '
            f'fill="none" stroke="#8B7A8E" stroke-width="12" stroke-linejoin="round"/>'
            f'<rect x="{x - 16}" y="{y + h}" width="{w + 32}" height="20" rx="6" fill="#8B7A8E"/>')
    for side in (-1, 1):
        cx = x + w / 2 + side * (w / 2 + 14)
        out += (f'<path d="M{cx - side * 30} {y - 20} Q{cx + side * 6} {y + 180} {cx - side * 14} {y + h + 70} L{cx + side * 40} {y + h + 70} '
                f'L{cx + side * 40} {y - 20} Z" fill="#6B3F66" stroke="#2A1730" stroke-width="5" stroke-linejoin="round"/>')
    out += f'<rect x="{x - 80}" y="{y - 34}" width="{w + 160}" height="16" rx="8" fill="#8B5A3C" stroke="{OUT}" stroke-width="4"/>'
    return out


def _quadro(tilt):
    """Quadro na parede da esquerda (em perspetiva), que se entorta com a pancada."""
    return (f'<g transform="translate(105,850) rotate({tilt:.1f}) translate(0,90)">'
            f'<path d="M0 -90 L-4 -104" stroke="#C9B28C" stroke-width="3"/>'
            f'<path d="M-68 -92 L66 -66 L66 112 L-68 140 Z" fill="#B98A4A" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M-48 -68 L46 -50 L46 92 L-48 112 Z" fill="#33405F"/>'
            f'<ellipse cx="-4" cy="44" rx="26" ry="30" fill="#D8923F"/><circle cx="-4" cy="0" r="24" fill="#D8923F"/>'
            f'<path d="M-26 -8 L-22 -36 L-6 -20 Z M18 -8 L14 -36 L-2 -20 Z" fill="#D8923F"/>'
            f'</g>')


def corredor(t, quadro_tilt=0.0):
    flick = 1 + 0.02 * math.sin(2 * math.pi * 17 * t / 10)
    out = f'<rect width="{W}" height="{H}" fill="#1E1B3A"/>'
    out += f'<rect x="{BACK_L}" y="0" width="{BACK_R - BACK_L}" height="{FLOOR_Y}" fill="url(#lzWall)"/>'
    for x in range(BACK_L + 40, BACK_R, 62):
        out += f'<path d="M{x} 0 L{x} {FLOOR_Y - 24}" stroke="#FFFFFF" stroke-width="10" opacity="0.035"/>'
    out += _window(t)
    out += f'<rect x="{BACK_L}" y="{FLOOR_Y - 30}" width="{BACK_R - BACK_L}" height="30" fill="#6A566F"/>'
    # paredes laterais
    out += (f'<path d="M0 0 L{BACK_L} 0 L{BACK_L} {FLOOR_Y} L40 {H} L0 {H} Z" fill="url(#lzSideL)"/>'
            f'<path d="M{W} 0 L{BACK_R} 0 L{BACK_R} {FLOOR_Y} L1040 {H} L{W} {H} Z" fill="url(#lzSideR)"/>'
            f'<path d="M{BACK_L} 0 L{BACK_L} {FLOOR_Y} M{BACK_R} 0 L{BACK_R} {FLOOR_Y}" stroke="#110E22" stroke-width="6"/>')
    # porta entreaberta na parede da esquerda
    out += ('<path d="M150 560 L212 620 L212 1186 L150 1420 Z" fill="#2A2038" stroke="#6A566F" stroke-width="10" stroke-linejoin="round"/>'
            '<circle cx="198" cy="930" r="8" fill="#C9A45C"/>')
    out += _quadro(quadro_tilt)
    # chão de tábuas
    out += f'<path d="M{BACK_L} {FLOOR_Y} L{BACK_R} {FLOOR_Y} L1040 {H} L40 {H} Z" fill="url(#lzFloor)"/>'
    for i in range(10):
        k = i / 9
        out += (f'<path d="M{_lerp(BACK_L, BACK_R, k):.0f} {FLOOR_Y} L{_lerp(40, 1040, k):.0f} {H}" stroke="#1C1016" '
                f'stroke-width="5" opacity="0.6"/>')
    out += (f'<path d="M{BACK_L} {FLOOR_Y} L40 {H} M{BACK_R} {FLOOR_Y} L1040 {H}" stroke="#6A566F" stroke-width="16"/>')
    # abajur na mesinha, com o halo de luz
    out += (f'<circle cx="{LAMP_X}" cy="{LAMP_Y}" r="{430 * flick:.0f}" fill="url(#lzGlow)"/>'
            f'<path d="M{LAMP_X} {LAMP_Y - 40} L{LAMP_X - 170} {LAMP_Y - 430} L{LAMP_X + 170} {LAMP_Y - 430} Z" fill="#FFD58A" opacity="0.07"/>'
            f'<ellipse cx="{LAMP_X}" cy="1172" rx="110" ry="16" fill="#120A10" opacity="0.5"/>'
            f'<path d="M{LAMP_X - 66} 1040 L{LAMP_X - 76} 1170 M{LAMP_X + 66} 1040 L{LAMP_X + 76} 1170" stroke="#6E432F" '
            f'stroke-width="15" stroke-linecap="round"/>'
            f'<rect x="{LAMP_X - 96}" y="1018" width="192" height="30" rx="10" fill="#8E5A3B" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M{LAMP_X - 34} 1020 Q{LAMP_X - 52} 964 {LAMP_X - 10} 940 L{LAMP_X - 8} 900 L{LAMP_X + 8} 900 L{LAMP_X + 10} 940 '
            f'Q{LAMP_X + 52} 964 {LAMP_X + 34} 1020 Z" fill="#4E9C9A" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M{LAMP_X - 56} 800 L{LAMP_X + 56} 800 L{LAMP_X + 92} 910 L{LAMP_X - 92} 910 Z" fill="url(#lzShade)" '
            f'stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M{LAMP_X - 34} 818 L{LAMP_X - 54} 890" stroke="#FFF6DA" stroke-width="10" stroke-linecap="round" opacity="0.8"/>')
    return out


def tapete(ruga=0.0):
    """Tapete comprido; ruga 0..1 faz dobras onde o Mochi escorregou."""
    tl, tr, bl, br = (385, 1166), (700, 1166), (150, H), (965, H)
    out = (f'<path d="M{tl[0]} {tl[1]} L{tr[0]} {tr[1]} L{br[0]} {br[1]} L{bl[0]} {bl[1]} Z" fill="url(#lzRug)" '
           f'stroke="#3A1426" stroke-width="7" stroke-linejoin="round"/>')
    for inset, color, w in ((0.07, "#E8B062", 9), (0.13, "#3F5C7A", 14)):
        a, b = _lerp(tl[0], tr[0], inset), _lerp(tl[0], tr[0], 1 - inset)
        c, d = _lerp(bl[0], br[0], inset), _lerp(bl[0], br[0], 1 - inset)
        out += f'<path d="M{c:.0f} {H} L{a:.0f} 1184 L{b:.0f} 1184 L{d:.0f} {H}" fill="none" stroke="{color}" stroke-width="{w}" opacity="0.85"/>'
    for y, s in ((1225, 0.45), (1320, 0.62), (1450, 0.82), (1620, 1.05), (1830, 1.3)):
        out += (f'<path d="M540 {y - 42 * s:.0f} L{540 + 70 * s:.0f} {y} L540 {y + 42 * s:.0f} L{540 - 70 * s:.0f} {y} Z" '
                f'fill="#E8B062" opacity="0.5"/><circle cx="540" cy="{y}" r="{13 * s:.0f}" fill="#3F5C7A"/>')
    for i in range(15):
        x = tl[0] + 8 + i * 21.4
        out += f'<path d="M{x:.0f} 1166 L{x - 2:.0f} 1150" stroke="#E8CFA0" stroke-width="5" stroke-linecap="round"/>'
    if ruga > 0.01:                                  # dobras atravessadas, atrás das patas
        for i, (y, x0, x1) in enumerate(((1548, 318, 772), (1598, 292, 800), (1650, 270, 826))):
            h = (22 - i * 2) * ruga
            d = f"M{x0 + 30} {y} Q{x0 + 150} {y - 34 * ruga:.0f} {(x0 + x1) / 2:.0f} {y - 4} Q{x1 - 140} {y + 26 * ruga:.0f} {x1 - 30} {y - 8}"
            out += (f'<path d="{d}" transform="translate(0,{h * 0.7:.0f})" fill="none" stroke="#3A1426" stroke-width="{h:.0f}" '
                    f'stroke-linecap="round" opacity="0.5"/>'
                    f'<path d="{d}" fill="none" stroke="#A8445A" stroke-width="{h:.0f}" stroke-linecap="round"/>'
                    f'<path d="{d}" transform="translate(0,{-h * 0.3:.0f})" fill="none" stroke="#D07A80" stroke-width="{h * 0.22:.0f}" '
                    f'stroke-linecap="round" opacity="0.8"/>')
    return out


def comoda():
    """Cómoda alta à direita; o tampo fica em y=930."""
    out = ('<ellipse cx="925" cy="1352" rx="185" ry="30" fill="#0E0810" opacity="0.5"/>'
           f'<path d="M796 946 L764 930 L764 1296 L796 1350 Z" fill="#3F2420" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
           f'<rect x="796" y="946" width="290" height="396" fill="url(#lzWood)" stroke="{OUT}" stroke-width="7"/>'
           f'<path d="M740 916 L1090 916 L1090 950 L776 950 Z" fill="#B47650" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
           '<path d="M800 1340 L812 1372 M1060 1340 L1052 1372" stroke="#3F2420" stroke-width="18" stroke-linecap="round"/>')
    for y in (968, 1094, 1220):
        out += (f'<rect x="818" y="{y}" width="246" height="102" rx="12" fill="none" stroke="{OUT}" stroke-width="6"/>'
                f'<path d="M832 {y + 12} L1046 {y + 12}" stroke="#D39A6E" stroke-width="6" stroke-linecap="round" opacity="0.45"/>'
                f'<circle cx="902" cy="{y + 54}" r="13" fill="#D9B05C" stroke="{OUT}" stroke-width="4"/>'
                f'<circle cx="984" cy="{y + 54}" r="13" fill="#D9B05C" stroke="{OUT}" stroke-width="4"/>')
    return out


def ponteiro(x, y, ang, on=1.0):
    """Ponteiro laser seguro pela ponta da asa; (x,y) é a mão, ang a direção em graus."""
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<rect x="-42" y="-15" width="104" height="30" rx="12" fill="#C9CEDA" stroke="{OUT}" stroke-width="6"/>'
            f'<rect x="-30" y="-10" width="76" height="7" rx="3" fill="#FFFFFF" opacity="0.7"/>'
            f'<circle cx="62" cy="0" r="{26 * on:.0f}" fill="url(#lzDot)"/><circle cx="60" cy="0" r="8" fill="#FF3B30"/>'
            f'<circle cx="2" cy="-16" r="7" fill="#D8343A" stroke="{OUT}" stroke-width="3"/>'
            '</g>'
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang * 0.15:.1f})">'
            f'<path d="M62 -30 C30 -40 -6 -20 -22 2 C-28 18 -14 26 0 20 C-2 32 16 34 24 22 C36 30 56 20 56 8 Z" fill="#8F99B8" '
            f'stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/></g>')


def ponto(x, y, k=1.0):
    """O ponto vermelho."""
    if k <= 0.01:
        return ""
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{62 * k:.0f}" fill="url(#lzDot)"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{19 * k:.0f}" fill="#FF2424"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{8 * k:.0f}" fill="#FFD9D0"/>')


def feixe(x0, y0, x1, y1, op):
    if op <= 0.01:
        return ""
    d = f'M{x0:.0f} {y0:.0f} L{x1:.0f} {y1:.0f}'
    return (f'<path d="{d}" stroke="#FF2A2A" stroke-width="16" stroke-linecap="round" opacity="{0.22 * op:.2f}"/>'
            f'<path d="{d}" stroke="#FF6A5A" stroke-width="5" stroke-linecap="round" opacity="{0.85 * op:.2f}"/>')


def pata(k):
    """Patinha da frente levantada até ao nariz, em coordenadas do Mochi (380x400). k 0..1."""
    if k <= 0.02:
        return ""
    px, py = _lerp(145, 184, k), _lerp(356, 216, k)
    d = f"M132 300 Q{_lerp(128, 112, k):.0f} {_lerp(340, 268, k):.0f} {px:.0f} {py:.0f}"
    return (f'<path d="{d}" fill="none" stroke="#8A4A1E" stroke-width="44" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#F2A14A" stroke-width="30" stroke-linecap="round"/>'
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="31" ry="27" fill="#FFF6EA" stroke="#8A4A1E" stroke-width="7"/>'
            f'<path d="M{px - 11:.0f} {py - 22:.0f} L{px - 9:.0f} {py - 9:.0f} M{px + 8:.0f} {py - 23:.0f} L{px + 7:.0f} {py - 10:.0f}" '
            f'stroke="#C9A173" stroke-width="3.5" stroke-linecap="round"/>')


def sombra_chao(x, y, s, alt=0.0):
    """Sombra no chão; alt = altura do salto em px (encolhe e clareia)."""
    k = max(0.35, 1 - alt / 500)
    out = ""
    for rx, ry, op in ((165, 30, .12), (135, 24, .15), (100, 17, .2)):
        out += f'<ellipse cx="{x + 18:.0f}" cy="{y - 4:.0f}" rx="{rx * s * k:.0f}" ry="{ry * s * k:.0f}" fill="#0C0610" opacity="{op * k:.2f}"/>'
    return out


def sombra_parede(x, y, s, sy):
    """Sombra grande do Mochi projetada na parede do fundo pela luz do abajur."""
    sx = x + (x - LAMP_X) * 0.38 + 40
    top = max(560.0, y - 300 * s * sy - 170)
    hh = max(200.0, FLOOR_Y - top)
    k = hh / 420
    return (f'<g opacity="0.24" fill="#0B0718" transform="translate({sx:.0f},{FLOOR_Y}) scale({k * 1.12:.3f},{k:.3f})">'
            '<path d="M-150 0 C-160 -130 -110 -190 -90 -220 C-130 -270 -120 -330 -105 -350 L-100 -440 L-40 -390 Q0 -402 40 -390 '
            'L100 -440 L105 -350 C120 -330 130 -270 90 -220 C110 -190 160 -130 150 0 Z"/></g>')


def vinheta():
    return f'<rect width="{W}" height="{H}" fill="url(#lzVig)"/>'


def zzz_estrelas(x, y, t, op):
    """Estrelinhas a rodar por cima da cabeça depois da pancada (sem violência)."""
    if op <= 0.01:
        return ""
    out = ""
    for i in range(3):
        a = t * 6 + i * 2 * math.pi / 3
        sx, sy = x + 130 * math.cos(a), y + 34 * math.sin(a)
        out += (f'<path transform="translate({sx:.0f},{sy:.0f}) scale(0.85)" d="M0 -32 L9 -9 L32 -8 L14 7 L20 30 L0 17 L-20 30 L-14 7 L-32 -8 L-9 -9 Z" '
                f'fill="#FFE27A" stroke="{INK}" stroke-width="5" stroke-linejoin="round" opacity="{op:.2f}"/>')
    return out
