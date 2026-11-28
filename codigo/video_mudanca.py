"""'O Mochi muda de casa' (1920x1080, 24 fps, 99 s). Sem falas: conta-se com animação. Menção discreta ao PetPapers.

chegada (0-13) | caixas (13-31) | sol (31-42) | aspirador-robô (42-56) | o site (56-68) | a manta (68-89) | link (89-92) | fim (92-99)
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF
from mochi_kit2 import _shadow
from mochi_longo import (H, W, FPS, FONT, INK, M, bubble, bulb, burst, cam, caption, clamp, ease, ease_out, fade, lerp,
                         sparkle, spring, walk_bob, zzz)
from mochi_props_aspirador import ASSENTO, aspirador
from mochi_props_mudanca import (ABAJUR, FLOOR, LINE, ambient, at, blanket_flap, blanket_flat, blanket_heap, box, box_back, box_closed,
                                 box_flaps, box_front, carrier_back, carrier_front, eyes_dark, flat_box, floor_shadow, laptop, room,
                                 scenery, sunbeams, tape)
from tempos_mudanca import *  # noqa: F401,F403
from video_desaparecido import cursor, paw_icon

CUTS = [T["caixas"], T["sol"], T["robo"], T["site"], T["manta"], T["link"], T["fim"]]
RS = 0.85                       # escala do aspirador-robô
SEAT = ASSENTO * RS
FUR = "#F2A14A"


def meow(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.55:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.55)) ** 0.8
    return 0.0


def kf(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return lerp(va, vb, ease((t - a) / (b - a)))
    return pts[-1][1]


def arc(u, h):
    return -h * math.sin(math.pi * clamp(u))


def dip(t):
    op = 0.0
    for c in CUTS:
        if c - 0.3 <= t < c + 0.3:
            op = max(op, 1 - abs(t - c) / 0.3)
    if t > TOTAL - 1.0:
        op = max(op, ease((t - (TOTAL - 1.0)) / 1.0))
    return f'<rect width="{W}" height="{H}" fill="#1E1B2E" opacity="{op:.2f}"/>' if op > 0.01 else ""


def mm(t, x, y, s=1.45, expr="normal", ground=True, **kw):
    """Mochi (kit). Fora do chão tira-se a sombra desenhada por baixo dele."""
    out = M(t, x, y, s, expr, shadow=False, **kw)
    return out if ground else out.replace(_shadow(), "")


def clipped(inner, d, uid):
    return f'<defs><clipPath id="{uid}"><path d="{d}"/></clipPath></defs><g clip-path="url(#{uid})">{inner}</g>'


def rim_clip(bx, rim, w, bottom=H):
    """Tudo acima da borda da caixa; abaixo dela só dentro da largura da caixa."""
    return f"M0 -200 H{W} V{rim} H0 Z M{bx - w / 2:.0f} {rim} H{bx + w / 2:.0f} V{bottom} H{bx - w / 2:.0f} Z"


def robot(t, x, y, olhos="normal", look=(0, 0), s=RS, rot=0.0):
    return at(x, y, aspirador(t, olhos, look), rot, s, s)


def word(op, x, y, txt, size=70, col="#FFF8EA", rot=0.0):
    if op <= 0.01:
        return ""
    return (f'<g opacity="{op:.2f}" transform="translate({x:.0f},{y:.0f}) rotate({rot})"><text font-family="{FONT}" font-weight="bold" font-size="{size:.0f}" '
            f'text-anchor="middle" fill="{col}" stroke="{LINE}" stroke-width="{size * 0.13:.1f}" stroke-linejoin="round">{txt}</text>'
            f'<text font-family="{FONT}" font-weight="bold" font-size="{size:.0f}" text-anchor="middle" fill="{col}">{txt}</text></g>')


def scent(t, x, y, op, col, n=3, s=1.0):
    """Fios de cheiro a subir."""
    if op <= 0.01:
        return ""
    out = ""
    for i in range(n):
        u = (t * 0.55 + i / n) % 1
        px = x + (i - (n - 1) / 2) * 62 * s
        py = y - u * 120 * s
        d = f"M{px:.0f} {py:.0f} q {22 * s:.0f} {-26 * s:.0f} 0 {-52 * s:.0f} q {-22 * s:.0f} {-26 * s:.0f} 0 {-52 * s:.0f}"
        out += (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{18 * s:.0f}" stroke-linecap="round" opacity="{math.sin(math.pi * u) * op * 0.25:.2f}"/>'
                f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{8 * s:.0f}" stroke-linecap="round" opacity="{math.sin(math.pi * u) * op:.2f}"/>')
    return out


# ---------- 1. chegada ----------
CX, CY = 770, 940


def s_chegada(lt):
    tod = 0.0
    out = room(lt, tod) + sunbeams(lt, 1.0) + scenery()
    wob = 3.5 * math.sin(lt * 17) * (fade(lt, 0.0, 0.9, 0.05, 0.3) + fade(lt, 1.35, 2.15, 0.1, 0.3))
    hopc = -14 * abs(math.sin(lt * 9)) * fade(lt, 0.0, 0.9, 0.05, 0.3)
    door = clamp((lt - A_OPEN) / 0.55)
    carrier = floor_shadow(CX, CY, 380) + f'<g transform="translate({CX},{CY + hopc:.1f}) rotate({wob:.1f})">{carrier_back()}'
    inside = ""
    if lt < A_OPEN + 0.5:
        blink = 0.9 < lt < 1.05 or 1.9 < lt < 2.0
        inside = eyes_dark(blink, math.sin(lt * 3.4))
    out += carrier + inside + "</g>"
    opening = f"M{CX - 119} {CY - 44} V{CY - 186} Q{CX - 119} {CY - 246} {CX - 60} {CY - 246} H{CX + 60} Q{CX + 119} {CY - 246} {CX + 119} {CY - 186} V{CY - 44} Z"
    if A_OPEN + 0.5 <= lt < A_OUT:
        u = ease((lt - A_OPEN - 0.5) / 0.4)
        out += clipped(mm(lt, CX, CY - 30 + 70 * (1 - u), 0.72, "normal", ground=False), opening, "cl_car")
    if lt < A_OUT:
        out += f'<g transform="translate({CX},{CY + hopc:.1f}) rotate({wob:.1f})">{carrier_front(door)}</g>'
    else:
        out += f'<g transform="translate({CX},{CY})">{carrier_front(door)}</g>'
        u = clamp((lt - A_OUT) / 0.9)
        x = kf(lt, [(A_OUT, CX), (A_OUT + 0.9, 1160), (5.2, 1160), (6.2, 1250), (7.0, 1250), (7.9, 1120)])
        y = lerp(CY - 30, 925, ease(u)) + arc(u, 190)
        s = lerp(0.72, 1.45, ease(u))
        expr, flip, rot, sy = "normal", 1, 0.0, 1.0
        if A_OUT + 0.9 <= lt < A_OUT + 1.2:
            sy = 1 - 0.1 * math.sin(math.pi * (lt - A_OUT - 0.9) / 0.3)
        if 4.9 <= lt < 6.0 or 7.0 <= lt < 8.0:
            flip = -1
        if 5.2 <= lt < 6.2 or 7.0 <= lt < 7.9:
            b, rot = walk_bob(lt, 3.2, 10)
            y += b
        if 6.2 <= lt < 7.0:
            rot, sy = 9, 0.95            # a cheirar
        if A_ECHO + 0.7 <= lt < A_IDEA - 0.5:
            expr = "shock"
            if 9.3 <= lt < 10.0:
                flip = -1
        elif A_IDEA - 0.5 <= lt < A_IDEA:
            expr = "sad"
        elif lt >= A_IDEA + 0.5:
            expr = "happy"
        if A_IDEA <= lt < A_IDEA + 0.5:
            y += arc((lt - A_IDEA) / 0.5, 80)
        x_walk = x
        if lt >= 11.8:
            x_walk = lerp(1120, 2250, ease((lt - 11.8) / 1.5))
            b, rot = walk_bob(lt, 3.6, 16)
            y += b
        out += floor_shadow(x_walk, 928, 250 * s / 1.45, 0.16 * u)
        out += mm(lt, x_walk, y, s, expr, ground=u >= 1 and lt < 11.8, flip=flip, rot=rot, sy=sy, mouth=meow(lt))
        # cheiros estranhos
        op = fade(lt, 5.0, 8.1)
        for i, (qx, qy) in enumerate(((1420, 800), (760, 640), (1560, 560))):
            out += scent(lt + i, qx, qy, op, "#9AA7B4", 2, 0.9)
            out += word(fade(lt, 5.4 + 0.55 * i, 8.1), qx, qy - 220 + 10 * math.sin(lt * 3 + i), "?", 100, "#DDE6EE", (-12, 9, 14)[i])
        # eco
        for i, (ex, ey, sz) in enumerate(((1470, 470, 80), (520, 420, 66), (1640, 300, 54), (300, 300, 42))):
            t0 = A_ECHO + 0.45 + i * 0.42
            out += word(fade(lt, t0, t0 + 1.2, 0.1, 0.4) * (1 - 0.12 * i), ex, ey - 30 * clamp(lt - t0), "miau...", sz, "#FFF8EA", (-8, 7, -5, 6)[i])
        if A_IDEA <= lt < 12.1:
            out += bulb(1120, 330, 0.95, ease((lt - A_IDEA) / 0.2) * (1 - ease((lt - 11.8) / 0.3)))
    out += ambient(lt, tod)
    out = cam(out, lt, 0.0, 3.6, 1.12, 1.0, 760, 760)
    out += caption(1 - ease((lt - 2.7) / 0.4), "Dia de mudança.")
    out += caption(fade(lt, 4.9, 7.9), "Aqui nada cheira a mim.")
    out += caption(fade(lt, 9.0, 10.8), "Até o meu miau faz eco.")
    out += caption(fade(lt, A_IDEA, 12.8), "Preciso de um sítio só meu.")
    return out


# ---------- 2. caixas ----------
SBX, SBY, SBW, SBH = 960, 935, 320, 190
BBX, BBY, BBW, BBH = 760, 940, 500, 460


def s_small(lt, t):
    out = ""
    k = clamp((lt - B_BURST) / 0.25)
    mx, my, s, expr, rot, sx, sy = 960.0, SBY - 28, 1.45, "normal", 0.0, 1.0, 1.0
    if lt < B_JUMP1:
        mx = kf(lt, [(0, -200), (1.5, 520)])
        my = 925
        if lt < 1.5:
            b, rot = walk_bob(lt, 3.4, 13)
            my += b
        else:
            expr = "happy"
            sy = 1 - 0.08 * math.sin(math.pi * clamp((lt - 1.6) / 0.4))
    elif lt < B_JUMP1 + 0.7:
        u = (lt - B_JUMP1) / 0.7
        mx, my, expr = lerp(520, SBX, u), lerp(925, SBY - 28, u) + arc(u, 330), "happy"
    elif lt < B_BURST:
        u = lt - B_JUMP1 - 0.7
        sy = 1 - 0.14 * math.exp(-u * 6) * math.cos(u * 18)
        expr = "happy" if u < 1.2 else "angry"
        if u >= 1.2:          # tenta caber
            sx = 1 + 0.07 * math.sin(lt * 8)
            sy = 1 - 0.07 * math.sin(lt * 8)
            rot = 6 * math.sin(lt * 5.3)
    else:
        u = lt - B_BURST
        my = lerp(SBY - 28, 938, clamp(u / 0.2)) + arc(u / 0.5, 90)
        expr = "shock" if u < 1.0 else "sad"
    if lt < B_BURST:
        bulge = 1 + (0.12 * ease((lt - 4.0) / 2.3) + 0.02 * math.sin(lt * 30) * (lt > 5.2) if lt > 4.0 else 0)
        inbox = lt >= B_JUMP1 + 0.55
        out += floor_shadow(SBX, SBY + 2, SBW * bulge) + at(SBX, SBY, box_back(SBW, SBH), 0, bulge)
        mo = mm(t, mx, my, s, expr, ground=lt < B_JUMP1, rot=rot, sx=sx, sy=sy, mouth=meow(t))
        if lt < B_JUMP1:
            out += floor_shadow(mx, 928, 250, 0.16)
        front = at(SBX, SBY, box_front(SBW, SBH, "CHÁVENAS") + box_flaps(SBW, SBH), 0, bulge, 2 - bulge if bulge > 1.04 else 1)
        if inbox:
            out += clipped(mo, rim_clip(SBX, SBY - SBH + 6, SBW * bulge + 12), "cl_sb") + front
        else:
            out += front + mo
    else:
        out += at(SBX, SBY, flat_box(SBW + 40), 0, lerp(0.8, 1.0, k), 1.0)
        out += floor_shadow(mx, 940, 240, 0.16) + mm(t, mx, my, s, expr, ground=False, mouth=meow(t))
        for i in range(7):
            u = (lt - B_BURST) / 1.1
            if u < 1:
                a = math.pi + math.pi * (i + 0.5) / 7
                out += (f'<rect x="-22" y="-12" width="44" height="24" fill="#E6B87C" stroke="{LINE}" stroke-width="4" opacity="{1 - u:.2f}" '
                        f'transform="translate({SBX + math.cos(a) * (120 + 420 * u):.0f},{850 + math.sin(a) * (80 + 330 * u) + 340 * u * u:.0f}) rotate({u * 400 + i * 40:.0f})"/>')
    out += burst(fade(lt, B_BURST, B_BURST + 1.0, 0.05, 0.4), 1450, 460, "PAF!", 92, r=130, rot=7)
    return out


def s_big(lt, t):
    out = ""
    slide = ease_out((lt - B_BIG) / 0.7)
    bx = lerp(-400, BBX, slide)
    ang = 0.0
    if B_TIP - 1.2 <= lt < B_TIP:
        u = (lt - (B_TIP - 1.2)) / 1.2
        ang = 13 * u * math.sin(u * 17)
    elif lt >= B_TIP:
        ang = 90 * clamp((lt - B_TIP) / 0.5) ** 2
        if lt >= B_TIP + 0.5:
            ang = 90 - 7 * abs(math.sin((lt - B_TIP - 0.5) * 11)) * math.exp(-(lt - B_TIP - 0.5) * 6)
    pivot = bx + BBW / 2 if ang >= 0 else bx - BBW / 2

    def tipped(inner):
        return f'<g transform="rotate({ang:.2f} {pivot:.0f} {BBY})">{at(bx, BBY, inner)}</g>'

    jumping = B_JUMP2 <= lt < B_JUMP2 + 1.2
    mochi_back = mochi_front = ""
    if lt < B_JUMP2:
        mx = kf(lt, [(B_BIG - 0.6, 960), (B_BIG + 1.1, 1300)])
        my, rot, flip, expr = 938.0, 0.0, 1, "normal"
        if lt < B_BIG + 1.1:
            b, rot = walk_bob(lt, 3.4, 13)
            my += b
        else:
            flip, expr = -1, "happy"
        mochi_front = floor_shadow(mx, 940, 240, 0.16) + mm(t, mx, my, 1.45, expr, flip=flip, rot=rot, mouth=meow(t))
    elif jumping:
        u = (lt - B_JUMP2) / 1.2
        if u < 0.55:
            v = u / 0.55
            mx, my = lerp(1300, BBX, v), lerp(938, 470, v) + arc(v, 120)
            mochi_front = mm(t, mx, my, 1.45, "happy", ground=False, flip=-1)
        else:
            v = (u - 0.55) / 0.45
            mochi_back = mm(t, BBX, lerp(470, 872, ease(v)), 1.45, "shock", ground=False)
    elif lt < B_JUMP2 + 2.2:
        my = kf(lt, [(B_JUMP2 + 1.2, 872), (B_JUMP2 + 1.6, 905), (B_JUMP2 + 2.1, 975)])
        mochi_back = mm(t, BBX + 10 * math.sin(lt * 7), my, 1.45, "shock", ground=False)
    if mochi_back:
        mochi_back = clipped(mochi_back, rim_clip(BBX, BBY - BBH + 6, BBW - 14, BBY - 12), "cl_bb")
    out += floor_shadow(bx + (BBW * 0.9 if lt >= B_TIP + 0.4 else 0), BBY + 2, BBW)
    out += tipped(box_back(BBW, BBH)) + mochi_back + tipped(box_front(BBW, BBH, "FRÁGIL", 1) + box_flaps(BBW, BBH)) + mochi_front
    if lt >= B_ROLL:
        u = clamp((lt - B_ROLL) / 1.1)
        d = 230.0
        cxm = lerp(1240, 1600, ease_out(u))
        cym = 938 - d + arc(u, 70)
        a = 360 * ease_out(u)
        x, y = cxm - math.sin(math.radians(a)) * d, cym + math.cos(math.radians(a)) * d
        if u >= 1:
            x, y, a = 1600, 938, 0.0
        expr = "ko" if lt < B_ROLL + 1.9 else "angry" if lt < B_ROLL + 2.4 else "sad"
        sway = 4 * math.sin(lt * 7) if 1 <= u and lt < B_ROLL + 1.9 else 0
        out += floor_shadow(cxm, 940, 260, 0.18)
        out += mm(t, x, y, 1.4, expr, ground=False, rot=a + sway, extra=ABAJUR, mouth=meow(t))
        if 1 <= u and lt < B_ROLL + 1.9:
            for i in range(4):
                q = lt * 4 + i * math.pi / 2
                out += sparkle(1600 + 170 * math.cos(q), 440 + 34 * math.sin(q), 1.1)
    out += burst(fade(lt, B_TIP + 0.4, B_TIP + 1.4, 0.05, 0.4), 790, 400, "PUM!", 92, r=130, rot=-6)
    out += word(fade(lt, B_TIP - 1.2, B_TIP - 0.1, 0.15, 0.2), BBX + 360, 440, "truz truz", 58, "#FFF8EA", 8)
    return out


def s_caixas(lt):
    t = T["caixas"] + lt
    tod = lerp(0.08, 0.3, lt / 18)
    out = room(t, tod) + sunbeams(t, 0.9) + scenery()
    if lt < B_BIG - 0.2:
        out += s_small(lt, t)
    else:
        out += at(lerp(SBX, 2400, ease((lt - (B_BIG - 0.2)) / 0.9)), SBY, flat_box(SBW + 40)) if lt < B_BIG + 0.7 else ""
        if lt < B_BIG:
            out += floor_shadow(960, 940, 240, 0.16) + mm(t, 960, 938, 1.45, "sad")
        else:
            out += s_big(lt, t)
    out += ambient(t, tod)
    out += caption(fade(lt, 0.5, 2.7), "Uma caixa. Perfeito.")
    out += caption(fade(lt, 3.9, 6.2), "Está um bocadinho justa...")
    out += caption(fade(lt, B_BURST + 1.0, B_BIG - 0.1, 0.3, 0.3), "Era justa demais.")
    out += caption(fade(lt, B_BIG + 0.8, B_JUMP2 + 0.5), "Agora uma com mais espaço.")
    out += caption(fade(lt, B_JUMP2 + 1.4, B_TIP - 0.1, 0.3, 0.3), "Há espaço a mais.")
    out += caption(fade(lt, B_ROLL + 1.4, 17.9), "E esta já vinha ocupada.")
    return out


# ---------- 3. o sol ----------
def patch(cx, cy, w, h, op, skew=0.5):
    """Mancha de sol no chão com a forma da janela (quatro vidros)."""
    if op <= 0.01:
        return ""
    sk = h * skew
    out = ""
    for k, grow in ((0, 22), (1, 0)):
        for i in range(2):
            for j in range(2):
                x0 = cx - w / 2 + i * (w / 2 + 8) - sk / 2 + (1 - j) * sk / 2
                y0 = cy - h / 2 + j * (h / 2 + 5)
                g = grow
                out += (f'<polygon points="{x0 + sk / 2 - g:.0f},{y0 - g * .5:.0f} {x0 + sk / 2 + w / 2 - 8 + g:.0f},{y0 - g * .5:.0f} '
                        f'{x0 + w / 2 - 8 + g:.0f},{y0 + h / 2 - 5 + g * .5:.0f} {x0 - g:.0f},{y0 + h / 2 - 5 + g * .5:.0f}" fill="#FFD866" '
                        f'opacity="{(0.18 if k == 0 else 0.72) * op:.2f}"/>')
    return out


def s_sol(lt):
    t = T["sol"] + lt
    tod = kf(lt, [(0, 0.35), (S_MOVE, 0.55), (S_GONE + 0.6, 1.02), (11, 1.05)])
    out = room(t, tod) + sunbeams(t, clamp(1 - (lt - S_MOVE) / 4.4)) + scenery(right=False)
    out += box(1810, 815, 230, 160, "SALA", 2)
    # mancha de sol: no chão, depois sobe a parede e apaga-se
    px = kf(lt, [(0, 780), (S_MOVE, 780), (S_MOVE + 0.9, 1060), (S_MOVE + 1.4, 1060), (S_MOVE + 2.3, 1360), (S_GONE + 0.2, 1560)])
    if lt < S_WALL:
        pw = kf(lt, [(0, 560), (S_MOVE, 560), (S_WALL, 430)])
        out += patch(px, 905, pw, 150, 1.0)
    else:
        u = ease((lt - S_WALL) / 0.7)
        py = lerp(905, 480, u) - 150 * ease((lt - S_WALL - 0.7) / (S_GONE - S_WALL - 0.7))
        k = 1 - ease((lt - S_WALL - 0.8) / (S_GONE - S_WALL - 0.8))
        out += patch(px, py, lerp(430, 280, u) * (0.35 + 0.65 * k), lerp(150, 230, u) * (0.35 + 0.65 * k), k, lerp(0.5, 0.12, u))
    x = kf(lt, [(0, -200), (1.9, 640), (S_LIE, 770), (S_MOVE + 1.1, 770), (S_MOVE + 1.8, 1040), (S_MOVE + 2.2, 1040), (S_MOVE + 2.9, 1330), (S_GONE + 1, 1400)])
    y, rot, expr, sx, sy = 928.0, 0.0, "normal", 1.0, 1.0
    if lt < S_LIE:
        b, rot = walk_bob(lt, 3.2, 12)
        y += b if lt < 1.9 else 0
        rot = rot if lt < 1.9 else 0
        expr = "happy" if lt >= S_FIND else "normal"
    elif lt < S_MOVE + 0.6:
        u = ease((lt - S_LIE) / 0.7)
        expr, sy, sx = "sleep", 1 - 0.22 * u, 1 + 0.12 * u
    elif lt < S_MOVE + 1.1:
        expr, sy, sx = "shock", 0.78, 1.12
    elif lt < S_WALL:
        moving = S_MOVE + 1.1 <= lt < S_MOVE + 1.8 or S_MOVE + 2.2 <= lt < S_MOVE + 2.9
        expr = "angry" if moving else "sleep"
        sy, sx = (0.84, 1.08) if moving else (0.78, 1.12)
        if moving:
            y += -abs(math.sin(lt * 15)) * 22
    elif lt < S_GONE:
        expr = "angry"
        u = ease((lt - S_WALL - 0.3) / 0.8)
        sy, sx = 1 + 0.2 * u, 1 - 0.07 * u
        y += arc((lt - S_WALL - 0.4) / 0.55, 90) + arc((lt - S_WALL - 1.05) / 0.5, 70)
    else:
        expr = "sad"
        sy = 1 - 0.06 * ease((lt - S_GONE) / 0.8)
    out += floor_shadow(x, 930, 250 * sx, 0.17)
    out += mm(t, x, y, 1.4, expr, ground=False, rot=rot, sx=sx, sy=sy, mouth=meow(t))
    if S_LIE + 0.5 <= lt < S_MOVE + 0.5:
        out += zzz(lt, x + 110, 540)
    out += ambient(t, tod)
    out += caption(fade(lt, S_FIND, S_LIE + 0.9), "Uma manchinha de sol!")
    out += caption(fade(lt, S_LIE + 1.0, S_MOVE + 0.6, 0.3, 0.3), "Este é o meu sítio.")
    out += caption(fade(lt, S_MOVE + 0.8, S_WALL + 0.8), "Onde é que vais?")
    out += caption(fade(lt, S_GONE + 0.1, 10.9, 0.3, 0.3), "Até o sol se foi embora.")
    return out


# ---------- 4. aspirador-robô ----------
VX, VY, VW, VH = 500, 925, 470, 280
STX = 1580


def s_robo(lt):
    t = T["robo"] + lt
    tod = lerp(1.05, 1.28, lt / 14)
    out = room(t, tod)
    out += box(1830, 790, 160, 120, "", 1)
    # pilha de caixas (refúgio)
    sh1 = 1.0 if lt < R_BUMP1 else math.exp(-(lt - R_BUMP1) * 3)
    shake = 0.0
    for b0 in (R_BUMP1, R_BUMP2):
        if lt >= b0:
            shake += 7 * math.sin((lt - b0) * 22) * math.exp(-(lt - b0) * 3.2)
    if R_BUMP2 + 0.4 <= lt < R_FALL:
        shake += 4 * math.sin(lt * 20)
    stack = box(STX, 930, 340, 200, "COZINHA", 3) + at(STX, 718, box_closed(260, 170, "LOIÇA", 0), shake)
    # caixa que treme
    jit = 0.0
    if R_SHAKE <= lt < R_POP:
        gate = 1 if ((lt - R_SHAKE) % 1.0) < 0.55 else 0.15
        jit = (3 + 5 * (lt - R_SHAKE) / 2.8) * math.sin(lt * 34) * gate
    pop = clamp((lt - R_POP) / 0.35)
    out += floor_shadow(VX, VY + 2, VW)
    if lt < R_POP:
        out += at(VX + jit, VY, box_closed(VW, VH, "VÁRIOS", 0), jit * 0.45)
        if R_SHAKE <= lt:
            out += word(fade(lt, R_SHAKE, R_POP, 0.2, 0.2), VX - 150, 520 + 6 * math.sin(lt * 20), "bzz...", 56, "#BFEFFF", -10)
            out += f'<circle cx="{VX + jit + 10:.0f}" cy="{VY - VH + 20}" r="{10 + 5 * math.sin(lt * 9):.0f}" fill="#8FF3E0" opacity="{0.8 * fade(lt, 2.0, R_POP + 0.2):.2f}"/>'
    else:
        out += at(VX, VY, box_back(VW, VH, pop) + f'<rect x="{-VW / 2}" y="{-VH}" width="{VW}" height="{VH}" rx="9" fill="#5A3A20" stroke="{LINE}" stroke-width="6"/>'
                  + box_flaps(VW, VH, pop) + f'<polygon points="{-VW / 2},0 {VW / 2},0 {VW / 2 + 46 * pop:.0f},{74 * pop:.0f} {-VW / 2 - 46 * pop:.0f},{74 * pop:.0f}" '
                  f'fill="#CE975A" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')
    # percurso do robô
    rx = kf(lt, [(R_POP, VX), (R_POP + 1.3, 760), (5.6, 760), (R_BUMP1, 1200), (R_BUMP1 + 0.5, 1020), (7.6, 1000), (R_BUMP2, 1205), (R_BUMP2 + 0.45, 1090),
                 (R_RIDE, 1160), (11.3, 460), (11.7, 440), (R_OFF, 800), (R_OFF + 0.2, 800), (14.0, -420)])
    ry = kf(lt, [(R_POP, VY - 10), (R_POP + 1.3, 922)])
    rs = kf(lt, [(R_POP, 0.5), (R_POP + 1.3, RS)])
    eyes, look = "normal", (0, 0)
    if R_POP + 0.8 <= lt < R_BUMP1 - 0.6:
        eyes, look = "atento", (0.9, -0.5)
    elif R_BUMP1 - 0.6 <= lt < R_FALL:
        eyes, look = "turbo", (0.8, -0.6)
    elif R_FALL <= lt < R_RIDE:
        eyes, look = "atento", (0.2, -1)
    elif R_RIDE <= lt < R_OFF:
        eyes = "feliz"
    rbob = -abs(math.sin(lt * 18)) * 4 if lt > R_POP + 1.3 else 0
    rob = robot(t, rx, ry + rbob, eyes, look, rs, 2.5 * math.sin(lt * 9) * (R_RIDE <= lt < R_OFF)) if lt >= R_POP else ""
    # Mochi
    mx = kf(lt, [(0, 2150), (1.9, 1140), (2.5, 1140), (3.3, 1040)])
    y, s, expr, rot, flip, ground, sy = 928.0, 1.4, "normal", 0.0, -1, True, 1.0
    if lt < R_POP:
        if lt < 1.9 or 2.5 <= lt < 3.3:
            b, rot = walk_bob(lt, 3.2, 11)
            y += b
            rot = -rot
        if lt >= 3.3:
            rot, expr = -10, "happy"
    elif lt < R_JUMP:
        expr = "shock"
        mx = lerp(1040, 1120, ease((lt - R_POP) / 0.3))
        y += arc((lt - R_POP) / 0.4, 110)
        if lt > R_POP + 0.4:
            rot = 2.5 * math.sin(lt * 40)
    elif lt < R_JUMP + 0.8:
        u = (lt - R_JUMP) / 0.8
        expr, ground = "shock", False
        mx, y, s = lerp(1120, STX, u), lerp(928, 520, u) + arc(u, 230), lerp(1.4, 1.15, u)
        flip = 1
    elif lt < R_FALL:
        mx, y, s, ground, flip = STX + shake * 4, 520, 1.15, False, -1
        expr = "angry" if R_JUMP + 1.2 <= lt < R_BUMP1 else "shock"
        rot = shake * 1.6
        if lt > R_BUMP2 + 0.5:
            rot += -14 * ease((lt - R_BUMP2 - 0.5) / 0.4) + 7 * math.sin(lt * 16)
    elif lt < R_RIDE:
        u = (lt - R_FALL) / (R_RIDE - R_FALL)
        expr, ground, s, flip = "shock", False, 1.15, -1
        mx = lerp(STX, 1160, u)
        y = lerp(520, 922 + SEAT, u) + arc(u, 140)
        rot = -360 * ease(u)
    elif lt < R_OFF:
        ground, s, flip = False, 1.15, -1
        mx, y = rx, ry + rbob + SEAT + 6
        expr = "shock" if lt < 11.1 else "happy" if lt < 12.0 else "angry"
        rot = 8 * math.sin(lt * 9) * math.exp(-(lt - R_RIDE) * 0.5)
    else:
        u = clamp((lt - R_OFF) / 0.8)
        ground, s, flip, expr = False, 1.15, 1, "shock"
        mx, y = lerp(800, 1190, u), lerp(922 + SEAT, 930, u) + arc(u, 200)
        if u >= 1:
            ground, flip, expr = True, -1, "sad"
    mo = mm(t, mx, y, s, expr, ground=ground, rot=rot, flip=flip, sy=sy, mouth=meow(t))
    msh = floor_shadow(mx, 931, 240, 0.16) if ground else ""
    if lt >= R_RIDE and lt < R_OFF + 0.15:
        out += stack + rob + mo
    elif R_FALL <= lt < R_RIDE:
        out += stack + rob + mo
    elif lt < R_POP:
        out += stack + msh + mo
    else:
        out += stack + msh + mo + rob
    out += burst(fade(lt, R_POP, R_POP + 1.0, 0.05, 0.35), 800, 380, "BIP!", 92, r=130, rot=-7)
    out += burst(fade(lt, R_BUMP1, R_BUMP1 + 0.8, 0.05, 0.3), 1200, 480, "TOC!", 74, r=105, rot=-8)
    out += burst(fade(lt, R_BUMP2, R_BUMP2 + 0.8, 0.05, 0.3), 1180, 470, "TOC!", 82, r=115, rot=7)
    out += word(fade(lt, 5.5, 6.8, 0.2, 0.3), rx - 40, 640, "VRUUUM", 62, "#FFF8EA", -6)
    out += word(fade(lt, 10.0, 11.9, 0.2, 0.3), rx + 80, 360 + 10 * math.sin(lt * 8), "UAAAU!", 70, "#FFE27A", 8)
    out += ambient(t, tod)
    out += caption(fade(lt, 0.7, 3.3, 0.3, 0.3), "Uma caixa que treme...")
    out += caption(fade(lt, R_POP + 0.6, R_BUMP1 - 0.2), "Um monstro redondo!")
    out += caption(fade(lt, R_BUMP1 + 0.1, R_FALL, 0.3, 0.3), "Cá em cima não me apanha.")
    out += caption(fade(lt, R_RIDE + 0.4, R_OFF + 0.9, 0.3, 0.3), "Boleia não pedida.")
    return out


# ---------- 5. o site ----------
def ficha(name="", food="", play="", sleep="", photo="", glow=0.0):
    """Folha da ficha de cuidados, 520x600 em coordenadas locais."""
    out = (f'<rect width="520" height="600" rx="20" fill="#FFFDF6" stroke="{INK}" stroke-width="7"/>'
           f'<path d="M5 24 Q5 5 24 5 H496 Q515 5 515 24 V86 H5 Z" fill="#4EA66A"/>'
           f'<text x="260" y="62" font-family="{FONT}" font-weight="bold" font-size="36" fill="#FFFFFF" text-anchor="middle">FICHA DE CUIDADOS</text>'
           f'<rect x="30" y="108" width="130" height="130" rx="18" fill="#E4EEF5" stroke="#8A8FA3" stroke-width="4"/>'
           f'<defs><clipPath id="fphoto"><rect x="30" y="108" width="130" height="130" rx="18"/></clipPath></defs><g clip-path="url(#fphoto)">{photo}</g>'
           f'<text x="188" y="148" font-family="{FONT}" font-size="26" fill="#777">Nome</text>'
           f'<text x="188" y="200" font-family="{FONT}" font-weight="bold" font-size="48" fill="{INK}">{name}</text>'
           f'<line x1="188" y1="220" x2="488" y2="220" stroke="#C9C9C9" stroke-width="4"/>')
    if glow > 0:
        out += f'<rect x="16" y="478" width="488" height="102" rx="18" fill="#FFE27A" opacity="{0.75 * glow:.2f}" stroke="#E8744A" stroke-width="6"/>'
    for lab, val, y in (("Comida", food, 286), ("Brincar", play, 400), ("Dormir", sleep, 514)):
        out += (f'<text x="34" y="{y}" font-family="{FONT}" font-weight="bold" font-size="28" fill="#2B7A4B">{lab}</text>'
                f'<text x="34" y="{y + 48}" font-family="{FONT}" font-size="35" fill="{INK}">{val}</text>'
                f'<line x1="34" y1="{y + 64}" x2="486" y2="{y + 64}" stroke="#C9C9C9" stroke-width="3"/>')
    return out


def tool_card(x, y, l1, l2, col, hot=False):
    out = (f'<g transform="translate({x},{y})"><rect width="440" height="320" rx="26" fill="{"#FFE3D0" if hot else "#FFFFFF"}" '
           f'stroke="{INK if hot else "#CFC8BC"}" stroke-width="{8 if hot else 5}"/>'
           f'<rect x="160" y="34" width="120" height="146" rx="12" fill="#fff" stroke="#2B2B2B" stroke-width="5"/>'
           f'<rect x="163" y="37" width="114" height="30" rx="8" fill="{col}"/><circle cx="220" cy="104" r="22" fill="#F2A14A"/>'
           f'<rect x="184" y="138" width="72" height="9" rx="4" fill="#999"/><rect x="184" y="155" width="52" height="9" rx="4" fill="#999"/>')
    for i, ln in enumerate((l1, l2)):
        out += f'<text x="220" y="{236 + i * 46}" font-family="{FONT}" font-weight="bold" font-size="34" fill="{INK}" text-anchor="middle">{ln}</text>'
    return out + "</g>"


def typed(u, t0, txt, cps=24):
    return txt[:int(clamp((u - t0) * cps, 0, len(txt)))]


def screen_view(u, t):
    """u: segundos desde o início do ecrã."""
    out = (f'<rect x="120" y="50" width="1680" height="860" rx="26" fill="#FFF8EF" stroke="{INK}" stroke-width="10"/>'
           f'<path d="M130 60 H1790 V132 H130 Z" fill="#E8EAF0"/>'
           f'<circle cx="180" cy="96" r="12" fill="#D8343A"/><circle cx="220" cy="96" r="12" fill="#F6C343"/><circle cx="260" cy="96" r="12" fill="#4EA66A"/>'
           f'<rect x="330" y="73" width="800" height="46" rx="23" fill="#FFFFFF" stroke="#C9CCD6" stroke-width="3"/>'
           f'<text x="730" y="107" font-family="{FONT}" font-size="30" fill="#666" text-anchor="middle">petpapers</text>')
    c1 = P_CLICK
    if u < c1 + 0.35:
        out += paw_icon(280, 262, 1.4) + (f'<text x="370" y="274" font-family="{FONT}" font-weight="bold" font-size="90" fill="#E8744A">PetPapers</text>'
                                          f'<text x="220" y="358" font-family="{FONT}" font-size="44" fill="#555">Grátis, no navegador, sem conta, em 6 idiomas</text>')
        hot = u >= c1 - 0.15
        out += (tool_card(220, 450, "Cartaz de", "animal perdido", "#D8343A") + tool_card(740, 450, "Ficha de", "cuidados", "#4EA66A", hot)
                + tool_card(1260, 450, "Cartão de", "identificação", "#3F6FB0"))
        k = ease(clamp((u - 0.5) / (c1 - 0.7)))
        out += cursor(lerp(1560, 1040, k), lerp(860, 640, k), press=c1 - 0.1 <= u < c1 + 0.15)
    else:
        out += paw_icon(222, 214, 0.65) + f'<text x="280" y="234" font-family="{FONT}" font-weight="bold" font-size="52" fill="#E8744A">Ficha de cuidados</text>'
        vals = (typed(u, P_NAME, "Mochi", 14), typed(u, P_FOOD, "De manhã e à noite"), typed(u, P_PLAY, "Bola de lã ao fim do dia", 30),
                typed(u, P_SLEEP, "Com a manta velha"))
        starts = (P_NAME, P_FOOD, P_PLAY, P_SLEEP)
        for i, (lab, val) in enumerate(zip(("Nome", "Comida", "Brincar", "Dormir"), vals)):
            y = 300 + i * 128
            active = starts[i] - 0.15 <= u < (starts[i + 1] - 0.15 if i < 3 else P_MAKE - 0.3)
            caret = "|" if active and int(u * 3) % 2 == 0 else ""
            out += (f'<text x="200" y="{y}" font-family="{FONT}" font-size="30" fill="#555">{lab}</text>'
                    f'<rect x="200" y="{y + 14}" width="700" height="68" rx="14" fill="#fff" stroke="{"#E8744A" if active else "#8A8FA3"}" stroke-width="{6 if active else 4}"/>'
                    f'<text x="224" y="{y + 61}" font-family="{FONT}" font-size="38" fill="{INK}">{val}{caret}</text>')
        pr = P_MAKE <= u < P_MAKE + 0.3
        out += (f'<rect x="200" y="800" width="300" height="80" rx="40" fill="{"#B4532C" if pr else "#E8744A"}"/>'
                f'<text x="350" y="854" font-family="{FONT}" font-weight="bold" font-size="42" fill="#fff" text-anchor="middle">Criar ficha</text>')
        ph = mm(t, 95, 292, 0.5, "happy", ground=False, blink=False, breathe=False) if u >= P_NAME + 0.4 else ""
        pop = 1 + (0.05 * math.sin(math.pi * clamp((u - P_DONE) / 0.4)) if u >= P_DONE else 0)
        out += at(1090 + 260, 200 + 330, f'<g transform="translate(-260,-330)">{ficha(*vals, photo=ph)}</g>', 0, 1.08 * pop, 1.08 * pop)
        if u >= P_DONE:
            k = spring((u - P_DONE) / 0.5)
            out += (f'<g transform="translate(1666,200) scale({max(k, 0.01):.2f})"><circle r="48" fill="#4EA66A" stroke="{INK}" stroke-width="6"/>'
                    f'<path d="M-22 2 L-6 20 L24 -16" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/></g>')
        if u >= P_SLEEP + 0.9:
            k = clamp((u - P_MAKE + 0.8) / 0.6)
            if u < P_DONE:
                out += cursor(lerp(900, 420, ease(k)), lerp(700, 842, ease(k)), press=pr)
    return out


def s_site(lt):
    t = T["site"] + lt
    tod = 1.32
    base = room(t, tod) + scenery(right=False)
    if lt < P_SCR[1] - 0.1:
        # Mochi ao portátil, em cima de uma caixa
        out = base + box(1150, 935, 430, 200, "SALA", 2) + at(1150, 718, laptop(0.8 + 0.2 * math.sin(lt * 4)))
        peek = fade(lt, 0.5, 2.6, 0.4, 0.4)
        out += robot(t, lerp(2200, 1800, peek), 925, "atento", (-1, 0), 0.7)
        mx = kf(lt, [(0, 520), (0.5, 520), (1.5, 700)])
        b, rot = walk_bob(lt, 3.2, 11) if 0.5 <= lt < 1.5 else (0, 0)
        expr = "sad" if lt < 0.5 else "normal"
        out += floor_shadow(mx, 931, 240, 0.16) + mm(t, mx, 928 + b, 1.4, expr, rot=rot, mouth=meow(t))
    else:
        # a ficha colada numa caixa
        v = lt - (P_SCR[1] - 0.1)
        out = base + box(1290, 945, 640, 650, "", 1)
        photo = mm(t, 95, 292, 0.5, "happy", ground=False, blink=False, breathe=False)
        glow = ease((v - 1.0) / 0.4) * (0.75 + 0.25 * math.sin(lt * 6))
        out += at(1290, 335, f'<g transform="translate(-260,0)">{ficha("Mochi", "De manhã e à noite", "Bola de lã ao fim do dia", "Com a manta velha", photo, glow)}'
                  + tape(34, 10, -34) + tape(486, 10, 32) + '</g>', -2.0, 0.98, 0.98)
        expr = "happy" if v < 0.9 else "normal" if v < 1.6 else "sad"
        out += floor_shadow(660, 931, 240, 0.16) + mm(t, 660, 928, 1.4, expr, rot=5 * ease((v - 0.9) / 0.4), mouth=meow(t))
        if 1.6 <= v:
            out += word(fade(v, 1.6, 3.0, 0.2, 0.4), 660, 330 + 6 * math.sin(lt * 4), "?", 130, "#FFF8EA", -8)
    out += ambient(t, tod)
    if lt >= P_SCR[1] - 0.1:
        out = cam(out, lt, P_SCR[1] + 0.6, 12.0, 1.0, 1.08, 1100, 700)
    if P_SCR[0] <= lt < P_SCR[1] + 0.3:
        op = ease((lt - P_SCR[0]) / 0.4) * (1 - ease((lt - (P_SCR[1] - 0.1)) / 0.4))
        out += f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#3B3150"/>' + screen_view(lt - P_SCR[0], t) + '</g>'
    out += caption(fade(lt, 0.4, P_SCR[0] + 0.2, 0.3, 0.3), "Uma casa nova precisa de instruções.")
    out += caption(fade(lt, P_SCR[0] + 0.3, P_SCR[0] + 3.0), "O Mochi encontrou um site.")
    out += caption(fade(lt, P_SCR[0] + 3.6, P_SCR[1] - 0.1), "Para quem cuida dele saber a rotina.")
    out += caption(fade(lt, 10.3, 11.9, 0.3, 0.3), "Espera... e a minha manta?")
    return out


# ---------- 6. a manta ----------
def yarn(x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})"><circle r="42" fill="#E8646A" stroke="{LINE}" stroke-width="5"/>'
            '<path d="M-34 -18 Q0 -2 32 -26 M-40 6 Q0 22 40 0 M-26 30 Q4 36 30 24 M-12 -40 Q8 0 -4 40" fill="none" stroke="#FFC2C2" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M30 28 Q62 50 40 56 Q20 62 56 66" fill="none" stroke="#E8646A" stroke-width="6" stroke-linecap="round"/></g>')


def memories():
    return (f'<g transform="translate(-170,10)"><path d="M-56 -8 H56 L40 34 H-40 Z" fill="#3F6FB0" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="-10" rx="56" ry="14" fill="#C88A50" stroke="{LINE}" stroke-width="5"/></g>'
            + yarn(0, 0) +
            f'<g transform="translate(170,0)"><g stroke="#F6A623" stroke-width="9" stroke-linecap="round">'
            + "".join(f'<line x1="{math.cos(i * math.pi / 4) * 46:.0f}" y1="{math.sin(i * math.pi / 4) * 46:.0f}" x2="{math.cos(i * math.pi / 4) * 62:.0f}" y2="{math.sin(i * math.pi / 4) * 62:.0f}"/>' for i in range(8))
            + f'</g><circle r="34" fill="#FFD866" stroke="{LINE}" stroke-width="5"/></g>')


def cable_switch(on):
    """Extensão com interruptor no chão: é ela que acende o fio de luzes."""
    return ('<path d="M14 100 C 66 300 18 560 52 760 C 70 880 170 880 276 910" fill="none" stroke="#3E3A2E" stroke-width="6"/>'
            f'<rect x="262" y="892" width="130" height="40" rx="12" fill="#FFF8EA" stroke="{LINE}" stroke-width="5"/>'
            f'<rect x="300" y="{884 + (6 if on else 0)}" width="46" height="{22 - (6 if on else 0)}" rx="7" fill="{"#6BE08A" if on else "#D8343A"}" stroke="{LINE}" stroke-width="4"/>')


def s_manta(lt):
    t = T["manta"] + lt
    tod = 2.0
    lights = ease((lt - M_LIGHTS[0]) / (M_LIGHTS[1] - M_LIGHTS[0]))
    warm = ease((lt - M_HOME) / 2.2)
    out = room(t, tod) + scenery(right=False) + cable_switch(lt >= M_LIGHTS[0])
    # última pilha: a caixa de cima cai quando o robô bate
    stack = box(1590, 925, 340, 200, "", 3)
    fall = clamp((lt - M_BUMP - 0.15) / (M_LAND - M_BUMP - 0.15))
    wobble = 6 * math.sin((lt - M_BUMP) * 24) * (M_BUMP <= lt < M_BUMP + 0.2)
    bx_ = lerp(1590, 1450, fall)
    by_ = lerp(695, 805, fall ** 2) - 90 * math.sin(math.pi * fall)
    topbox = box_closed(240, 175, "", 0)
    if fall >= 1:
        topbox = (box_back(240, 175) + box_front(240, 175, "", 0) + box_flaps(240, 175))
    stack += at(bx_, by_, topbox, wobble - 90 * ease(fall))
    if fall >= 1:
        stack = floor_shadow(1370, 927, 200) + stack
    out += stack
    # robô
    rx = kf(lt, [(M_ROBOT, -320), (M_ROBOT + 0.5, -100), (M_BUMP, 1210), (M_BUMP + 0.25, 1130), (M_BUMP + 1.0, 335), (M_HOME + 0.2, 335), (M_HOME + 1.6, 420)])
    eyes, look = "normal", (0, 0)
    if M_ROBOT <= lt < M_BUMP:
        eyes, look = "normal", (1, 0)
    elif M_BUMP <= lt < M_BUMP + 1.0:
        eyes, look = "atento", (0.8, -0.4)
    elif M_BUMP + 1.0 <= lt < M_SNIFF + 0.8:
        eyes, look = "atento", (1, -0.3)
    elif M_SNIFF + 0.8 <= lt < M_HOME + 1.8:
        eyes = "feliz"
    elif lt >= M_HOME + 1.8:
        eyes = "fechado"
    rs = 0.74
    rob = robot(t, rx, 928, eyes, look, rs)
    # Mochi e manta
    heap_x = kf(lt, [(M_LAND, 1300), (M_LAND + 0.9, 1100), (M_DRAG, 1100), (M_KNEAD, 890)])
    hk = ease_out((lt - M_LAND) / 0.9)
    heap = (floor_shadow(heap_x, 931, 400 * hk, 0.18) + at(heap_x, 928, blanket_heap(), 0, max(hk, 0.05), max(hk, 0.05))) if lt >= M_LAND else ""
    x, y, s, expr, rot, flip, sx, sy = 640.0, 928.0, 1.4, "sad", 0.0, 1, 1.0, 1.0
    if lt < M_ROBOT + 0.4:
        rot = -4 * ease(lt / 1.5)
        if 2.3 <= lt:
            expr = "normal"
        if lt >= M_ROBOT:
            expr, flip = "shock", -1
    elif lt < M_WALK:
        expr, flip = "shock" if lt < M_LAND + 1.2 else "normal", -1 if lt < 4.85 else 1
        y += arc((lt - 4.45) / 0.8, 330)
        if 4.45 <= lt < 5.25:
            sy = 1.05
    elif lt < M_SNIFF:
        x = lerp(640, 870, ease((lt - M_WALK) / (M_SNIFF - M_WALK)))
        b, rot = walk_bob(lt, 3.0, 12)
        y, expr = y + b, "normal"
    elif lt < M_DRAG:
        u = ease((lt - M_SNIFF) / 0.5)
        x, y = lerp(870, 1040, u), 928 + arc(u, 90) - 20 * u
        expr = "sleep" if lt < M_MEM - 0.1 else "happy"
        rot = 8 * u + 2.5 * math.sin(lt * 5) * (lt < M_MEM)
    elif lt < M_KNEAD:
        u = ease((lt - M_DRAG) / 0.35)
        x = lerp(1040, heap_x - 235, u)
        y = 928 + arc(u, 100) - abs(math.sin(lt * 10)) * 10
        rot, expr = -9, "happy"
    elif lt < M_LIE:
        x = lerp(655, 900, ease((lt - M_KNEAD) / 0.4))
        y = lerp(928, 884, ease((lt - M_KNEAD) / 0.4)) + arc((lt - M_KNEAD) / 0.4, 110)
        expr = "happy"
        if lt >= M_KNEAD + 0.4:
            ph = math.sin((lt - M_KNEAD - 0.4) * math.pi * 2.5)
            rot, sy, sx = 5 * ph, 1 - 0.05 * abs(ph), 1 + 0.04 * abs(ph)
    else:
        u = ease((lt - M_LIE) / 0.8)
        x, y, expr = 900, 884 + 6 * u, "sleep"
        sy, sx = 1 - 0.22 * u, 1 + 0.12 * u
        sy *= 1 + 0.018 * math.sin(lt * 2.2)
    mo = mm(t, x, y, s, expr, ground=lt < M_SNIFF, rot=rot, flip=flip, sx=sx, sy=sy, mouth=meow(t))
    flat_k = ease((lt - M_KNEAD) / 0.4)
    if lt < M_LAND:
        sh_ = floor_shadow(x, 931, 240, 0.16) + mo
        out += sh_ + rob if lt < M_BUMP + 0.2 else rob + sh_
    elif lt < M_SNIFF:
        out += rob + heap + floor_shadow(x, 931, 240, 0.16) + mo
    elif lt < M_DRAG:
        out += rob + mo + heap
    elif lt < M_KNEAD:
        paw = (f'<line x1="{x + 75:.0f}" y1="842" x2="{heap_x - 135:.0f}" y2="905" stroke="#8B4A1E" stroke-width="42" stroke-linecap="round"/>'
               f'<line x1="{x + 75:.0f}" y1="842" x2="{heap_x - 135:.0f}" y2="905" stroke="{FUR}" stroke-width="29" stroke-linecap="round"/>')
        paw += f'<circle cx="{heap_x - 135:.0f}" cy="905" r="25" fill="#FFF6EA" stroke="#8B4A1E" stroke-width="7"/>'
        out += rob + floor_shadow(x, 931, 240, 0.16) + mo + heap + paw
    else:
        flat = floor_shadow(890, 912, 620, 0.17) + at(890, 890, blanket_flat(), 0, 1.0, flat_k) if flat_k > 0.02 else ""
        if flat_k < 1:
            out += at(890, 928, blanket_heap("mu_h2"), 0, 1 + 0.4 * flat_k, max(0.05, 1 - flat_k))
        out += flat + mo + at(900, 874, blanket_flap(), 0, 1.0, max(0.05, flat_k)) + rob
    if lt >= M_HOME:
        # o cheiro a casa enche a sala
        for i, (qx, qy, sc) in enumerate(((560, 850, 0.9), (1290, 800, 1.0), (330, 640, 0.8), (1560, 580, 0.9), (1810, 800, 0.8), (130, 860, 0.8), (1330, 430, 0.8))):
            op = ease((lt - M_HOME - 0.22 * i) / 0.8)
            out += scent(t + i * 0.7, qx, qy, op, "#FFD27A", 3, sc)
    out += ambient(t, tod, lights)
    if lights > 0.02:           # a luz fica mais dourada quando a casa passa a ser casa
        out += (f'<defs><radialGradient id="mu_lar" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFB347" stop-opacity="0.34"/>'
                f'<stop offset="1" stop-color="#FFB347" stop-opacity="0"/></radialGradient></defs>'
                f'<rect width="{W}" height="{H}" fill="#E8843C" opacity="{0.05 * lights + 0.05 * warm:.3f}"/>'
                f'<ellipse cx="890" cy="760" rx="{620 + 420 * warm:.0f}" ry="{400 + 220 * warm:.0f}" fill="url(#mu_lar)" opacity="{0.4 * lights + 0.6 * warm:.2f}"/>')
    # cheiro da manta, por cima da luz da noite
    sm = fade(lt, M_LAND + 1.0, M_DRAG + 0.2)
    out += scent(t, heap_x, 790, sm, "#FFD27A", 3, 1.0)
    if M_SNIFF + 0.5 <= lt < M_DRAG:
        for i in range(7):
            u = ((lt - M_SNIFF) * 0.6 + i * 0.29) % 1
            out += sparkle(heap_x - 190 + (i * 67) % 390, 780 - 300 * u, 0.9, math.sin(math.pi * u))
    if M_MEM <= lt < M_DRAG:
        op = fade(lt, M_MEM, M_DRAG, 0.35, 0.3)
        out += (f'<g opacity="{op:.2f}"><circle cx="880" cy="500" r="16" fill="#FFF" stroke="{INK}" stroke-width="5"/>'
                f'<circle cx="830" cy="455" r="26" fill="#FFF" stroke="{INK}" stroke-width="5"/></g>')
        out += bubble(600, 330, 540, 190, memories(), tail=(150, 22), op=op)
    if lt >= M_LIE + 1.0:
        out += zzz(lt, 1010, 560)
    if lt >= M_HOME + 2.0:
        out += zzz(lt + 0.4, 450, 760, 2, 40)
    out = cam(out, lt, M_LIE - 0.4, 21.0, 1.0, 1.13, 900, 800)
    out += burst(fade(lt, M_BUMP, M_BUMP + 0.8, 0.05, 0.3), 1240, 470, "TOC!", 80, r=112, rot=-7)
    out += burst(fade(lt, M_LIGHTS[0], M_LIGHTS[0] + 0.9, 0.05, 0.3), 440, 600, "CLIC!", 66, r=105, rot=-8)
    out += caption(fade(lt, 0.7, 3.4), "A primeira noite é a mais difícil.")
    out += caption(fade(lt, M_ROBOT + 0.5, M_BUMP - 0.1, 0.3, 0.3), "Outra vez tu?")
    out += caption(fade(lt, M_WALK + 0.1, M_MEM - 0.2, 0.3, 0.3), "A minha manta velha!")
    out += caption(fade(lt, M_MEM + 0.1, M_DRAG + 0.1, 0.3, 0.3), "Cheira a sestas, a sol e a mim.")
    out += caption(fade(lt, M_KNEAD + 0.3, M_LIE + 0.3, 0.3, 0.3), "Amassar bem...")
    out += caption(fade(lt, M_HOME + 0.3, 20.9, 0.5, 0.2), "A casa já cheira a casa.")
    return out


# ---------- cartões finais ----------
def night_card(t, cid):
    return (f'<defs><linearGradient id="{cid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171436"/><stop offset="1" stop-color="#3A2A52"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#{cid})"/>' + ambient(t, 0.0, 1.0))


def s_link(lt):
    t = T["link"] + lt
    return (night_card(t, "mu_nl") +
            f'<text x="960" y="500" font-family="{FONT}" font-weight="bold" font-size="130" fill="#F6C343" text-anchor="middle">Link na descrição</text>'
            f'<text x="960" y="606" font-family="{FONT}" font-size="52" fill="#FFF6EA" text-anchor="middle">Ficha de cuidados grátis, sem conta</text>'
            + paw_icon(960, 706, 0.9, "#E8744A") +
            f'<path d="M920 770 H1000 V850 H1050 L960 940 L870 850 H920 Z" fill="#FFF6EA" opacity="{0.65 + 0.35 * math.sin(lt * 5):.2f}" transform="translate(0,{8 * math.sin(lt * 4):.1f})"/>')


def s_fim(lt):
    t = T["fim"] + lt
    k = max(0.01, spring((lt - 0.6) / 1.0)) if lt > 0.6 else 0.01
    out = (night_card(t, "mu_nf") +
           f'<text x="900" y="420" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Obrigado por ver</text>'
           f'<g transform="translate(900,576) scale({k:.3f}) translate(-960,-536)"><rect x="560" y="480" width="800" height="112" rx="56" fill="#D8343A"/>'
           f'<text x="960" y="558" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text></g>'
           f'<text x="900" y="760" font-family="{FONT}" font-size="50" fill="#FFF6EA" text-anchor="middle">Há vídeos novos toda a semana</text>')
    out += at(1600, 975, blanket_flat("mu_fc"), 0, 0.8, 0.8) + mm(t, 1590, 975, 1.15, "happy", ground=False, mouth=meow(t))
    out += at(1595, 962, blanket_flap("mu_pc"), 0, 0.78, 0.78)
    for i in range(6):
        u = (lt * 0.35 + i * 0.17) % 1
        out += sparkle(1400 + (i * 89) % 420, 800 - 330 * u, 0.8, math.sin(math.pi * u))
    return out


SCENES = [("chegada", s_chegada), ("caixas", s_caixas), ("sol", s_sol), ("robo", s_robo), ("site", s_site), ("manta", s_manta),
          ("link", s_link), ("fim", s_fim)]


def frame_svg(t):
    name, fn = SCENES[0]
    for n, f in SCENES:
        if t >= T[n]:
            name, fn = n, f
    body = fn(t - T[name])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="#1E1B2E"/>{body}{dip(t)}</svg>')


DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_mudanca")


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        out_dir = os.environ.get("MOCHI_TMP", DIR)
        os.makedirs(out_dir, exist_ok=True)
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(out_dir, f"prev_mudanca_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=24)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_mudanca.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_mudanca.wav")), "-vf", MOCHI_VF, "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-crf", "21", "-maxrate", "4M", "-bufsize", "8M", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)