"""Adereços do Short 'portatil': escritório em casa numa tarde dourada, notebook, peixe no aquário,
mãos a teclar e a videochamada cheia de gatos."""
import math
import re

from mochi_cena import FONT, clamp, ease
from mochi_kit import mochi

OUT = "#4A2E22"
W, H = 1080, 1920
SCR = (384, 614, 1006, 1118)          # interior do ecrã (x0, y0, x1, y1)
FX, FYB = 188, 1108                   # centro do aquário


def lin(i, a, b, x2=0, y2=1):
    return (f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}"><stop offset="0" stop-color="{a}"/>'
            f'<stop offset="1" stop-color="{b}"/></linearGradient>')


def defs():
    return ("<defs>" + lin("esParede", "#5F8E86", "#8DB5A4") + lin("esMadeira", "#D99B62", "#A9683A")
            + lin("esCeu", "#FFD9A0", "#FFF2CE") + lin("esPortatil", "#DCE3EA", "#9BA8B8") + lin("esAgua", "#BFEAF2", "#6FC3D8")
            + lin("esPeixe", "#B58CF0", "#7A4FC4") + lin("esCamisola", "#4C6DA8", "#2F4675")
            + '<radialGradient id="esLuz"><stop offset="0" stop-color="#FFD98A" stop-opacity="0.75"/>'
              '<stop offset="1" stop-color="#FFD98A" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="esEcra"><rect x="{SCR[0]}" y="{SCR[1]}" width="{SCR[2] - SCR[0]}" height="{SCR[3] - SCR[1]}" rx="10"/></clipPath>'
            + '<clipPath id="esBola"><circle r="142"/></clipPath></defs>')


def txt(x, y, s, size, fill="#2B2B2B", anchor="middle", bold=True, extra=""):
    w = ' font-weight="bold"' if bold else ""
    return f'<text x="{x:.0f}" y="{y:.0f}" font-family="{FONT}"{w} font-size="{size}" fill="{fill}" text-anchor="{anchor}" {extra}>{s}</text>'


def _planta(x, y, s, sway):
    out = f'<g transform="translate({x},{y}) scale({s})">'
    for a, ln in ((-58, 110), (-28, 140), (2, 120), (30, 138), (60, 104)):
        out += (f'<g transform="rotate({a + sway:.1f} 0 -50)"><path d="M0 -50 Q-30 {-50 - ln * .6:.0f} 0 {-50 - ln} Q30 {-50 - ln * .6:.0f} 0 -50 Z" '
                f'fill="#5FA36A" stroke="{OUT}" stroke-width="5"/><path d="M0 -58 L0 {-42 - ln}" stroke="#3F7F50" stroke-width="4"/></g>')
    out += (f'<path d="M-48 -60 L48 -60 L36 14 L-36 14 Z" fill="#D9724C" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="-55" y="-72" width="110" height="24" rx="8" fill="#E88660" stroke="{OUT}" stroke-width="6"/></g>')
    return out


def fundo(t):
    out = f'<rect width="{W}" height="{H}" fill="url(#esParede)"/>'
    for x in range(20, W, 90):
        out += f'<rect x="{x}" y="0" width="34" height="1240" fill="#FFFFFF" opacity="0.045"/>'
    # estante
    out += f'<rect x="420" y="70" width="700" height="1170" rx="18" fill="#8E5A38" stroke="{OUT}" stroke-width="8"/>'
    out += '<rect x="448" y="98" width="660" height="1120" fill="#6E432B"/>'
    cores = ["#D8554E", "#E9B44C", "#4E8FB0", "#F1E4CF", "#7BA267", "#B86A9C", "#E2855A"]
    for row, base in enumerate((300, 555, 790, 1010)):
        x, i = 462, row * 3
        while x < 1060:
            wd = 34 + (i * 13) % 30
            hh = 135 + (i * 29) % 62
            if (i + row) % 9 == 5:
                x += 90
                i += 1
                continue
            lean = -9 if (i * 7 + row) % 11 == 3 else 0
            out += (f'<g transform="rotate({lean} {x + wd / 2:.0f} {base})"><rect x="{x}" y="{base - hh}" width="{wd}" height="{hh}" rx="6" fill="{cores[i % 7]}" '
                    f'stroke="{OUT}" stroke-width="4"/><rect x="{x + 6}" y="{base - hh + 22}" width="{wd - 12}" height="9" rx="4" fill="#FFF6E4" opacity="0.75"/></g>')
            x += wd + (12 if lean else 3)
            i += 1
        out += f'<rect x="444" y="{base}" width="668" height="26" fill="url(#esMadeira)" stroke="{OUT}" stroke-width="5"/>'
    # moldura com peixe e relógio
    out += (f'<rect x="95" y="225" width="220" height="180" rx="12" fill="#F4E7CF" stroke="{OUT}" stroke-width="8"/>'
            '<path d="M135 320 Q185 262 245 315 L280 285 L280 355 L245 320 Q185 375 135 320 Z" fill="#E9B44C"/><circle cx="162" cy="311" r="6" fill="#2B2B2B"/>')
    # janela com sol da tarde
    out += (f'<rect x="28" y="520" width="310" height="370" rx="20" fill="#F7EFE0" stroke="{OUT}" stroke-width="8"/>'
            f'<rect x="50" y="542" width="266" height="326" fill="url(#esCeu)" stroke="{OUT}" stroke-width="5"/>'
            '<circle cx="128" cy="640" r="120" fill="url(#esLuz)"/><circle cx="128" cy="640" r="38" fill="#FFF6C9"/>'
            '<path d="M52 800 Q110 740 180 790 Q250 725 314 775 L314 866 L52 866 Z" fill="#E7A566"/>'
            f'<path d="M183 542 L183 868 M50 705 L316 705" stroke="#F7EFE0" stroke-width="14"/>'
            f'<path d="M10 500 Q90 560 55 700 Q38 800 68 900 L-10 900 L-10 500 Z" fill="#E2855A" stroke="{OUT}" stroke-width="6"/>'
            f'<rect x="-10" y="490" width="390" height="20" rx="10" fill="#8E5A38" stroke="{OUT}" stroke-width="5"/>')
    out += _planta(388, 500, 0.7, 2 * math.sin(2 * math.pi * t / 5))
    # secretária
    out += (f'<rect x="-10" y="1215" width="1100" height="720" fill="url(#esMadeira)" stroke="{OUT}" stroke-width="8"/>'
            f'<rect x="-10" y="1215" width="1100" height="22" fill="#F0BC84"/>'
            '<path d="M40 1430 Q200 1415 270 1440 M30 1640 Q300 1615 600 1650 M660 1760 Q850 1735 1050 1770 M90 1800 Q250 1785 420 1812" '
            'fill="none" stroke="#9A5A30" stroke-width="5" stroke-linecap="round" opacity="0.7"/>')
    return out


def feixes():
    """Luz quente da janela a atravessar a sala (desenhada por cima do cenário)."""
    return ('<polygon points="50,560 320,545 1090,1500 1090,1780 520,1600" fill="#FFD98A" opacity="0.09"/>'
            '<polygon points="50,700 250,640 760,1700 330,1760" fill="#FFD98A" opacity="0.08"/>'
            '<ellipse cx="120" cy="760" rx="520" ry="560" fill="url(#esLuz)" opacity="0.28"/>')


def caneca(t, x=165, y=1560):
    out = ""
    for i in range(3):
        u = (t / 2.5 + i / 3) % 1
        xx = x - 30 + 30 * i + 12 * math.sin(2 * math.pi * (u * 1.4 + i / 3))
        out += (f'<path d="M{xx:.0f} {y - 110 - 90 * u:.0f} q-16 -22 0 -40 q16 -20 0 -38" fill="none" stroke="#FFFFFF" stroke-width="9" '
                f'stroke-linecap="round" opacity="{0.8 * math.sin(math.pi * u):.2f}"/>')
    out += f'<ellipse cx="{x + 6}" cy="{y + 62}" rx="100" ry="22" fill="#3A2410" opacity="0.22"/>'
    out += (f'<path d="M{x + 55} {y - 60} q62 4 48 52 q-10 36 -56 28" fill="none" stroke="{OUT}" stroke-width="24"/>'
            f'<path d="M{x + 55} {y - 60} q62 4 48 52 q-10 36 -56 28" fill="none" stroke="#F4F1EA" stroke-width="11"/>'
            f'<path d="M{x - 68} {y - 88} L{x + 68} {y - 88} L{x + 58} {y + 54} Q{x} {y + 76} {x - 58} {y + 54} Z" fill="#F4F1EA" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
            f'<ellipse cx="{x}" cy="{y - 88}" rx="68" ry="15" fill="#8A5A34" stroke="{OUT}" stroke-width="6"/>'
            f'<circle cx="{x}" cy="{y - 16}" r="28" fill="#E9B44C"/>')
    return out


def livros():
    out = f'<ellipse cx="{FX}" cy="1372" rx="190" ry="28" fill="#3A2410" opacity="0.22"/>'
    for x, y, w, h, c in [(28, 1320, 330, 52, "#4E8FB0"), (48, 1276, 292, 46, "#E9B44C"), (36, 1236, 306, 42, "#D8554E")]:
        out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{c}" stroke="{OUT}" stroke-width="6"/>'
                f'<rect x="{x + w - 50}" y="{y + 9}" width="38" height="{h - 18}" rx="5" fill="#FFF6E4"/>')
    return out


def peixe(t, face="julga", dx=0.0, dy=0.0, turn=1, tilt=0.0, fin_face=0.0):
    """Peixe lilás de sobrancelhas grossas. face: julga | choque | olha | suspiro. (0,0) = centro do aquário."""
    bob = 6 * math.sin(2 * math.pi * t / 2.0)
    wag = 14 * math.sin(2 * math.pi * t * 2.0)
    g = f'<g transform="translate({dx:.1f},{dy + bob:.1f}) rotate({tilt:.1f}) scale({turn},1)">'
    g += (f'<path d="M-62 8 Q-132 {-48 + wag:.0f} -116 10 Q-132 {70 + wag:.0f} -62 24 Z" fill="#E58FD0" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
          f'<path d="M-20 -58 Q-6 -112 44 -64 Z" fill="#E58FD0" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
          f'<ellipse cx="8" cy="10" rx="84" ry="72" fill="url(#esPeixe)" stroke="{OUT}" stroke-width="7"/>'
          '<ellipse cx="14" cy="46" rx="56" ry="28" fill="#E7D4FF" opacity="0.75"/>'
          '<path d="M-44 -4 q14 14 0 28 M-22 -30 q14 14 0 28" fill="none" stroke="#C9A8F8" stroke-width="5" stroke-linecap="round"/>')
    big = face == "choque"
    r = 30 if big else 25
    for ex in (0, 56):
        g += f'<circle cx="{ex}" cy="-10" r="{r}" fill="#FFFFFF" stroke="{OUT}" stroke-width="5"/>'
        if face == "suspiro":
            g += f'<path d="M{ex - 16} -8 Q{ex} 4 {ex + 16} -8" fill="none" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>'
        else:
            px = ex + (0 if face in ("olha", "choque") else 8)
            py = -10 if face in ("olha", "choque") else -2
            g += f'<circle cx="{px}" cy="{py}" r="{7 if big else 10}" fill="#2B2B2B"/><circle cx="{px + 3}" cy="{py - 4}" r="3" fill="#FFFFFF"/>'
        if face in ("julga", "olha"):            # pálpebra pesada
            g += (f'<path d="M{ex - r} -10 A{r} {r} 0 0 1 {ex + r} -10 Z" fill="#9A72DA" stroke="{OUT}" stroke-width="5"/>')
    if face == "choque":
        g += f'<path d="M-24 -56 Q-2 -72 18 -58 M40 -58 Q60 -72 84 -56" fill="none" stroke="{OUT}" stroke-width="10" stroke-linecap="round"/>'
        g += f'<ellipse cx="50" cy="40" rx="15" ry="19" fill="#5A2A55" stroke="{OUT}" stroke-width="5"/>'
    else:
        lift = -14 if face == "julga" else 0     # uma sobrancelha levantada
        g += (f'<path d="M-26 -40 L24 -34 M34 {-38 + lift} L84 {-48 + lift}" fill="none" stroke="{OUT}" stroke-width="11" stroke-linecap="round"/>')
        g += f'<path d="M26 46 Q48 30 72 42" fill="none" stroke="{OUT}" stroke-width="8" stroke-linecap="round"/>'
    # barbatana (vai à cara no desânimo)
    fx, fy, fr = -6 + 16 * fin_face, 44 - 60 * fin_face, 25 - 45 * fin_face
    g += (f'<g transform="translate({fx:.0f},{fy:.0f}) rotate({fr + 8 * math.sin(2 * math.pi * t * 1.5) * (1 - fin_face):.0f}) scale({1 + .55 * fin_face:.2f},{1 + .7 * fin_face:.2f})">'
          f'<path d="M-30 0 Q0 -34 46 -8 Q52 8 36 14 Q44 24 22 26 Q-2 32 -30 0 Z" fill="#E58FD0" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/></g>')
    return g + "</g>"


def aquario(t, x=FX, y=FYB, **fish):
    out = f'<g transform="translate({x},{y})">'
    out += '<circle r="142" fill="url(#esAgua)"/><g clip-path="url(#esBola)">'
    out += '<path d="M-150 98 Q-70 72 0 100 Q80 122 150 90 L150 160 L-150 160 Z" fill="#E9C98A"/>'
    for i, (px, h) in enumerate([(-98, 96), (-78, 66), (100, 80)]):
        s = 10 * math.sin(2 * math.pi * t / 2.5 + i)
        out += f'<path d="M{px} 112 Q{px + s:.0f} {112 - h / 2:.0f} {px - s:.0f} {112 - h}" fill="none" stroke="#3F9A6B" stroke-width="15" stroke-linecap="round"/>'
    out += peixe(t, **fish)
    for i in range(4):
        u = (t / 1.25 + i / 4) % 1
        out += (f'<circle cx="{68 + 14 * math.sin(u * 9 + i):.0f}" cy="{20 - 135 * u:.0f}" r="{5 + 5 * u:.1f}" fill="none" '
                f'stroke="#FFFFFF" stroke-width="4" opacity="{math.sin(math.pi * u):.2f}"/>')
    out += '<path d="M-150 -92 Q-75 -82 0 -92 Q75 -102 150 -92 L150 -160 L-150 -160 Z" fill="#E9FAFF" opacity="0.85"/></g>'
    out += (f'<circle r="142" fill="none" stroke="{OUT}" stroke-width="8"/>'
            '<path d="M-112 -30 Q-108 -92 -50 -116" fill="none" stroke="#FFFFFF" stroke-width="13" stroke-linecap="round" opacity="0.8"/>'
            f'<rect x="-90" y="-156" width="180" height="28" rx="14" fill="#DDF5FB" stroke="{OUT}" stroke-width="7"/></g>')
    return out


def notebook_tras():
    x0, y0, x1, y1 = SCR
    return (f'<ellipse cx="690" cy="1516" rx="430" ry="34" fill="#3A2410" opacity="0.2"/>'
            f'<rect x="{x0 - 24}" y="{y0 - 24}" width="{x1 - x0 + 48}" height="{y1 - y0 + 52}" rx="28" fill="#3F4756" stroke="{OUT}" stroke-width="8"/>'
            f'<circle cx="{(x0 + x1) // 2}" cy="{y0 - 12}" r="5" fill="#8FA3BD"/>')


def notebook_base(pressed=()):
    """Base do notebook com o teclado em perspetiva. pressed: índices de teclas em baixo."""
    out = (f'<path d="M356 1148 L1034 1148 L1076 1470 L304 1470 Z" fill="url(#esPortatil)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
           f'<path d="M304 1470 L1076 1470 L1066 1508 L314 1508 Z" fill="#7D8A9C" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
           '<path d="M390 1172 L1000 1172 L1030 1392 L352 1392 Z" fill="#6B7688"/>')
    k = 0
    for row in range(5):
        y = 1180 + row * 42
        xa, xb = 388 - row * 7.6, 1002 + row * 5.6
        n = 11
        wd = (xb - xa) / n
        for c in range(n):
            d = 6 if k in pressed else 0
            out += f'<rect x="{xa + c * wd + 4:.0f}" y="{y + d}" width="{wd - 8:.0f}" height="{32 - d}" rx="7" fill="{"#FFE08A" if d else "#F4F6F9"}" stroke="#4B5566" stroke-width="3"/>'
            k += 1
    out += '<rect x="580" y="1402" width="220" height="56" rx="12" fill="#B9C4D2" stroke="#6B7688" stroke-width="4"/>'
    return out


def ecra_documento(t, n_m):
    """Ecrã: relatório normal; com n_m > 0 enche-se de 'mmmm'."""
    x0, y0, x1, y1 = SCR
    g = f'<g clip-path="url(#esEcra)"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#FDFCF8"/>'
    g += f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="62" fill="#3F6FB0"/>'
    g += txt(x0 + 26, y0 + 43, "Relatório", 32, "#FFFFFF", "start")
    for i, c in enumerate(("#F6C343", "#7BC47F", "#E8605A")):
        g += f'<circle cx="{x1 - 100 + i * 36}" cy="{y0 + 31}" r="11" fill="{c}"/>'
    if n_m <= 0:
        g += txt(x0 + 34, y0 + 132, "Entrega: hoje", 46, "#2B2B2B", "start")
        for i, ln in enumerate((520, 560, 470, 540, 390)):
            g += f'<rect x="{x0 + 34}" y="{y0 + 168 + i * 50}" width="{ln}" height="20" rx="10" fill="#C9CFD9"/>'
        g += (f'<rect x="{x0 + 34}" y="{y0 + 420}" width="260" height="20" rx="10" fill="#C9CFD9"/>')
        if (t * 2) % 1 < 0.6:
            g += f'<rect x="{x0 + 304}" y="{y0 + 408}" width="7" height="44" fill="#2B2B2B"/>'
    else:
        per = 11
        rows = []
        left = int(n_m)
        while left > 0:
            rows.append("m" * min(per, left))
            left -= per
        vis = rows[-6:]
        for i, r in enumerate(vis):
            g += txt(x0 + 20, y0 + 122 + i * 58, r, 50, "#2B2B2B", "start")
        pg = 1 + max(0, len(rows) - 6) // 3
        g += f'<rect x="{x0}" y="{y1 - 44}" width="{x1 - x0}" height="44" fill="#E6E9EF"/>'
        g += txt(x0 + 20, y1 - 12, f"Página {pg}", 28, "#4B5566", "start")
    return g + "</g>"


def ecra_chamando(t):
    x0, y0, x1, y1 = SCR
    cx = (x0 + x1) // 2
    p = (t * 2.5) % 1
    return (f'<g clip-path="url(#esEcra)"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#243049"/>'
            f'<circle cx="{cx}" cy="{y0 + 195}" r="{70 + 70 * p:.0f}" fill="none" stroke="#7BC47F" stroke-width="10" opacity="{1 - p:.2f}"/>'
            f'<circle cx="{cx}" cy="{y0 + 195}" r="74" fill="#5BB563"/>'
            f'<rect x="{cx - 42}" y="{y0 + 172}" width="56" height="46" rx="10" fill="#FFFFFF"/><polygon points="{cx + 18},{y0 + 195} {cx + 46},{y0 + 172} {cx + 46},{y0 + 218}" fill="#FFFFFF"/>'
            + txt(cx, y0 + 330, "Reunião da equipe", 42, "#FFFFFF") + txt(cx, y0 + 384, "Entrando...", 36, "#A9C2E8") + "</g>")


# ---------- mãos ----------

def _mao(x, y, lado, ang):
    """Manga e mão vistas de cima; (x, y) = nós dos dedos."""
    g = f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f}) scale({lado},1)">'
    g += (f'<path d="M-58 120 L62 120 L130 620 L-60 620 Z" fill="url(#esCamisola)" stroke="{OUT}" stroke-width="8" stroke-linejoin="round"/>'
          f'<rect x="-66" y="112" width="136" height="42" rx="18" fill="#5F80BC" stroke="{OUT}" stroke-width="7"/>')
    for i, (fx, fy) in enumerate([(-48, -4), (-14, -24), (20, -22), (52, 0)]):
        g += f'<rect x="{fx - 18}" y="{fy - 36}" width="36" height="96" rx="18" fill="#E8AE86" stroke="{OUT}" stroke-width="6"/>'
    g += (f'<path d="M-66 34 Q-70 118 -40 130 L46 130 Q72 110 70 36 Q40 12 0 14 Q-40 12 -66 34 Z" fill="#E8AE86"/>'
          f'<path d="M-66 30 Q-70 118 -40 130 M70 32 Q72 110 46 130" fill="none" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/>'
          f'<path d="M58 62 Q112 34 104 0 Q92 -16 76 6 Q70 34 46 42" fill="#E8AE86" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/></g>')
    return g


def maos(t, away):
    """away: 0 a teclar, 1 afastadas (fora do ecrã)."""
    if away >= 0.999:
        return ""
    k = ease(away)
    out = ""
    for x, lado, ang, ph in ((480, 1, 14, 0.0), (890, -1, -14, 0.5)):
        tap = 14 * max(0.0, math.sin(2 * math.pi * (5 * t + ph)))
        out += _mao(x - lado * 260 * k, 1400 + tap * (1 - k) + 640 * k - 90 * math.sin(math.pi * min(1, away * 2.5)) * (away < 0.4),
                    lado, ang - lado * 18 * k)
    return out


# ---------- videochamada ----------

def _sem_sombra(s):
    return re.sub(r'fill="#3A2410" opacity="[\d.]+"', 'fill="#3A2410" opacity="0"', s)


def outro_gato(n, cores, expr, mouth=0.0, gola=("#D8343A", "#EE5A60", "#B8262C")):
    """Outro gato no mesmo estilo (desenho do Mochi recolorido, com ids de gradiente próprios)."""
    s = _sem_sombra(mochi(expr, False, mouth_open=mouth))
    for i in ("gb", "gc", "ge"):
        s = s.replace(f'id="{i}"', f'id="{i}{n}"').replace(f"url(#{i})", f"url(#{i}{n})")
    for a, b in zip(("#F7B35E", "#F2A14A", "#E08A34", "#8A4A1E"), cores):
        s = s.replace(a, b)
    for a, b in zip(("#D8343A", "#EE5A60", "#B8262C"), gola):
        s = s.replace(f'fill="{a}"', f'fill="{b}"')
    return s


OCULOS = ('<g fill="none" stroke="#2B3A55" stroke-width="7"><circle cx="148" cy="161" r="27"/><circle cx="232" cy="161" r="27"/>'
          '<path d="M175 158 Q190 148 205 158"/></g>')
GRAVATA = ('<g stroke="#1E2A4A" stroke-width="4" stroke-linejoin="round"><polygon points="176,240 204,240 198,262 182,262" fill="#2F4675"/>'
           '<polygon points="182,262 198,262 214,330 190,352 166,330" fill="#3F5C99"/></g>')
LACO = ('<g transform="translate(248,92)" stroke="#8A3550" stroke-width="5" stroke-linejoin="round" fill="#F07A9E">'
        '<path d="M0 0 L-34 -22 L-34 22 Z"/><path d="M0 0 L34 -22 L34 22 Z"/><circle r="10"/></g>')


def mosaico(t, x, y, w, h, idx, nome, gato, fundo_cor, meow, acess="", zz=False, rot=-72):
    """Uma janela da reunião: um gato esparramado num teclado. (x, y) = canto superior esquerdo."""
    g = (f'<clipPath id="tile{idx}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24"/></clipPath><g clip-path="url(#tile{idx})">'
         f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fundo_cor}"/>')
    if idx % 2 == 0:
        g += (f'<rect x="{x + 28}" y="{y + 40}" width="92" height="112" rx="10" fill="#FFF3CF" stroke="{OUT}" stroke-width="6"/>'
              f'<path d="M{x + 74} {y + 40} V{y + 152} M{x + 28} {y + 96} H{x + 120}" stroke="{OUT}" stroke-width="5"/>')
    else:
        g += f'<rect x="{x + w - 190}" y="{y + 92}" width="170" height="16" rx="6" fill="#8E5A38"/>'
        for i, c in enumerate(("#D8554E", "#E9B44C", "#4E8FB0", "#7BA267")):
            g += f'<rect x="{x + w - 176 + i * 30}" y="{y + 34 + i % 2 * 10}" width="26" height="{58 - i % 2 * 10}" rx="5" fill="{c}" stroke="{OUT}" stroke-width="4"/>'
    ky = y + h - 130
    g += (f'<path d="M{x + 40} {ky} L{x + w - 40} {ky} L{x + w - 10} {ky + 140} L{x + 10} {ky + 140} Z" fill="#C3CCD8" stroke="{OUT}" stroke-width="6"/>')
    for row in range(3):
        for c in range(9):
            g += f'<rect x="{x + 58 + c * (w - 116) / 9 - row * 3:.0f}" y="{ky + 14 + row * 28}" width="{(w - 116) / 9 - 8:.0f}" height="19" rx="5" fill="#F4F6F9" stroke="#4B5566" stroke-width="2"/>'
    breathe = 1 + 0.025 * math.sin(2 * math.pi * t * 0.9 + idx)
    g += (f'<g transform="translate({x + w / 2 + 8:.0f},{y + h - 170}) rotate({rot}) scale({1.02 * breathe:.3f}) translate(-190,-230)">'
          f'{gato}{acess}</g>')
    if zz:
        for i in range(3):
            u = (t * 0.7 + i / 3) % 1
            g += txt(x + 62 + 46 * u, y + h - 190 - 130 * u, "z", int(30 + 30 * u), "#FFFFFF", "middle", True,
                     f'opacity="{math.sin(math.pi * u):.2f}" stroke="{OUT}" stroke-width="2"')
    g += (f'<rect x="{x + 14}" y="{y + h - 62}" width="{34 + 22 * len(nome)}" height="48" rx="14" fill="#1C2233" opacity="0.85"/>'
          + txt(x + 31, y + h - 28, nome, 30, "#FFFFFF", "start"))
    g += "</g>"
    g += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="24" fill="none" stroke="{"#7BE08A" if meow > 0.05 else "#0F1422"}" '
          f'stroke-width="{10 if meow > 0.05 else 6}"/>')
    return g


def janela_chamada(t, open_t, meows):
    """Janela da reunião em coordenadas 50..1030 x 520..1500. meows: abertura da boca de cada mosaico."""
    out = ('<rect x="50" y="520" width="980" height="1000" rx="40" fill="#1C2233" stroke="#0F1422" stroke-width="10"/>'
           '<circle cx="100" cy="562" r="13" fill="#E8605A"/>' + txt(128, 574, "Reunião da equipe", 34, "#FFFFFF", "start")
           + txt(990, 574, "4 na sala", 30, "#A9C2E8", "end"))
    blocos = [
        (76, 600, "Você", _sem_sombra(mochi("sleep" if meows[0] <= 0.05 else "happy", False, mouth_open=meows[0])), "#F2C48D", "", False),
        (548, 600, "Colega", outro_gato(1, ("#C9D3DF", "#AAB8C8", "#8C9BAE", "#4C5A70"), "happy", meows[1],
                                        ("#4E8FB0", "#79B0CC", "#346C8A")), "#9CC9BE", OCULOS, False),
        (76, 1048, "Cliente", outro_gato(2, ("#FFF8EE", "#F3E3CC", "#DCC3A2", "#7A5A45"), "sleep" if meows[2] <= 0.05 else "normal", meows[2],
                                         ("#B86A9C", "#D190BA", "#8F4A76")), "#C9B3E0", LACO, False),
        (548, 1048, "Chefe", outro_gato(3, ("#C2B5AA", "#A39488", "#86766B", "#4A3B33"), "sleep", meows[3],
                                        ("#F4F1EA", "#FFFFFF", "#D9D3C6")), "#A7B9DA", GRAVATA, True),
    ]
    for i, (x, y, nome, gato, cor, ac, zz) in enumerate(blocos):
        k = clamp((t - open_t - 0.15 - 0.28 * i) / 0.22)
        if i == 0:
            k = 1
        if k <= 0:
            out += f'<rect x="{x}" y="{y}" width="456" height="428" rx="24" fill="#2B344C"/>'
            continue
        sc = 1 + 0.09 * math.sin(math.pi * k)
        out += (f'<g transform="translate({x + 228},{y + 214}) scale({(0.3 + 0.7 * ease(k)) * sc:.3f}) translate({-x - 228},{-y - 214})">'
                + mosaico(t, x, y, 456, 428, i, nome, gato, cor, meows[i], ac, zz) + "</g>")
    return out


# ---------- efeitos ----------

def pof(k, x, y):
    """Nuvem de pó e teclas a saltar na aterragem; k de 0 a 1."""
    if not 0 <= k < 1:
        return ""
    out = ""
    for i in range(8):
        a = math.pi * (0.05 + 0.9 * i / 7)
        d = 150 + 170 * ease(k)
        out += (f'<circle cx="{x - math.cos(a) * d * 1.35:.0f}" cy="{y + 60 - math.sin(a) * 40 * k:.0f}" r="{34 * (1 - k) + 10:.0f}" '
                f'fill="#FFF6EA" opacity="{0.85 * (1 - k):.2f}"/>')
    for i, (vx, vy, letra) in enumerate([(-300, -430, "m"), (-150, -560, "Q"), (180, -520, "m"), (310, -380, "Esc")]):
        px, py = x + vx * k, y + vy * k + 620 * k * k
        out += (f'<g transform="translate({px:.0f},{py:.0f}) rotate({(i * 2 - 3) * 180 * k:.0f})" opacity="{1 - k * k:.2f}">'
                f'<rect x="-32" y="-30" width="64" height="60" rx="12" fill="#F4F6F9" stroke="#4B5566" stroke-width="6"/>'
                + txt(0, 11, letra, 30 if len(letra) > 1 else 40, "#2B2B2B") + "</g>")
    return out


def tracos(x, y, op, r=90):
    if op <= 0.02:
        return ""
    out = ""
    for a in (-150, -118, -90, -62, -30):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out += (f'<path d="M{x + c * r:.0f} {y + s * r:.0f} L{x + c * (r + 52):.0f} {y + s * (r + 52):.0f}" stroke="#FFF6EA" '
                f'stroke-width="13" stroke-linecap="round" opacity="{op:.2f}"/>')
    return out


def coracao(x, y, s, op):
    if op <= 0.02:
        return ""
    return (f'<path transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" d="M0 22 C-44 -6 -30 -40 0 -16 C30 -40 44 -6 0 22 Z" '
            f'fill="#F26D7D" stroke="{OUT}" stroke-width="5" opacity="{op:.2f}"/>')


def ecra_reuniao(t, open_t, meows):
    """A reunião em miniatura dentro do ecrã do notebook (grelha inteira, ajustada ao ecrã)."""
    x0, y0, x1, y1 = SCR
    s = (x1 - x0) / 928
    return (f'<g clip-path="url(#esEcra)"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#1C2233"/>'
            f'<g transform="translate({(x0 + x1) / 2:.1f},{y0}) scale({s:.3f},{s * 0.9:.3f}) translate(-540,-590)">'
            f'{janela_chamada(t, open_t, meows)}</g></g>')
