"""Cenário e objetos do Short 'roupa': varanda ao meio do dia, estendal, vasos e roupa preta que vira laranja.

Tudo em coordenadas do ecrã (1080x1920), exceto boina() e fita(), que vivem no espaço do Mochi (380x400).
Os ids dos gradientes começam por "rp_".
"""
import math
import random

LINE = "#5A3420"
FLOOR_Y = 1240


def mix(c1, c2, k):
    k = max(0.0, min(1.0, k))
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (c1, c2))
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(a, b))


# ---------- cenário ----------

def _nuvem(x, y, s):
    return (f'<g transform="translate({x:.1f},{y}) scale({s})" fill="#FFFFFF" opacity="0.92"><ellipse cx="0" cy="0" rx="95" ry="34"/>'
            '<circle cx="-35" cy="-18" r="40"/><circle cx="25" cy="-30" r="52"/><circle cx="68" cy="-6" r="30"/></g>')


def _folha(x, y, ang, ln, cor):
    return (f'<path transform="translate({x:.0f},{y:.0f}) rotate({ang:.1f})" d="M0 0 Q{ln * .5:.0f} {-ln * .38:.0f} {ln} 0 '
            f'Q{ln * .5:.0f} {ln * .38:.0f} 0 0 Z" fill="{cor}" stroke="#33582F" stroke-width="3.5" stroke-linejoin="round"/>')


def vaso(x, y, s, flor, t, total, fase=0.0):
    """Vaso de barro com plantas; (x, y) = centro da base."""
    w = 3.5 * math.sin(2 * math.pi * 3 * t / total + fase)
    out = f'<g transform="translate({x},{y}) scale({s})">'
    for r, op in ((125, .09), (100, .13)):
        out += f'<ellipse cx="0" cy="0" rx="{r}" ry="{r * .2:.0f}" fill="#3A2410" opacity="{op}"/>'
    rnd = random.Random(int(x * 7 + y))
    for i in range(17):
        a = -175 + i * 170 / 16 + rnd.uniform(-8, 8)
        out += _folha(rnd.uniform(-35, 35), -148, a + w, rnd.uniform(90, 165), ["#4F8F46", "#6BAA55", "#82BE62"][i % 3])
    if flor:
        for i in range(6):
            fx, fy = rnd.uniform(-105, 105) + w * 2, rnd.uniform(-285, -175)
            out += "".join(f'<circle cx="{fx + 16 * math.cos(k * 1.2566):.0f}" cy="{fy + 16 * math.sin(k * 1.2566):.0f}" r="14" '
                           f'fill="{flor}" stroke="{LINE}" stroke-width="3"/>' for k in range(5))
            out += f'<circle cx="{fx:.0f}" cy="{fy:.0f}" r="11" fill="#FFD95A" stroke="{LINE}" stroke-width="3"/>'
    out += (f'<path d="M-82 -140 L82 -140 L60 0 Q0 14 -60 0 Z" fill="#D0764A" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>'
            f'<rect x="-97" y="-164" width="194" height="40" rx="12" fill="#E28A58" stroke="{LINE}" stroke-width="7"/>'
            '<path d="M-52 -108 L-40 -22" stroke="#F3B088" stroke-width="12" stroke-linecap="round"/>')
    return out + "</g>"


def varanda(t, total=10.0):
    """Céu azul com sol alto, colinas, parede caiada com portada, guarda-corpo e chão de tijoleira."""
    p = ['<defs><linearGradient id="rp_ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F9BE8"/>'
         '<stop offset="1" stop-color="#CFEEFF"/></linearGradient>'
         '<linearGradient id="rp_chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9764C"/>'
         '<stop offset="1" stop-color="#E9A874"/></linearGradient>'
         '<linearGradient id="rp_muro" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFDF4"/>'
         '<stop offset="1" stop-color="#EFE3CC"/></linearGradient></defs>',
         f'<rect width="1080" height="{FLOOR_Y}" fill="url(#rp_ceu)"/>']
    # sol do meio do dia
    pulso = math.sin(2 * math.pi * 2 * t / total)
    for r, op in ((170, .10), (128, .16), (96, .28)):
        p.append(f'<circle cx="905" cy="135" r="{r + 6 * pulso:.1f}" fill="#FFF6B8" opacity="{op}"/>')
    p.append('<circle cx="905" cy="135" r="66" fill="#FFE45C"/>')
    # nuvens (ciclo certo)
    u = t / total
    for x0, y, s in ((160, 640, 0.9), (640, 790, 0.7), (980, 560, 0.55)):
        p.append(_nuvem(x0 + 34 * math.sin(2 * math.pi * u + x0), y, s))
    # colinas e copas ao longe
    p.append('<path d="M0 1010 Q220 900 480 990 Q760 870 1080 975 L1080 1240 L0 1240 Z" fill="#A9D08A"/>'
             '<path d="M0 1085 Q300 990 600 1070 Q860 1000 1080 1060 L1080 1240 L0 1240 Z" fill="#7DB36A"/>')
    for x, y, r in ((270, 1075, 46), (330, 1095, 34), (610, 1085, 40), (840, 1055, 52), (905, 1085, 38)):
        p.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#5F9A55"/><circle cx="{x - 12}" cy="{y - 14}" r="{r * .55:.0f}" fill="#72AD62"/>')
    # guarda-corpo
    for x in range(210, 1080, 78):
        p.append(f'<rect x="{x}" y="1055" width="18" height="{FLOOR_Y - 1055}" rx="7" fill="#FFF9EE" stroke="{LINE}" stroke-width="5"/>')
    p.append(f'<rect x="170" y="1030" width="930" height="38" rx="17" fill="#FFF9EE" stroke="{LINE}" stroke-width="6"/>')
    # parede caiada à esquerda com portada azul
    p.append(f'<path d="M-10 520 L188 520 L188 {FLOOR_Y} L-10 {FLOOR_Y} Z" fill="url(#rp_muro)" stroke="{LINE}" stroke-width="6"/>'
             f'<rect x="-30" y="500" width="240" height="40" rx="14" fill="#D0764A" stroke="{LINE}" stroke-width="6"/>'
             f'<rect x="-20" y="690" width="150" height="360" rx="14" fill="#2F8F94" stroke="{LINE}" stroke-width="7"/>')
    for y in range(720, 1030, 36):
        p.append(f'<path d="M0 {y} L110 {y}" stroke="#59B3B5" stroke-width="12" stroke-linecap="round"/>')
    # poste do estendal à direita
    p.append(f'<rect x="1028" y="580" width="26" height="{FLOOR_Y - 580}" rx="10" fill="#C98F5A" stroke="{LINE}" stroke-width="6"/>')
    # chão de tijoleira em perspetiva
    p.append(f'<rect x="0" y="{FLOOR_Y}" width="1080" height="{1920 - FLOOR_Y}" fill="url(#rp_chao)"/>')
    for y in (1290, 1355, 1435, 1535, 1660, 1815):
        p.append(f'<path d="M0 {y} L1080 {y}" stroke="#F6CDA6" stroke-width="5" opacity="0.7"/>')
    for i in range(-6, 7):
        p.append(f'<path d="M{540 + i * 125} {FLOOR_Y} L{540 + i * 320} 1920" stroke="#F6CDA6" stroke-width="5" opacity="0.7"/>')
    p.append(f'<rect x="0" y="{FLOOR_Y - 12}" width="1080" height="24" fill="#FFF3DF" stroke="{LINE}" stroke-width="4"/>')
    # tapete redondo onde se dobra a roupa
    p.append(f'<ellipse cx="660" cy="1590" rx="400" ry="135" fill="#F7E3B8" stroke="{LINE}" stroke-width="7"/>'
             '<ellipse cx="660" cy="1590" rx="340" ry="108" fill="none" stroke="#3FA7A3" stroke-width="16" opacity="0.8"/>')
    return "".join(p)


def vasos(t, total=10.0):
    return (vaso(78, 1300, 0.95, "#E8506A", t, total) + vaso(985, 1300, 0.85, "#B46AD8", t, total, 2.0)
            + vaso(1050, 1420, 0.7, None, t, total, 4.0))


# ---------- pelo ----------

def tufo(x, y, s, ang, op=1.0, cor="#F59A36"):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.0f}) scale({s:.2f})" opacity="{op:.2f}" fill="none" stroke-linecap="round">'
            '<path d="M-16 4 Q-2 -10 17 -6 M-13 9 Q2 2 15 9 M-8 -4 Q-4 -13 6 -17" stroke="#9A4E12" stroke-width="7"/>'
            f'<path d="M-16 4 Q-2 -10 17 -6 M-13 9 Q2 2 15 9 M-8 -4 Q-4 -13 6 -17" stroke="{cor}" stroke-width="3.6"/></g>')


def pelos_no_ar(t, k, total=10.0, n=34):
    """Pelo laranja a flutuar; k = intensidade 0..1."""
    if k <= 0.02:
        return ""
    rnd = random.Random(5)
    out = ""
    for i in range(n):
        x0, y0, f, ph = rnd.uniform(60, 1020), rnd.uniform(640, 1520), rnd.choice((2, 3, 4)), rnd.uniform(0, 6.28)
        x = x0 + 40 * math.sin(2 * math.pi * f * t / total + ph)
        y = y0 + 30 * math.cos(2 * math.pi * f * t / total + ph)
        out += tufo(x, y, rnd.uniform(0.6, 1.1), ph * 57 + t * 60, k * rnd.uniform(0.6, 1.0))
    return out


def _pelos(seed, n, k, x0, y0, x1, y1):
    rnd = random.Random(seed)
    out = ""
    for i in range(n):
        x, y, s, a = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.7, 1.15), rnd.uniform(0, 360)
        if i < k * n:
            out += tufo(x, y, s, a, cor="#FFC46B" if k > 0.8 else "#F59A36")
    return out


# ---------- roupa ----------

PRETO = ["#2B2B36", "#22222B", "#30303C", "#26262F"]
LARANJA = ["#F29A3C", "#E57F25", "#F7AE55", "#EC8D2E"]
BRILHO = ("#55556A", "#FFD39A")


def _est(cor):
    return f'fill="{cor}" stroke="#14141A" stroke-width="7" stroke-linejoin="round"'


def _forma(kind, cor, luz):
    """Peça centrada na origem. Tipos: d0..d3 (dobradas), camisola, calca, meia, monte."""
    linha = f'fill="none" stroke="{luz}" stroke-width="7" stroke-linecap="round"'
    if kind.startswith("d"):
        n = int(kind[1])
        w = (430, 400, 380, 350)[n]
        out = f'<rect x="{-w / 2}" y="-42" width="{w}" height="84" rx="30" {_est(cor)}/>'
        out += f'<path d="M{-w / 2 + 24} -18 Q0 -30 {w / 2 - 24} -18" {linha}/>'
        if n == 0:   # calças: costura e bolso
            out += f'<path d="M{-w / 2 + 40} 14 L{w / 2 - 110} 14 M{w / 2 - 88} -10 Q{w / 2 - 70} 24 {w / 2 - 30} 18" {linha}/>'
        elif n == 3:  # camisola de cima: gola
            out += f'<path d="M-52 -40 Q0 14 52 -40" {linha}/><circle cx="0" cy="8" r="7" fill="{luz}"/>'
        else:
            out += f'<path d="M{-w / 2 + 30} 15 Q0 26 {w / 2 - 30} 15" {linha}/>'
        return out
    if kind == "camisola":
        return (f'<path d="M-72 -100 L-175 -40 L-135 25 L-92 0 L-100 112 Q0 130 100 112 L92 0 L135 25 L175 -40 L72 -100 L34 -100 '
                f'Q0 -62 -34 -100 Z" {_est(cor)}/><path d="M-34 -96 Q0 -54 34 -96 M-80 88 Q0 104 80 88" {linha}/>')
    if kind == "calca":
        return (f'<path d="M-80 -120 L80 -120 L112 122 L38 132 L0 -26 L-38 132 L-112 122 Z" {_est(cor)}/>'
                f'<path d="M-78 -92 L78 -92 M-58 -88 Q-48 -56 -18 -62" {linha}/>')
    return (f'<path d="M-30 -78 L32 -78 L28 12 Q72 36 54 66 Q30 92 -10 62 Q-36 40 -28 10 Z" {_est(cor)}/>'
            f'<path d="M-28 -52 L30 -52" {linha}/>')


def peca(kind, x, y, rot, tom, k, s=1.0, sy=1.0, seed=0, op=1.0):
    """Peça de roupa; k = 0 (preta) .. 1 (laranja, coberta de pelo)."""
    ck = max(0.0, min(1.0, (k - 0.25) / 0.75))
    cor = mix(PRETO[tom % 4], LARANJA[tom % 4], ck)
    luz = mix(BRILHO[0], BRILHO[1], ck)
    if kind.startswith("d"):
        box, n = (-175, -30, 175, 30), 22
    elif kind == "meia":
        box, n = (-20, -60, 30, 55), 8
    else:
        box, n = (-70, -75, 70, 95), 22
    return (f'<g opacity="{op:.2f}" transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({s:.3f},{s * sy:.3f})">'
            f'{_forma(kind, cor, luz)}{_pelos(seed + 11, n, min(1.0, k * 1.15), *box)}</g>')


def mola(x, y):
    return f'<rect x="{x - 9:.0f}" y="{y - 26:.0f}" width="18" height="48" rx="6" fill="#E6B673" stroke="{LINE}" stroke-width="4"/>'


def linha_y(x):
    u = (x - 186) / (1040 - 186)
    return 600 + 4 * 42 * u * (1 - u)


def estendal(t, k, total=10.0):
    """Fio entre a parede e o poste, com roupa preta a secar (vira laranja com k)."""
    w = math.sin(2 * math.pi * 4 * t / total)
    w2 = math.sin(2 * math.pi * 4 * t / total + 1.7)
    out = f'<path d="M186 600 Q613 684 1040 600" fill="none" stroke="{LINE}" stroke-width="7"/>'
    for kind, x, s, dy, ang, tom, pegs in (("camisola", 395, 0.95, 90, 4 * w, 0, (-52, 52)), ("meia", 625, 0.9, 68, 7 * w2, 2, (0,)),
                                            ("calca", 830, 0.92, 108, 3.5 * w2, 3, (-55, 55))):
        y = linha_y(x)
        out += f'<g transform="rotate({ang:.2f},{x},{y:.0f})">' + peca(kind, x, y + dy, 0, tom, k, s, seed=x)
        out += "".join(mola(x + p, y + 4) for p in pegs) + "</g>"
    return out


def lencol(x, t):
    """Lençol preto acabado de lavar que atravessa o ecrã (transição do loop). x = borda esquerda."""
    def borda(x0, ph, sinal):
        return [(x0 + sinal * 45 * math.sin(i * 0.9 + ph + t * 18), -60 + i * 170) for i in range(13)]

    pts = borda(x, 0.0, 1) + borda(x + 1400, 2.0, 1)[::-1]
    out = (f'<path d="M{" L".join(f"{a:.0f} {b:.0f}" for a, b in pts)} Z" fill="#24242E" stroke="#0F0F14" stroke-width="12" '
           'stroke-linejoin="round"/>')
    for i in range(5):
        fx = x + 170 + i * 265
        out += (f'<path d="M{fx:.0f} -20 Q{fx + 70 * math.sin(i + t * 14):.0f} 900 {fx - 20:.0f} 1940" fill="none" stroke="#41414F" '
                'stroke-width="34" stroke-linecap="round" opacity="0.75"/>')
    for i in range(4):
        out += mola(x + 180 + i * 350, 60)
    return out


# ---------- acessórios ----------

def boina():
    """Boina de estilista (espaço do Mochi)."""
    o = f'stroke="{LINE}" stroke-width="6" stroke-linejoin="round"'
    return (f'<g transform="rotate(14,218,92)"><ellipse cx="222" cy="86" rx="66" ry="29" fill="#7B4FA6" {o}/>'
            f'<path d="M176 100 Q222 118 268 100" fill="none" stroke="{LINE}" stroke-width="13" stroke-linecap="round"/>'
            '<path d="M176 100 Q222 118 268 100" fill="none" stroke="#5E3A84" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M222 58 Q224 44 236 40" fill="none" stroke="{LINE}" stroke-width="10" stroke-linecap="round"/>'
            '<path d="M180 78 Q200 64 226 65" fill="none" stroke="#B68BE0" stroke-width="7" stroke-linecap="round"/></g>')


def fita(t, total=10.0):
    """Fita métrica ao pescoço (espaço do Mochi)."""
    w = 7 * math.sin(2 * math.pi * 6 * t / total)
    out = ""
    for d in (f"M140 238 Q118 292 {128 + w:.1f} 352", f"M240 238 Q266 296 {250 - w:.1f} 346"):
        out += (f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="23" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="#FFD84A" stroke-width="15" stroke-linecap="round"/>'
                f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="9" stroke-dasharray="2.5 12"/>')
    return out


def bandeira(x, y, k, t):
    """Bandeirinha branca do aspirador; (x, y) = base do mastro, k = quanto subiu (0..1)."""
    if k <= 0.02:
        return ""
    w = 10 * math.sin(t * 16)
    top = y - 270 * k
    return (f'<path d="M{x:.0f} {y:.0f} L{x:.0f} {top:.0f}" stroke="{LINE}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M{x:.0f} {top:.0f} Q{x + 70:.0f} {top - 22 + w:.0f} {x + 150:.0f} {top + 8:.0f} L{x + 143:.0f} {top + 100:.0f} '
            f'Q{x + 70:.0f} {top + 72 - w:.0f} {x:.0f} {top + 95:.0f} Z" fill="#FFFFFF" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>')
