"""Adereços do Short 'biblioteca': estantes, janela de fim de tarde, mesa, candeeiros verdes, óculos do pombo,
folhas a voar e balão de fala."""
import math
import random

from mochi_cena import FONT

OUT = "#4A2E22"
W, H = 1080, 1920
TABLE = 1450                      # tampo da mesa (onde assentam as patas)


def defs():
    def lin(i, a, b, x2=0, y2=1):
        return (f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
                f'<stop offset="1" stop-color="{b}"/></linearGradient>')

    def rad(i, c, op):
        return (f'<radialGradient id="{i}"><stop offset="0" stop-color="{c}" stop-opacity="{op}"/>'
                f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')
    return ("<defs>" + lin("bbParede", "#6B4636", "#4C2F28") + lin("bbMadeira", "#9A623C", "#6E4129")
            + lin("bbTampo", "#D09258", "#A96B3C") + lin("bbFrente", "#8A5333", "#55301F")
            + lin("bbCeu", "#BFE0EE", "#FFD58F") + lin("bbVerde", "#52C58A", "#176B4C")
            + lin("bbLatao", "#FFE08A", "#B9822F", 1, 0) + rad("bbLuz", "#FFE9A0", 0.62) + rad("bbSol", "#FFD98E", 0.5)
            + "</defs>")


def _estante(x, y, w, h, seed):
    r = random.Random(seed)
    cores = ["#B4463E", "#3F6F8F", "#D9A441", "#5C8A5A", "#7C5688", "#C96F45", "#E5D3B0", "#46586E"]
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#bbMadeira)" stroke="{OUT}" stroke-width="7"/>'
    row = 205
    yy = y + 18
    while yy + row <= y + h + 5:
        base = yy + row - 28
        out += f'<rect x="{x + 18}" y="{yy}" width="{w - 36}" height="{row - 28}" fill="#3A2320"/>'
        bx = x + 24
        while bx < x + w - 48:
            bw = r.randint(26, 46)
            bh = r.randint(112, 164)
            if bx + bw > x + w - 24:
                break
            c = r.choice(cores)
            tilt = f' transform="rotate(-11,{bx + bw},{base})"' if r.random() < 0.08 else ""
            out += (f'<g{tilt}><rect x="{bx}" y="{base - bh}" width="{bw}" height="{bh}" rx="6" fill="{c}" stroke="{OUT}" stroke-width="4"/>'
                    f'<rect x="{bx + 5}" y="{base - bh + 18}" width="{bw - 10}" height="9" rx="4" fill="#FFE9B8" opacity="0.75"/>'
                    f'<rect x="{bx + 5}" y="{base - 28}" width="{bw - 10}" height="7" rx="3" fill="#FFE9B8" opacity="0.55"/></g>')
            bx += bw + (r.randint(24, 40) if r.random() < 0.09 else 2)
        out += f'<rect x="{x + 6}" y="{base}" width="{w - 12}" height="28" fill="#B0764A" stroke="{OUT}" stroke-width="4"/>'
        yy += row
    return out


def fundo():
    """Parede, estantes dos dois lados e janela alta com sol de fim de tarde."""
    out = f'<rect x="-40" y="-40" width="{W + 80}" height="{H + 80}" fill="url(#bbParede)"/>'
    out += _estante(-40, 20, 360, 1500, 3) + _estante(760, 20, 360, 1500, 8)
    jan = "M370 1200 L370 760 Q370 580 540 580 Q710 580 710 760 L710 1200 Z"
    out += (f'<path d="{jan}" fill="url(#bbCeu)" stroke="{OUT}" stroke-width="34" stroke-linejoin="round"/>'
            f'<path d="{jan}" fill="none" stroke="#E8CDA0" stroke-width="20" stroke-linejoin="round"/>'
            '<circle cx="630" cy="740" r="52" fill="#FFF3C4"/>'
            '<path d="M380 1060 Q440 980 500 1040 Q560 950 640 1030 Q680 1000 702 1030 L702 1190 L380 1190 Z" fill="#8FB07A"/>'
            f'<path d="M540 590 L540 1195 M378 790 L702 790 M378 990 L702 990" stroke="#E8CDA0" stroke-width="14"/>'
            f'<rect x="335" y="1196" width="410" height="34" rx="12" fill="#E8CDA0" stroke="{OUT}" stroke-width="6"/>')
    for a, b, op in [(380, 470, .10), (500, 560, .08), (610, 700, .09)]:
        out += f'<polygon points="{a},620 {b},620 {b - 330},1450 {a - 400},1450" fill="#FFE3A0" opacity="{op}"/>'
    out += '<circle cx="540" cy="880" r="520" fill="url(#bbSol)"/>'
    return out


def mesa():
    out = (f'<rect x="-40" y="{TABLE - 62}" width="{W + 80}" height="150" fill="url(#bbTampo)" stroke="{OUT}" stroke-width="7"/>'
           f'<path d="M0 {TABLE - 30} Q300 {TABLE - 44} 560 {TABLE - 30} M620 {TABLE + 48} Q850 {TABLE + 34} 1080 {TABLE + 50}" '
           'fill="none" stroke="#8A5230" stroke-width="5" opacity="0.5" stroke-linecap="round"/>'
           f'<rect x="-40" y="{TABLE + 86}" width="{W + 80}" height="{H - TABLE - 40}" fill="url(#bbFrente)" stroke="{OUT}" stroke-width="7"/>')
    for x in (40, 560):
        out += (f'<rect x="{x}" y="{TABLE + 140}" width="480" height="270" rx="24" fill="none" stroke="#3F2318" stroke-width="8"/>'
                f'<rect x="{x + 14}" y="{TABLE + 154}" width="452" height="242" rx="18" fill="none" stroke="#B47A4E" stroke-width="4" opacity="0.6"/>')
    return out


def candeeiro(x, y, k=1.0, ang=0.0):
    """Candeeiro de banqueiro verde; (x,y) é o centro da base."""
    return (f'<ellipse cx="{x}" cy="{y - 90 * k}" rx="{230 * k}" ry="{190 * k}" fill="url(#bbLuz)"/>'
            f'<g transform="translate({x},{y}) scale({k}) rotate({ang:.1f})">'
            f'<ellipse cx="0" cy="0" rx="74" ry="20" fill="url(#bbLatao)" stroke="{OUT}" stroke-width="6"/>'
            f'<path d="M0 -6 L0 -150" stroke="{OUT}" stroke-width="22"/><path d="M0 -6 L0 -150" stroke="#E5B54E" stroke-width="11"/>'
            f'<ellipse cx="0" cy="-143" rx="90" ry="16" fill="#FFF3B8"/>'
            f'<path d="M-112 -146 Q-104 -232 0 -234 Q104 -232 112 -146 Q0 -166 -112 -146 Z" fill="url(#bbVerde)" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M-82 -180 Q-60 -214 -12 -218" fill="none" stroke="#C4F5D8" stroke-width="10" stroke-linecap="round" opacity="0.8"/>'
            f'<path d="M62 -150 L62 -112" stroke="#E5B54E" stroke-width="5"/><circle cx="62" cy="-106" r="8" fill="#E5B54E" stroke="{OUT}" stroke-width="4"/></g>')


def livro_aberto(x, y, k=1.0):
    out = (f'<g transform="translate({x},{y}) scale({k})">'
           f'<path d="M-150 -6 Q-70 -34 0 -8 Q70 -34 150 -6 L168 36 Q80 14 0 40 Q-80 14 -168 36 Z" fill="#9E3F3A" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M-138 -12 Q-68 -40 0 -14 L0 26 Q-76 2 -152 20 Z M138 -12 Q68 -40 0 -14 L0 26 Q76 2 152 20 Z" fill="#FFF4DD" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>')
    for s in (-1, 1):
        for j in range(3):
            out += (f'<path d="M{s * 22} {-9 + j * 10} Q{s * 70} {-22 + j * 10} {s * 124} {-9 + j * 10}" fill="none" '
                    'stroke="#B9A488" stroke-width="3"/>')
    return out + "</g>"


def pilha(x, y):
    out = ""
    for i, (w, c, dx) in enumerate([(210, "#3F6F8F", 0), (180, "#D9A441", 14), (196, "#5C8A5A", -6)]):
        yy = y - 46 * (i + 1)
        out += (f'<rect x="{x - w / 2 + dx}" y="{yy}" width="{w}" height="46" rx="10" fill="{c}" stroke="{OUT}" stroke-width="6"/>'
                f'<rect x="{x - w / 2 + dx + 22}" y="{yy + 10}" width="{w - 30}" height="26" rx="4" fill="#FFF1D6" stroke="{OUT}" stroke-width="3"/>')
    return out


def oculos():
    """Óculos redondos, desenhados em torno do olho do pombo (0,0 = centro do olho, virado à esquerda)."""
    d = "M-30 0 A30 30 0 1 0 30 0 A30 30 0 1 0 -30 0"
    return (f'<path d="{d}" fill="#DDF4FF" fill-opacity="0.22" stroke="#2E1D16" stroke-width="8"/>'
            f'<path d="M30 -4 Q52 -14 70 2" fill="none" stroke="#2E1D16" stroke-width="8" stroke-linecap="round"/>'
            f'<path d="M-30 -2 Q-42 -12 -48 -2" fill="none" stroke="#2E1D16" stroke-width="8" stroke-linecap="round"/>'
            '<path d="M-18 -10 Q-12 -20 0 -22" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round"/>')


def balao(op, x, y, texto, tail=(0, 0), size=76, rx=170):
    """Balão de fala oval com bico a apontar para tail."""
    if op <= 0:
        return ""
    sc = 0.7 + 0.3 * op
    tx, ty = tail
    return (f'<g opacity="{op:.3f}"><path d="M{x - 35} {y + 40} L{tx} {ty} L{x + 45} {y + 40} Z" fill="#FFFFFF" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            f'<g transform="translate({x},{y}) scale({sc:.3f})"><ellipse rx="{rx}" ry="86" fill="#FFFFFF" stroke="{OUT}" stroke-width="7"/>'
            f'<text y="{size * 0.35:.0f}" font-family="{FONT}" font-weight="bold" font-size="{size}" fill="#2B2B2B" text-anchor="middle">{texto}</text></g></g>')


def folha(x, y, ang, k, flip):
    fx = math.copysign(max(0.18, abs(flip)), flip)
    out = (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f}) scale({k * fx:.3f},{k:.3f})">'
           f'<path d="M-52 -68 L30 -68 L52 -46 L52 68 L-52 68 Z" fill="#FFF8E8" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
           f'<path d="M30 -68 L30 -46 L52 -46" fill="#E8D9BC" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>')
    for j in range(5):
        out += f'<path d="M-32 {-28 + j * 19} L{32 if j < 4 else 6} {-28 + j * 19}" stroke="#9AA7BC" stroke-width="6" stroke-linecap="round"/>'
    return out + "</g>"


def folhas(age, x0, y0, frente, n=24, life=3.5):
    """Explosão de folhas; age = segundos desde o espirro. Abrem em leque, rodopiam e caem para fora do ecrã.
    Uma em cada quatro passa à frente das personagens (frente=True); as outras ficam atrás, para não as tapar."""
    if age < 0 or age > life:
        return ""
    r = random.Random(12)
    out = ""
    for i in range(n):
        tx = 60 + 960 * ((i * 0.618) % 1)                 # destino horizontal bem espalhado
        vy = r.uniform(-2900, -700)
        g = r.uniform(190, 330)
        spin = r.uniform(-260, 260)
        k = r.uniform(0.7, 1.1)
        ph = r.uniform(0, 6.28)
        if (i % 4 == 0) != frente:
            continue
        if frente:                                        # as da frente fogem para os lados
            tx = -40 + 200 * r.random() if i % 8 else 960 + 160 * r.random()
        drag = 1 - math.exp(-3.2 * age)
        x = x0 + (tx - x0) * drag + 40 * math.sin(age * 3.5 + ph) * min(1, age)
        y = y0 + vy * drag / 2.6 + 190 * age + g * age * age / 2 + 420 * max(0, age - 2.0) ** 2
        if y < 2100:
            out += folha(x, y, spin * age + ph * 57, k, math.cos(age * 6 + ph))
    return out


def gota(x, y, k=1.0, op=1.0):
    return (f'<path transform="translate({x:.0f},{y:.0f}) scale({k})" opacity="{op:.2f}" d="M0 -26 Q22 6 16 18 Q0 34 -16 18 Q-22 6 0 -26 Z" '
            f'fill="#A8DEFA" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>')
