"""Adereços para 'O Mochi tenta fazer o seu cartão de identificação': cartão, braços, lápis, tinta, telemóvel, fotos."""
import math
import random

from mochi_longo import FONT, INK, M, clamp, ease, lerp

FUR = "#F2A14A"


def mp(mx, my, s, u, v):
    """Ponto do espaço do Mochi (380x400, pés em y=378) para o ecrã."""
    return mx + (u - 190) * s, my + (v - 378) * s


def arm(x0, y0, x1, y1, col=FUR, w=30):
    return (f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="#8B4A1E" stroke-width="{w + 10}" stroke-linecap="round"/>'
            f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')


def crayon(x, y, rot=-30, col="#D8343A", broken=False, s=1.0):
    ln = 70 if broken else 140
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot}) scale({s})">'
            f'<rect x="-14" y="{-ln}" width="28" height="{ln}" fill="{col}" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="-14" y="{-ln + 20}" width="28" height="14" fill="#FFF6EA" opacity="0.8"/>'
            f'<polygon points="-14,0 14,0 0,26" fill="{col}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/></g>')


def paw_print(x, y, s=1.0, col="#3F6FB0", op=1.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) scale({s})" opacity="{op:.2f}"><ellipse cx="0" cy="14" rx="34" ry="28" fill="{col}"/>'
            f'<circle cx="-36" cy="-16" r="13" fill="{col}"/><circle cx="-12" cy="-36" r="13" fill="{col}"/>'
            f'<circle cx="14" cy="-36" r="13" fill="{col}"/><circle cx="38" cy="-16" r="13" fill="{col}"/></g>')


def ink_pad(x, y):
    return (f'<g transform="translate({x},{y})"><ellipse cx="0" cy="4" rx="130" ry="16" fill="#000" opacity="0.15"/>'
            f'<rect x="-120" y="-44" width="240" height="46" rx="12" fill="#2D4A7C" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="-104" y="-58" width="208" height="26" rx="10" fill="#3F6FB0" stroke="{INK}" stroke-width="5"/></g>')


def id_card(w=660, h=420, name="", species="", color="", photo="", uid="c", sh=0.0):
    """Cartão em coordenadas locais (0,0)-(660,420). `photo` é svg já em coordenadas locais do cartão (a caixa da foto é 36,106,220,270)."""
    out = (f'<g transform="scale({w / 660:.3f},{h / 420:.3f})">'
           f'<rect x="4" y="4" width="652" height="412" rx="30" fill="#FFFDF6" stroke="{INK}" stroke-width="8"/>'
           f'<path d="M8 40 Q8 8 40 8 H620 Q652 8 652 40 V78 H8 Z" fill="#3F6FB0"/>'
           f'<text x="330" y="56" font-family="{FONT}" font-weight="bold" font-size="33" fill="#FFFFFF" text-anchor="middle">CARTÃO DE IDENTIFICAÇÃO</text>'
           f'<defs><clipPath id="ph{uid}"><rect x="36" y="106" width="220" height="270"/></clipPath></defs>'
           f'<rect x="36" y="106" width="220" height="270" fill="#E4EEF5" stroke="#8A8FA3" stroke-width="5"/>'
           f'<g clip-path="url(#ph{uid})">{photo}</g>')
    for lab, val, y in (("Nome", name, 136), ("Espécie", species, 224), ("Cor", color, 310)):
        out += (f'<text x="290" y="{y}" font-family="{FONT}" font-size="26" fill="#777">{lab}</text>'
                f'<line x1="290" y1="{y + 46}" x2="620" y2="{y + 46}" stroke="#B8B8B8" stroke-width="4"/>'
                f'<text x="296" y="{y + 38}" font-family="{FONT}" font-weight="bold" font-size="36" fill="{INK}">{val}</text>')
    out += paw_print(590, 366, 0.5, "#E8744A") + '</g>'
    return out


def shot(kind, t, x, y, w, h, uid):
    """Uma fotografia mal enquadrada, recortada à caixa (x,y,w,h). kind: ear, nose, thumb."""
    out = (f'<defs><clipPath id="sh{uid}"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}"/></clipPath></defs>'
           f'<g clip-path="url(#sh{uid})"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" fill="#CFE8F5"/>')
    k = w / 220.0
    cx, cy = x + w / 2, y + h / 2
    if kind == "ear":
        s = 3.2 * k
        fx, fy = 112, 100
        out += M(t, cx - (fx - 190) * s - w * 0.18, cy - (fy - 378) * s + h * 0.12, s, "happy", shadow=False, blink=False, breathe=False)
    elif kind == "nose":
        s = 4.6 * k
        fx, fy = 190, 196
        out += M(t, cx - (fx - 190) * s, cy - (fy - 378) * s, s, "happy", shadow=False, blink=False, breathe=False)
    else:
        out += (f'<ellipse cx="{cx:.0f}" cy="{cy + h * 0.1:.0f}" rx="{w * 0.52:.0f}" ry="{h * 0.5:.0f}" fill="{FUR}"/>'
                f'<ellipse cx="{cx:.0f}" cy="{cy + h * 0.2:.0f}" rx="{w * 0.2:.0f}" ry="{h * 0.14:.0f}" fill="#F7B7B0"/>'
                + "".join(f'<circle cx="{cx + dx * w:.0f}" cy="{cy - h * 0.08:.0f}" r="{w * 0.08:.0f}" fill="#F7B7B0"/>' for dx in (-0.27, -0.09, 0.09, 0.27)))
    return out + '</g>'


def slot_photos(kinds, t, uid):
    """Faixas empilhadas na caixa da foto do cartão (36,106,220,270)."""
    n = len(kinds)
    if n == 0:
        return ""
    hh = 270.0 / n
    return "".join(shot(kd, t, 36, 106 + i * hh, 220, hh, f"{uid}{i}") for i, kd in enumerate(kinds))


def phone_body(x, y, rot, inner, w=300, h=520, flash=0.0):
    """Telemóvel centrado em (x,y); `inner` desenha-se no ecrã (coordenadas do ecrã, 0..w-40 x 0..h-60)."""
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="40" fill="#2B2B2B" stroke="{INK}" stroke-width="8"/>'
            f'<defs><clipPath id="scr"><rect x="{-w / 2 + 16}" y="{-h / 2 + 34}" width="{w - 32}" height="{h - 68}" rx="20"/></clipPath></defs>'
            f'<g clip-path="url(#scr)"><rect x="{-w / 2 + 16}" y="{-h / 2 + 34}" width="{w - 32}" height="{h - 68}" fill="#CFE8F5"/>{inner}'
            f'<rect x="{-w / 2 + 16}" y="{-h / 2 + 34}" width="{w - 32}" height="{h - 68}" fill="#FFFFFF" opacity="{flash:.2f}"/></g>'
            f'<circle cx="0" cy="{h / 2 - 18}" r="7" fill="#555"/></g>')


def scribble(seed, n, box):
    """n pontos de rabisco (lista de (x,y,cor)) dentro da caixa (x0,y0,x1,y1)."""
    r = random.Random(seed)
    x0, y0, x1, y1 = box
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    vx, vy = 38, 20
    cols = ["#D8343A", "#3F6FB0", "#F6C343", "#D8343A", "#4EA66A"]
    pts = []
    for i in range(n):
        vx += r.uniform(-40, 40)
        vy += r.uniform(-40, 40)
        sp = math.hypot(vx, vy)
        if sp > 70:
            vx, vy = vx * 70 / sp, vy * 70 / sp
        x += vx
        y += vy
        if x < x0 or x > x1:
            vx = -vx
            x = clamp(x, x0, x1)
        if y < y0 or y > y1:
            vy = -vy
            y = clamp(y, y0, y1)
        pts.append((x, y, cols[(i // 14) % len(cols)]))
    return pts


def ball(x, y, s=1.0, rot=0.0):
    return (f'<g transform="translate({x:.0f},{y:.0f}) rotate({rot:.0f}) scale({s})"><path d="M-34 -4 Q-40 -38 -8 -42 Q30 -50 40 -14 Q50 24 14 36 Q-28 44 -34 -4 Z" fill="#FFFDF6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-18 -18 L6 -4 L-10 14 M16 -26 L22 6 M-26 12 L10 24" fill="none" stroke="#9A9A9A" stroke-width="3"/></g>')
