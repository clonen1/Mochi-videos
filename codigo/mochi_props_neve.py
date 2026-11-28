"""Adereços do Short 'neve': quintal num dia de neve, porta de casa quente, degrau, neve a cair e a pata na neve."""
import math
import random

OUT = "#4A2E22"
W, H = 1080, 1920
DX0, DX1, DY0, DY1 = 170, 790, 660, 1385      # vão da porta


def defs():
    def lin(i, a, b):
        return (f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/>'
                f'<stop offset="1" stop-color="{b}"/></linearGradient>')
    return ("<defs>" + lin("nvCeu", "#6F86AE", "#C9D8EA") + lin("nvChao", "#DCE8F6", "#A9BFDD")
            + lin("nvParede", "#5F7695", "#465A78") + lin("nvDentro", "#FFE9AE", "#F4A94E")
            + lin("nvSoalho", "#C9844A", "#A76535") + lin("nvPorta", "#A8503F", "#7E382F")
            + lin("nvDegrau", "#9AA6BC", "#7A869E") + lin("nvNeve", "#FFFFFF", "#D3E1F3")
            + '<radialGradient id="nvBrilho"><stop offset="0" stop-color="#FFD27A" stop-opacity="0.55"/>'
              '<stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="nvVao"><rect x="{DX0}" y="{DY0}" width="{DX1 - DX0}" height="{DY1 - DY0}"/></clipPath></defs>')


def _pinheiro(x, y, h, cor="#3F5F6E"):
    out = f'<rect x="{x - h * .04:.0f}" y="{y - h * .14:.0f}" width="{h * .08:.0f}" height="{h * .16:.0f}" fill="#5B4034"/>'
    for i in range(3):
        base = y - h * (.12 + .25 * i)
        wid = h * (.34 - .07 * i)
        top = base - h * .38
        out += (f'<path d="M{x - wid:.0f} {base:.0f} Q{x:.0f} {base + h * .05:.0f} {x + wid:.0f} {base:.0f} L{x:.0f} {top:.0f} Z" '
                f'fill="{cor}" stroke="#2E4552" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M{x:.0f} {top:.0f} L{x + wid * .52:.0f} {base - h * .17:.0f} Q{x + wid * .25:.0f} {base - h * .13:.0f} {x + wid * .08:.0f} {base - h * .19:.0f} '
                f'Q{x - wid * .2:.0f} {base - h * .12:.0f} {x - wid * .52:.0f} {base - h * .17:.0f} Z" fill="#EEF5FF"/>')
    return out


def fundo():
    """Céu frio, colinas, pinheiros, cerca e chão de neve."""
    out = f'<rect width="{W}" height="{H}" fill="url(#nvCeu)"/>'
    out += '<path d="M0 600 Q200 470 460 570 Q700 450 1080 540 L1080 900 L0 900 Z" fill="#B4C7E2"/>'
    for x, y, h in [(60, 640, 190), (175, 625, 130), (930, 640, 260), (1055, 690, 330), (800, 600, 140)]:
        out += _pinheiro(x, y, h, "#52718A")
    out += '<path d="M0 640 Q300 590 600 640 Q850 690 1080 640 L1080 1400 L0 1400 Z" fill="#D2E0F2"/>'
    out += _pinheiro(1050, 1150, 400)
    # cerca no quintal (direita)
    for i in range(4):
        x = 868 + i * 66
        out += (f'<path d="M{x} 1330 L{x} 1130 L{x + 22} 1106 L{x + 44} 1130 L{x + 44} 1330 Z" fill="#8A6A58" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M{x - 6} 1134 Q{x + 22} 1080 {x + 50} 1134 Q{x + 22} 1120 {x - 6} 1134 Z" fill="#F4F9FF"/>')
    out += f'<rect x="860" y="1180" width="230" height="22" fill="#76594A" stroke="{OUT}" stroke-width="4"/>'
    out += '<path d="M0 1340 Q260 1300 540 1345 Q820 1385 1080 1300 L1080 1920 L0 1920 Z" fill="url(#nvChao)"/>'
    return out


def parede():
    """Fachada com o telhado coberto de neve, pingentes de gelo, candeeiro e pá."""
    out = f'<rect x="-10" y="590" width="875" height="810" fill="url(#nvParede)" stroke="{OUT}" stroke-width="7"/>'
    for y in range(650, 1390, 62):
        out += f'<path d="M-10 {y} L865 {y}" stroke="#38496A" stroke-width="5" opacity="0.55"/>'
    # telhado
    out += f'<path d="M-10 545 L850 545 L915 622 L-10 622 Z" fill="#6E3F38" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
    snow = "M-10 548 Q60 505 160 530 Q300 490 430 525 Q560 492 690 528 Q790 505 855 540 L885 578 Q850 606 815 580 Q760 612 700 584 Q620 600 560 580 Q470 616 390 584 Q300 602 230 580 Q150 612 80 584 Q30 600 -10 586 Z"
    out += f'<path d="{snow}" fill="url(#nvNeve)" stroke="#8FA6C8" stroke-width="5" stroke-linejoin="round"/>'
    for x, h in [(40, 46), (72, 28), (120, 62), (300, 34), (332, 58), (505, 40), (655, 66), (688, 32), (850, 50), (880, 30)]:
        out += f'<path d="M{x - 11} 620 L{x + 11} 620 L{x} {620 + h} Z" fill="#E6F3FF" stroke="#8FB3D9" stroke-width="3" stroke-linejoin="round"/>'
    # ombreira
    out += f'<rect x="{DX0 - 30}" y="{DY0 - 30}" width="{DX1 - DX0 + 60}" height="{DY1 - DY0 + 30}" rx="10" fill="#E9DCC6" stroke="{OUT}" stroke-width="7"/>'
    # candeeiro
    out += ('<circle cx="838" cy="850" r="120" fill="url(#nvBrilho)"/>'
            f'<path d="M812 812 L864 812 L856 884 L820 884 Z" fill="#FFD983" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M804 814 L838 784 L872 814 Z" fill="#3B3440" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M802 806 Q838 758 874 806 Q838 786 802 806 Z" fill="#F4F9FF"/>')
    # pá de neve encostada
    out += (f'<path d="M30 1040 L92 1330" stroke="{OUT}" stroke-width="24" stroke-linecap="round"/>'
            '<path d="M30 1040 L92 1330" stroke="#C99A62" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M52 1300 L130 1284 L148 1384 L60 1400 Z" fill="#C8504A" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>')
    return out


def interior():
    """Entrada quente vista pela porta."""
    w = DX1 - DX0
    out = f'<rect x="{DX0}" y="{DY0}" width="{w}" height="{DY1 - DY0}" fill="url(#nvDentro)"/>'
    # quadro de um peixe, cabide com cachecol
    out += (f'<rect x="590" y="760" width="130" height="105" rx="8" fill="#FFF4DA" stroke="{OUT}" stroke-width="7"/>'
            f'<path d="M618 812 Q650 780 684 812 Q650 844 618 812 Z M684 812 L706 792 L706 832 Z" fill="#6FA8C9" stroke="{OUT}" stroke-width="4" stroke-linejoin="round"/>'
            '<circle cx="636" cy="806" r="4" fill="#2B2B2B"/>'
            f'<rect x="300" y="770" width="170" height="18" rx="9" fill="#9A5F36" stroke="{OUT}" stroke-width="5"/>'
            f'<path d="M345 784 Q320 860 336 960 L372 956 Q362 870 378 784 Z" fill="#D8554E" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
            '<path d="M333 900 L368 898 M335 924 L370 921" stroke="#FFF1E0" stroke-width="9"/>')
    out += f'<rect x="{DX0}" y="1265" width="{w}" height="{DY1 - 1265}" fill="url(#nvSoalho)"/>'
    out += f'<path d="M{DX0} 1265 L{DX1} 1265" stroke="#8A5130" stroke-width="7"/>'
    for x in (250, 370, 480, 590, 710):
        out += f'<path d="M{x} 1268 L{480 + (x - 480) * 1.3:.0f} {DY1}" stroke="#8A5130" stroke-width="3" opacity="0.7"/>'
    out += f'<ellipse cx="480" cy="1355" rx="240" ry="28" fill="#B84A48" stroke="{OUT}" stroke-width="5"/>'
    return out


def porta(open_amt):
    """Porta que abre para dentro, dobradiça à esquerda. 0 fechada, 1 aberta."""
    w, h = DX1 - DX0, DY1 - DY0
    a = math.radians(80) * open_amt
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v):
        x = DX0 + w * u * ca
        y = DY0 + h / 2 + (v - 0.5) * h * (1 - 0.14 * sa * u)
        return f"{x:.1f},{y:.1f}"

    def poly(u0, v0, u1, v1, fill, sw):
        return (f'<polygon points="{P(u0, v0)} {P(u1, v0)} {P(u1, v1)} {P(u0, v1)}" fill="{fill}" stroke="{OUT}" '
                f'stroke-width="{sw}" stroke-linejoin="round"/>')

    out = poly(0, 0, 1, 1, "url(#nvPorta)", 7)
    out += poly(0.12, 0.07, 0.88, 0.45, "#B45A47", 5)
    out += poly(0.12, 0.53, 0.88, 0.92, "#B45A47", 5)
    hx, hy = P(0.89, 0.50).split(",")
    out += f'<circle cx="{hx}" cy="{hy}" r="{max(8, 22 * ca):.0f}" fill="#F6C343" stroke="{OUT}" stroke-width="5"/>'
    return out


def degrau(luz):
    """Degrau de pedra à frente da porta, com luz quente (0 a 1) e neve nas pontas."""
    out = (f'<path d="M140 1385 L825 1385 L872 1468 L96 1468 Z" fill="url(#nvDegrau)" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
           f'<rect x="96" y="1468" width="776" height="48" rx="8" fill="#66728A" stroke="{OUT}" stroke-width="7"/>')
    if luz > 0.02:
        out += (f'<path d="M180 1388 L780 1388 L850 1466 L120 1466 Z" fill="#FFC561" opacity="{0.45 * luz:.2f}"/>'
                f'<ellipse cx="480" cy="1640" rx="430" ry="190" fill="url(#nvBrilho)" opacity="{0.75 * luz:.2f}"/>')
    for d in ("M96 1468 Q100 1425 150 1400 Q165 1430 205 1440 Q190 1470 150 1472 Q120 1484 96 1468 Z",
              "M872 1468 Q868 1420 818 1396 Q806 1430 760 1446 Q776 1470 818 1470 Q848 1484 872 1468 Z"):
        out += f'<path d="{d}" fill="url(#nvNeve)" stroke="#8FA6C8" stroke-width="5" stroke-linejoin="round"/>'
    return out


def monte_frente():
    """Neve funda à frente do degrau e montinhos nos cantos."""
    return ('<path d="M-10 1508 Q90 1474 190 1505 Q330 1525 470 1506 Q640 1488 790 1510 Q940 1470 1090 1495 L1090 1930 L-10 1930 Z" '
            'fill="url(#nvNeve)" stroke="#9DB4D6" stroke-width="6"/>'
            '<path d="M-10 1760 Q200 1690 430 1775 Q500 1800 560 1790 Q380 1850 -10 1840 Z" fill="#C6D8EF" opacity="0.7"/>'
            '<path d="M620 1830 Q850 1700 1090 1750 L1090 1930 L640 1930 Z" fill="#CFDEF2" opacity="0.8"/>')


def buraco(x, y, op):
    """Marca funda da patinha na neve."""
    if op <= 0.01:
        return ""
    return (f'<g opacity="{op:.2f}"><ellipse cx="{x:.0f}" cy="{y + 14:.0f}" rx="82" ry="30" fill="#9AB3D9"/>'
            f'<ellipse cx="{x:.0f}" cy="{y + 20:.0f}" rx="66" ry="20" fill="#7F9AC6"/></g>')


def borda_neve(x, y, k):
    """Rebordo de neve à frente da pata, para parecer enterrada (k de 0 a 1)."""
    if k <= 0.01:
        return ""
    top = y + 42 - 38 * k
    return (f'<path d="M{x - 105:.0f} {y + 48:.0f} Q{x - 88:.0f} {top - 6:.0f} {x - 54:.0f} {top + 8:.0f} Q{x - 30:.0f} {top - 12:.0f} {x - 4:.0f} {top + 6:.0f} '
            f'Q{x + 24:.0f} {top - 14:.0f} {x + 50:.0f} {top + 5:.0f} Q{x + 88:.0f} {top - 10:.0f} {x + 105:.0f} {y + 48:.0f} '
            f'Q{x:.0f} {y + 76:.0f} {x - 105:.0f} {y + 48:.0f} Z" fill="#FFFFFF" stroke="#9DB4D6" stroke-width="5" stroke-linejoin="round"/>')


_rng = random.Random(11)
# (x, y0, raio, voltas por ciclo, fase, balanço, frente?)
_FLAKES = ([(_rng.uniform(0, W), _rng.uniform(0, 1), _rng.uniform(3, 6), _rng.choice([1, 1, 2]), _rng.uniform(0, 6.28),
             _rng.uniform(8, 26), False) for _ in range(120)]
           + [(_rng.uniform(0, W), _rng.uniform(0, 1), _rng.uniform(7, 12), _rng.choice([2, 3]), _rng.uniform(0, 6.28),
               _rng.uniform(18, 40), True) for _ in range(26)])


def neve(t, total, frente, clip_porta=False):
    """Neve a cair em ciclo exato de 'total' segundos. frente=False: flocos pequenos ao fundo (fora da porta)."""
    out = ""
    span = H + 80
    for x, y0, r, laps, ph, sway, fr in _FLAKES:
        if fr != frente:
            continue
        y = ((y0 + laps * t / total) % 1) * span - 40
        xx = x + sway * math.sin(2 * math.pi * 2 * t / total + ph)
        if clip_porta and DX0 - 8 < xx < DX1 + 8 and DY0 - 8 < y < DY1:
            continue
        out += f'<circle cx="{xx:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#FFFFFF" opacity="{0.75 if fr else 0.85}"/>'
    return out


def salpicos(u, x, y, seed=3, n=16, power=1.0):
    """Bocadinhos de neve a saltar de (x, y); u vai de 0 a 1."""
    if u <= 0 or u >= 1:
        return ""
    r = random.Random(seed)
    out = ""
    for _ in range(n):
        ang = r.uniform(math.pi * 1.02, math.pi * 1.98)
        sp = r.uniform(90, 240) * power
        xx = x + math.cos(ang) * sp * u
        yy = y + math.sin(ang) * sp * u + 230 * u * u * power
        out += (f'<circle cx="{xx:.0f}" cy="{yy:.0f}" r="{r.uniform(7, 15) * (1 - 0.4 * u):.1f}" fill="#FFFFFF" '
                f'stroke="#8FA9D0" stroke-width="3" opacity="{1 - u * u:.2f}"/>')
    return out
