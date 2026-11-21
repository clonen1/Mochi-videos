"""Adereços do jardim para 'O Mochi tenta ser jardineiro' (coordenadas locais; origem indicada em cada função)."""
import math

from mochi_longo import INK, H, W

HAT = ('<ellipse cx="190" cy="122" rx="122" ry="24" fill="#E8C66A" stroke="#2B2B2B" stroke-width="4"/>'
       '<path d="M128 118 Q132 56 190 52 Q248 56 252 118 Z" fill="#F0D488" stroke="#2B2B2B" stroke-width="4" stroke-linejoin="round"/>'
       '<rect x="130" y="98" width="120" height="16" rx="6" fill="#D8343A" stroke="#2B2B2B" stroke-width="3"/>')

SOIL = "#7A4E2E"


def garden_bg():
    out = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9FD8F4"/>'
           '<stop offset="1" stop-color="#EAF7E4"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
           f'<circle cx="1640" cy="150" r="78" fill="#FFE27A" stroke="{INK}" stroke-width="6"/>')
    for cx, cy, s in [(300, 170, 1.0), (880, 110, 0.8), (1250, 230, 1.1)]:
        out += (f'<g transform="translate({cx},{cy}) scale({s})" fill="#FFFFFF" stroke="#CFE3EE" stroke-width="5">'
                '<ellipse cx="0" cy="0" rx="110" ry="34"/><ellipse cx="-50" cy="-24" rx="54" ry="36"/><ellipse cx="30" cy="-34" rx="64" ry="42"/></g>')
    out += (f'<path d="M0 640 Q300 500 640 620 Q960 520 1300 620 Q1620 520 1920 610 L1920 800 L0 800 Z" fill="#A9DE98" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M0 700 Q400 620 800 690 Q1200 630 1500 690 Q1760 640 1920 690 L1920 800 L0 800 Z" fill="#8FD27A"/>')
    # cerca
    out += f'<rect x="0" y="650" width="{W}" height="16" fill="#E9D6B0" stroke="{INK}" stroke-width="4"/><rect x="0" y="730" width="{W}" height="16" fill="#E9D6B0" stroke="{INK}" stroke-width="4"/>'
    for i in range(-20, W, 110):
        out += f'<path d="M{i} 770 L{i} 610 L{i + 36} 580 L{i + 72} 610 L{i + 72} 770 Z" fill="#F4E6C8" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    # relva
    out += f'<rect y="770" width="{W}" height="{H - 770}" fill="#7FCB6A"/><rect y="760" width="{W}" height="16" fill="#69B456"/>'
    for j, y in enumerate((830, 920, 1010)):
        out += f'<rect y="{y}" width="{W}" height="42" fill="#74C25F" opacity="0.7"/>'
    for i in range(0, W, 190):
        out += f'<path d="M{i + 40} 800 l8 -26 l8 26 M{i + 56} 800 l9 -20 l8 20" stroke="#4FA35A" stroke-width="5" fill="none" stroke-linecap="round"/>'
    for i, c in enumerate(["#F7B6C8", "#FFE27A", "#FFFFFF", "#F7B6C8"]):
        x = 130 + i * 520
        out += (f'<line x1="{x}" y1="810" x2="{x}" y2="780" stroke="#4FA35A" stroke-width="5"/>'
                f'<circle cx="{x}" cy="772" r="12" fill="{c}" stroke="{INK}" stroke-width="3"/><circle cx="{x}" cy="772" r="4" fill="#F6C343"/>')
    return out


def bed(cx, cy=935, rx=250, ry=46):
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{SOIL}" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="{cx}" cy="{cy - 6}" rx="{rx - 26}" ry="{ry - 14}" fill="#8A5A3A"/>')


def hole(cx, cy=935, rx=64, ry=18):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#3E2A1A" stroke="{INK}" stroke-width="5"/>'


def mound(cx, cy=935, s=1.0):
    return (f'<g transform="translate({cx},{cy}) scale({s:.3f})"><path d="M-96 0 Q-80 -74 0 -84 Q80 -74 96 0 Z" fill="#8A5A3A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            '<circle cx="-34" cy="-30" r="7" fill="#6B4528"/><circle cx="30" cy="-44" r="8" fill="#6B4528"/><circle cx="44" cy="-18" r="6" fill="#6B4528"/></g>')


def seed(rot=0.0):
    return (f'<g transform="rotate({rot:.0f})"><ellipse rx="14" ry="21" fill="#C98B4E" stroke="{INK}" stroke-width="4"/>'
            '<path d="M0 -14 L0 14" stroke="#8A5A2E" stroke-width="3"/></g>')


def sprout(h, wob=0.0):
    """Rebento: base na origem, h = altura."""
    if h < 4:
        return ""
    k = min(1.0, h / 90)
    return (f'<g><path d="M0 0 Q{wob:.1f} {-h * 0.5:.1f} {wob * 1.5:.1f} {-h:.1f}" stroke="#4FA35A" stroke-width="11" fill="none" stroke-linecap="round"/>'
            f'<g transform="translate({wob * 1.5:.1f},{-h:.1f})"><ellipse cx="-30" cy="-4" rx="{34 * k:.0f}" ry="{16 * k:.0f}" transform="rotate(-25 -30 -4)" fill="#7FD070" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="30" cy="-4" rx="{34 * k:.0f}" ry="{16 * k:.0f}" transform="rotate(25 30 -4)" fill="#7FD070" stroke="{INK}" stroke-width="4"/></g></g>')


def roots():
    return ('<path d="M0 0 Q-10 40 -30 70 M0 0 Q4 50 6 90 M0 0 Q14 40 36 66" stroke="#E9D6B0" stroke-width="6" fill="none" stroke-linecap="round"/>'
            '<circle cx="-30" cy="70" r="5" fill="#8A5A3A"/><circle cx="36" cy="66" r="5" fill="#8A5A3A"/>')


def soil_burst(lt, t0, x, y, n=10, dur=0.9):
    u = (lt - t0) / dur
    if not 0 <= u < 1:
        return ""
    out = ""
    for i in range(n):
        a = -math.pi * (0.15 + 0.7 * ((i * 0.618) % 1))
        v = 260 + 150 * ((i * 0.37) % 1)
        px = x + math.cos(a) * v * u * dur * 1.1
        py = y + math.sin(a) * v * u * dur + 900 * (u * dur) ** 2
        out += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{9 + (i % 3) * 3}" fill="{["#8A5A3A", "#6B4528", "#A06A40"][i % 3]}" stroke="{INK}" stroke-width="2" opacity="{1 - u * u:.2f}"/>'
    return out


def flower(h, droop=0.0, color="#F7B6C8", wob=0.0):
    """Flor: base na origem."""
    hx = droop * 70 + wob
    hy = -h * (1 - droop * 0.5)
    out = (f'<path d="M0 0 Q{hx * 0.2:.0f} {hy * 0.5:.0f} {hx:.0f} {hy:.0f}" stroke="#4FA35A" stroke-width="10" fill="none" stroke-linecap="round"/>'
           f'<ellipse cx="{-22 + hx * 0.1:.0f}" cy="{hy * 0.45:.0f}" rx="26" ry="11" transform="rotate(-30 {-22 + hx * 0.1:.0f} {hy * 0.45:.0f})" fill="#7FD070" stroke="{INK}" stroke-width="3"/>')
    out += f'<g transform="translate({hx:.0f},{hy:.0f}) rotate({droop * 60:.0f})">'
    for i in range(6):
        a = i * math.pi / 3
        out += f'<circle cx="{math.cos(a) * 28:.0f}" cy="{math.sin(a) * 28:.0f}" r="20" fill="{color}" stroke="{INK}" stroke-width="3"/>'
    out += f'<circle r="16" fill="#F6C343" stroke="{INK}" stroke-width="3"/></g>'
    return out


def tap():
    """Torneira num poste; origem na base."""
    return (f'<rect x="-24" y="-190" width="48" height="190" rx="10" fill="#B8BCC6" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="0" y="-130" width="80" height="30" rx="8" fill="#8A8FA3" stroke="{INK}" stroke-width="5"/>'
            f'<rect x="-8" y="-214" width="16" height="28" fill="#8A8FA3" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="0" cy="-218" rx="42" ry="12" fill="#D8343A" stroke="{INK}" stroke-width="5"/>')


def hose(x0, y0, x1, y1, sag=60):
    d = f"M{x0:.0f} {y0:.0f} C{x0 + 200:.0f} {y0 + sag:.0f} {x1 - 200:.0f} {max(y0, y1) + sag + 20:.0f} {x1:.0f} {y1:.0f}"
    return (f'<path d="{d}" stroke="{INK}" stroke-width="34" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#4FA35A" stroke-width="24" fill="none" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="#9BE08A" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.7" transform="translate(0,-6)"/>')


def nozzle(x, y, ang=0.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({ang:.0f})"><rect x="-36" y="-18" width="60" height="36" rx="10" fill="#F6C343" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M24 -14 L58 -22 L58 22 L24 14 Z" fill="#D8343A" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/></g>')


def stream(x0, y0, x1, y1, t, op=1.0, lift=120):
    cx, cy = (x0 + x1) / 2, min(y0, y1) - lift
    d = f"M{x0:.0f} {y0:.0f} Q{cx:.0f} {cy:.0f} {x1:.0f} {y1:.0f}"
    out = (f'<g opacity="{op:.2f}"><path d="{d}" stroke="#4FA3D9" stroke-width="30" fill="none" stroke-linecap="round" opacity="0.9"/>'
           f'<path d="{d}" stroke="#BFE6FA" stroke-width="16" fill="none" stroke-linecap="round"/>'
           f'<path d="{d}" stroke="#FFFFFF" stroke-width="6" fill="none" stroke-dasharray="26 40" stroke-dashoffset="{-t * 260 % 66:.0f}" stroke-linecap="round"/>')
    for i in range(7):
        a = -math.pi * (i / 6)
        r = 30 + 22 * ((i * 0.7 + t * 5) % 1)
        out += f'<circle cx="{x1 + math.cos(a) * r * 1.6:.0f}" cy="{y1 + math.sin(a) * r:.0f}" r="{7 + (i % 3) * 2}" fill="#BFE6FA" stroke="#4FA3D9" stroke-width="3"/>'
    return out + '</g>'


def puddle(cx, cy, w, h):
    if w < 10:
        return ""
    return (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{w / 2:.0f}" ry="{h / 2:.0f}" fill="#7EC8F2" stroke="#4FA3D9" stroke-width="5" opacity="0.92"/>'
            f'<ellipse cx="{cx - w * 0.12:.0f}" cy="{cy - h * 0.12:.0f}" rx="{w * 0.28:.0f}" ry="{h * 0.14:.0f}" fill="#FFFFFF" opacity="0.5"/>')


def wet(t, k):
    """Extra de Mochi encharcado (espaço 380x400): película azul e pingos."""
    if k <= 0.01:
        return ""
    out = (f'<ellipse cx="190" cy="250" rx="112" ry="138" fill="#4FA3D9" opacity="{0.30 * k:.2f}"/>'
           f'<ellipse cx="190" cy="170" rx="104" ry="86" fill="#4FA3D9" opacity="{0.22 * k:.2f}"/>')
    for i in range(7):
        u = (t * 1.3 + i * 0.37) % 1
        out += f'<path d="M{80 + i * 32} {150 + u * 230:.0f} q-7 12 0 18 q7 -6 0 -18Z" fill="#7EC8F2" stroke="#4FA3D9" stroke-width="2" opacity="{k * (1 - u):.2f}"/>'
    return out


def carrot_plant(rise=0.0, clipped=True, cid="cg", sway=0.0):
    """Cenoura: origem ao nível do chão. rise = quanto já saiu. Folhas por cima, corpo laranja por baixo."""
    body = (f'<path d="M-36 -2 Q-40 20 -22 70 Q-8 150 0 215 Q8 150 22 70 Q40 20 36 -2 Z" fill="#F28C28" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M-24 40 L-6 40 M10 90 L26 90 M-10 140 L4 140" stroke="#C96A14" stroke-width="5" stroke-linecap="round"/>')
    leaves = ""
    for ang, ln in [(-34, 110), (0, 140), (34, 110), (-16, 100), (18, 100)]:
        a = math.radians(ang + sway)
        ex, ey = math.sin(a) * ln, -math.cos(a) * ln
        leaves += (f'<path d="M0 -4 L{ex:.0f} {ey:.0f}" stroke="#4FA35A" stroke-width="12" stroke-linecap="round"/>'
                   f'<ellipse cx="{ex:.0f}" cy="{ey:.0f}" rx="16" ry="30" transform="rotate({ang + sway:.0f} {ex:.0f} {ey:.0f})" fill="#7FD070" stroke="{INK}" stroke-width="4"/>')
    inner = f'<g transform="translate(0,{-rise:.0f})">{body}{leaves}</g>'
    if clipped:
        return (f'<defs><clipPath id="{cid}"><rect x="-400" y="-2000" width="800" height="2000"/></clipPath></defs>'
                f'<g clip-path="url(#{cid})">{inner}</g>')
    return inner


def worm(t, h):
    if h < 6:
        return ""
    pts = [(18 * math.sin(t * 6 + i * 0.8), -h * i / 12) for i in range(13)]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    hx, hy = pts[-1]
    return (f'<path d="{d}" stroke="{INK}" stroke-width="38" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" stroke="#F4A6B0" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{hx - 7:.0f}" cy="{hy - 4:.0f}" r="5" fill="{INK}"/><circle cx="{hx + 8:.0f}" cy="{hy - 4:.0f}" r="5" fill="{INK}"/>'
            f'<path d="M{hx - 6:.0f} {hy + 6:.0f} q6 7 12 0" stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')


def bird(t, s=1.0):
    fl = 38 * math.sin(t * 28)
    return (f'<g transform="scale({s})"><path d="M-52 0 L-110 -20 L-104 14 Z" fill="#4A7FB5" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="0" rx="58" ry="42" fill="#6FA8DC" stroke="{INK}" stroke-width="5"/><ellipse cx="6" cy="14" rx="38" ry="24" fill="#EAF3FB"/>'
            f'<circle cx="52" cy="-30" r="30" fill="#6FA8DC" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M78 -34 L108 -26 L78 -18 Z" fill="#F6A53A" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<circle cx="60" cy="-38" r="6" fill="{INK}"/>'
            f'<ellipse cx="-8" cy="-16" rx="40" ry="16" transform="rotate({-30 + fl:.0f} -8 -16)" fill="#4A7FB5" stroke="{INK}" stroke-width="4"/></g>')


def bucket():
    return (f'<path d="M-80 -150 Q0 -230 80 -150" stroke="{INK}" stroke-width="6" fill="none"/>'
            f'<path d="M-70 0 L70 0 L86 -150 L-86 -150 Z" fill="#4FA3D9" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="-150" rx="86" ry="16" fill="#3B8AC0" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="-60" y="-100" width="22" height="80" rx="10" fill="#FFFFFF" opacity="0.35"/>')


def pot_back():
    """Vaso grande: origem no centro da boca. Parte de trás + terra."""
    return (f'<ellipse cx="0" cy="0" rx="212" ry="34" fill="#5E3B22" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="0" cy="4" rx="186" ry="22" fill="{SOIL}"/>')


def pot_front():
    return (f'<path d="M-204 8 A204 32 0 0 0 204 8 L156 196 Q0 226 -156 196 Z" fill="#D9703A" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M-222 -2 A222 36 0 0 0 222 -2 L222 52 A222 36 0 0 1 -222 52 Z" fill="#E8884A" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="-150" y="80" width="26" height="100" rx="12" fill="#FFFFFF" opacity="0.25"/>')


def catnip(g, t, bloom=1.0):
    """Erva-dos-gatos: origem na base. g 0..1 crescimento."""
    if g < 0.03:
        return ""
    out = ""
    for k, (dx, hh, ang) in enumerate([(-50, 220, -14), (0, 300, 0), (52, 240, 14), (-24, 170, -8), (28, 180, 8)]):
        h = hh * g
        sw = 8 * math.sin(t * 2 + k) * g
        x2 = dx + sw + ang * 1.2
        out += f'<path d="M{dx * 0.4:.0f} 0 Q{dx + sw * 0.3:.0f} {-h * 0.5:.0f} {x2:.0f} {-h:.0f}" stroke="#4FA35A" stroke-width="10" fill="none" stroke-linecap="round"/>'
        for j in range(3):
            yy = -h * (0.3 + 0.25 * j)
            xx = dx * 0.4 + (x2 - dx * 0.4) * (0.3 + 0.25 * j)
            for sd in (-1, 1):
                out += (f'<ellipse cx="{xx + sd * 24:.0f}" cy="{yy:.0f}" rx="{26 * g + 4:.0f}" ry="{14 * g + 3:.0f}" transform="rotate({sd * -30} {xx + sd * 24:.0f} {yy:.0f})" '
                        f'fill="#8ED77C" stroke="{INK}" stroke-width="3"/>')
        if bloom > 0.1 and g > 0.7:
            for q in range(4):
                out += f'<circle cx="{x2 + (q % 2) * 8 - 4:.0f}" cy="{-h - q * 12:.0f}" r="{9 * bloom:.0f}" fill="#B58AE0" stroke="{INK}" stroke-width="2"/>'
    return out


def swirl_bg(t, op, cx, cy):
    if op <= 0.01:
        return ""
    cols = ["#F7B6C8", "#BFA3F0", "#8FD7F2", "#FFE98A", "#9ED98F"]
    out = f'<g opacity="{op * 0.85:.2f}">'
    for i in range(9, 0, -1):
        r = i * 130 + 30 * math.sin(t * 2 + i)
        out += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r:.0f}" fill="{cols[(i + int(t * 2)) % 5]}"/>'
    for i in range(10):
        a = t * 0.6 + i * math.pi / 5
        out += f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx + math.cos(a) * 1400:.0f}" y2="{cy + math.sin(a) * 1400:.0f}" stroke="#FFFFFF" stroke-width="14" opacity="0.25"/>'
    return out + '</g>'


def heart(x, y, s, op=1.0, col="#F06A8A"):
    return (f'<path transform="translate({x:.0f},{y:.0f}) scale({s:.2f})" opacity="{op:.2f}" d="M0 20 C-40 -10 -26 -40 0 -22 C26 -40 40 -10 0 20Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
