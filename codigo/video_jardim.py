"""'O Mochi tenta ser jardineiro' (1920x1080, 24 fps, 90 s). Sem falas: conta-se com animação.

casa (0-8) | semente (8-29) | mangueira (29-50) | cenoura (50-71) | vaso e erva-dos-gatos (71-83) | cartão (83-90)
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF
from mochi_longo import (H, W, FPS, FONT, INK, M, bulb, burst, caption, clamp, clock, ease, ease_out, fade, lerp, smell, sparkle,
                         spring, stamp, walk_bob, zzz)
from mochi_props_jardim import (HAT, bed, bird, bucket, carrot_plant, catnip, flower, garden_bg, heart, hole, hose, mound, nozzle,
                                pot_back, pot_front, puddle, roots, seed, soil_burst, sprout, stream, swirl_bg, tap, wet, worm)
from tempos_jardim import *  # noqa: F401,F403

VAQUINHA = "gofund.me/5d9e87b27"
CUTS = [T["e1"], T["e2"], T["e3"], T["fim"]]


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


def dip(t):
    op = 0.0
    for c in CUTS:
        if c - 0.3 <= t < c + 0.3:
            op = max(op, 1 - abs(t - c) / 0.3)
    if t < 0.6:
        op = max(op, 1 - t / 0.6)
    if t > TOTAL - 1.2:
        op = max(op, ease((t - (TOTAL - 1.2)) / 1.2))
    return f'<rect width="{W}" height="{H}" fill="#1E1B2E" opacity="{op:.2f}"/>' if op > 0.01 else ""


def icon_seed():
    return (f'<g transform="scale(1.5) translate(0,70)"><ellipse cx="0" cy="10" rx="110" ry="30" fill="#7A4E2E" stroke="{INK}" stroke-width="6"/>'
            f'<g transform="translate(0,0)">{sprout(110)}</g></g>')


def icon_hose():
    return (f'<g transform="scale(1.3)"><path d="M0 -110 Q50 -40 50 20 A50 50 0 0 1 -50 20 Q-50 -40 0 -110Z" fill="#7EC8F2" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
            f'<ellipse cx="-18" cy="20" rx="10" ry="20" fill="#FFFFFF" opacity="0.6"/></g>')


def icon_carrot():
    return f'<g transform="scale(1.0) translate(0,-30) rotate(180) translate(0,-60)"><g transform="rotate(180)">{carrot_plant(0, False)}</g></g>'


def title_card(lt, n, name, c1, c2, icon):
    if lt >= 2.5:
        return ""
    a = ease(lt / 0.5)
    b = ease((lt - 0.15) / 0.5)
    ic = spring((lt - 0.4) / 1.0) if lt > 0.4 else 0
    op = 1 - ease((lt - 1.9) / 0.6)
    return (f'<g opacity="{op:.2f}"><defs><linearGradient id="tc{n}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient></defs><rect width="{W}" height="{H}" fill="url(#tc{n})"/>'
            f'<g transform="translate({-900 * (1 - min(a, 1)):.0f},0)"><circle cx="380" cy="470" r="150" fill="#FFF6EA" stroke="{INK}" stroke-width="10"/>'
            f'<text x="380" y="530" font-family="{FONT}" font-weight="bold" font-size="190" fill="#D8343A" text-anchor="middle">{n}</text></g>'
            f'<g transform="translate({-900 * (1 - min(b, 1)):.0f},0)"><text x="620" y="440" font-family="{FONT}" font-weight="bold" font-size="76" fill="#FFF6EA" '
            f'stroke="{INK}" stroke-width="3">Tentativa {n}</text>'
            f'<text x="620" y="570" font-family="{FONT}" font-weight="bold" font-size="120" fill="#FFFFFF" stroke="{INK}" stroke-width="5">{name}</text></g>'
            f'<g transform="translate(1560,520) scale({max(ic, 0.001):.2f})">{icon}</g></g>')


def shovel(x, y):
    return (f'<g transform="translate({x},{y}) rotate(12)"><rect x="-7" y="-240" width="14" height="240" rx="6" fill="#B8774A" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="-22" y="-252" width="44" height="14" rx="6" fill="#B8774A" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M-30 0 L30 0 L22 60 Q0 80 -22 60 Z" fill="#B8BCC6" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/></g>')


# ---------- casa ----------
def s_casa(lt):
    x = lerp(-150, 960, ease(lt / 2.2)) if lt < 2.2 else 960.0
    bob, rot = walk_bob(lt, 3.4, 14) if lt < 2.2 else (0, 0)
    hop = -80 * math.sin(math.pi * (lt - C_IDEA) / 0.6) if C_IDEA <= lt < C_IDEA + 0.6 else 0
    out = garden_bg() + bed(1500, 935) + f'<g transform="translate(1500,935)">{flower(120, 0, "#FFE27A")}</g>'
    out += f'<g transform="translate(1500,935)"></g>' + shovel(380, 950)
    out += M(lt, x, 940 + bob + hop, 1.6, "happy" if lt >= C_IDEA else "normal", rot=rot, extra=HAT, mouth=meow(lt))
    if C_IDEA <= lt < C_IDEA + 3.0:
        out += bulb(x, 250, 1.0, ease((lt - C_IDEA) / 0.2) * (1 - ease((lt - (C_IDEA + 2.5)) / 0.5)))
    out += caption(fade(lt, 4.2, 7.6), "Hoje sou jardineiro!")
    return out


# ---------- 1. semente ----------
G1 = 1450
DUG = [(P_DIG1, P_DIG1 + 1.4), (P_DIG2, P_DIG2 + 1.2)]


def s_e1(lt):
    out = garden_bg() + bed(G1)
    x = kf(lt, [(0, -150), (2.5, 900), (2.9, 900), (3.6, 1130), (4.4, 1130), (4.8, 1240), (5.4, 1100), (7.0, 1100), (7.4, 1270),
                (9.0, 1270), (9.5, 1100), (10.4, 1100), (10.7, 1270), (11.8, 1270), (12.3, 1100), (13.6, 1100), (14.0, 1270),
                (P_POP, 1270), (P_POP + 0.8, 800)])
    y, rot, expr = 940.0, 0.0, "normal"
    if lt < 2.5:
        bob, rot = walk_bob(lt, 3.4, 14)
        y += bob
    if 3.0 <= lt < 5.4 or P_SPROUT <= lt < P_SPROUT + 1.4:
        expr = "happy"
    if 5.4 <= lt < 7.4 or 10.7 <= lt < 11.9 or P_PULL <= lt < P_POP:
        expr = "angry"
    if 5.4 <= lt < 7.0:
        rot = 4 * math.sin(lt * 9)
    if 7.4 <= lt < 9.2:
        expr = "shock"
    if 9.5 <= lt < 10.7:
        expr = "sad"
    if P_SPROUT <= lt < P_SPROUT + 0.5:
        y -= 70 * math.sin(math.pi * (lt - P_SPROUT) / 0.5)
    if P_PULL <= lt < P_POP:
        rot = -9 + 3 * math.sin(lt * 14)
    elif lt >= P_POP:
        rot = kf(lt, [(P_POP, -9), (P_POP + 0.4, -100), (P_POP + 0.8, -85), (P_POP + 1.8, -85), (P_POP + 2.3, 0)])
        expr = "shock" if lt < P_POP + 1.8 else "sad"
        if lt < P_POP + 0.8:
            y -= 230 * math.sin(math.pi * (lt - P_POP) / 0.8)
    dug = any(a <= lt < b for a, b in DUG)
    # chão
    if lt < P_COVER or dug or lt >= P_POP:
        out += hole(G1)
    else:
        out += mound(G1, 935)
    if P_PLANT - 0.8 <= lt < P_PLANT:
        u = (lt - (P_PLANT - 0.8)) / 0.8
        out += f'<g transform="translate({lerp(1250, G1, u):.0f},{lerp(780, 925, u) - 220 * math.sin(math.pi * u):.0f})">{seed(u * 400)}</g>'
    elif P_PLANT <= lt < P_COVER:
        out += f'<g transform="translate({G1},926)">{seed(20)}</g>'
    for a, b in DUG:
        if a <= lt < b:
            u = (lt - a) / (b - a)
            out += f'<g transform="translate({G1},{900 - 130 * min(1, u * 4):.0f})">{seed(math.sin(lt * 6) * 14)}</g>'
    if P_SPROUT <= lt < P_POP:
        h = 100 * ease((lt - P_SPROUT) / 1.0) + (40 * ease((lt - P_PULL) / (P_POP - P_PULL)) if lt >= P_PULL else 0)
        out += f'<g transform="translate({G1},925)">{sprout(h, 5 * math.sin(lt * 3))}</g>'
    out += M(lt, x, y, 1.6, expr, rot=rot, extra=HAT, mouth=meow(T["e1"] + lt))
    if lt >= P_POP:
        u = clamp((lt - P_POP) / 1.1)
        px, py = lerp(G1, 880, ease(u)), lerp(925, 905, u) - 420 * math.sin(math.pi * u)
        rr = 90 + 360 * u if u < 1 else 90
        out += f'<g transform="translate({px:.0f},{py:.0f}) rotate({rr:.0f})">{sprout(130)}{roots()}</g>'
    for t0, sx_ in [(P_COVER, G1), (P_DIG1, G1), (P_DIG1 + 1.4, G1), (P_DIG2, G1), (P_DIG2 + 1.2, G1), (P_POP, G1)]:
        out += soil_burst(lt, t0, sx_, 900)
    if 5.4 <= lt < 7.4 or 9.5 <= lt < 12.4:
        out += f'<g opacity="{fade(lt, 5.4, 7.4) + fade(lt, 9.5, 12.4):.2f}">{clock((lt - 5) * 2.4, 300, 250, 74)}</g>'
    out += burst(fade(lt, P_POP, P_POP + 1.0, 0.05, 0.4), 1120, 330, "PLOC!", 88, r=145, rot=-6)
    out += caption(fade(lt, 4.0, 7.2), "Cresce, semente!")
    out += caption(fade(lt, 9.6, 12.2), "Ainda nada...")
    out += caption(fade(lt, P_PULL - 0.2, P_POP + 0.2), "Vou ajudar a crescer!")
    out += caption(fade(lt, P_POP + 1.4, P_STAMP - 0.5), "Rebento arrancado")
    out += stamp(lt, P_STAMP, "FALHOU", 960, 420, 118)
    out += title_card(lt, 1, "Semente", "#A8DC8A", "#4F9A5A", icon_seed())
    return out


# ---------- 2. mangueira ----------
TAPX, FX = 250, 1500


def s_e2(lt):
    out = garden_bg() + bed(FX, 935, 270, 48)
    x = kf(lt, [(0, -150), (2.5, 700), (W_SHOCK, 700), (W_SHOCK + 1.0, 560), (W_HIT - 0.5, 560)])
    y, rot, expr = 940.0, 0.0, "normal"
    if lt < 2.5:
        bob, rot = walk_bob(lt, 3.4, 14)
        y += bob
    wetk = clamp((lt - (W_HIT + 0.4)) / 1.2)
    if W_ON <= lt < W_SHOCK:
        expr = "happy"
    elif W_SHOCK <= lt < W_HIT:
        expr = "shock"
    elif W_HIT <= lt < W_OFF:
        expr = "angry"
        x = 560 + 140 * math.sin((lt - W_HIT) * 2.6)
        y -= 46 * abs(math.sin((lt - W_HIT) * 5.2))
        rot = 5 * math.sin(lt * 9)
    elif lt >= W_OFF:
        expr = "sad"
        x = 560 + 140 * math.sin((W_OFF - W_HIT) * 2.6) * (1 - ease((lt - W_OFF) / 1.0))
        x = x if x > 560 else 560
        if 16.4 <= lt < 17.6:
            rot = 11 * math.sin(lt * 42)
    sy = 1 - 0.05 * wetk
    # poça
    pw = 0.0
    if lt >= W_ON + 0.7:
        pw = 120 + 1500 * ease((lt - (W_ON + 0.7)) / (W_OFF - W_ON)) if lt < W_OFF else 1620
    out += puddle(1180, 962, pw, 70 + pw * 0.05)
    # flores
    for i, (dx, col) in enumerate([(-110, "#F7B6C8"), (0, "#FFE27A"), (110, "#BFA3F0")]):
        g = 60 + 150 * ease((lt - W_ON) / 2.4) if lt >= W_ON else 60
        dr = ease((lt - (W_SHOCK - 1.0)) / 1.6)
        out += f'<g transform="translate({FX + dx},930)">{flower(g, dr, col, 6 * math.sin(lt * 2 + i) * (1 - dr))}</g>'
    # torneira, mangueira
    out += f'<g transform="translate({TAPX},935)">{tap()}</g>'
    if lt < 2.5:
        nx, ny, nang = x + 190, 800, -10
    elif lt < W_WILD:
        nx, ny, nang = x + 190, 790 + 8 * math.sin(lt * 2), -12
    elif lt < W_OFF:
        a = (lt - W_WILD) * 4.2
        nx, ny, nang = 1000 + 380 * math.cos(a), 600 + 180 * math.sin(1.7 * a), math.degrees(a) % 360
        if lt >= W_HIT:
            nx, ny = lerp(nx, x + 330, ease((lt - W_HIT) / 0.5)), lerp(ny, 700, ease((lt - W_HIT) / 0.5))
            nang = -8
    else:
        u = ease((lt - W_OFF) / 0.8)
        nx, ny, nang = lerp(x + 330, 900, u), lerp(700, 905, u * u), lerp(-8, 70, u)
    on_t = lt >= 2.5
    if on_t:
        out += hose(TAPX + 80, 820, nx - 30, ny, 70)
    # Mochi e água
    out += M(lt, x, y, 1.6, expr, rot=rot, sy=sy, extra=HAT + wet(lt, wetk), mouth=meow(T["e2"] + lt))
    if on_t:
        out += nozzle(nx, ny, nang)
    if W_ON <= lt < W_WILD:
        out += stream(nx + 50, ny - 14, FX, 900, lt, 1.0, 150)
    elif W_WILD <= lt < W_HIT:
        a2 = (lt - W_WILD) * 5.0
        out += stream(nx + 50 * math.cos(math.radians(nang)), ny + 50 * math.sin(math.radians(nang)), 1000 + 700 * math.sin(a2), 930, lt, 1.0, 100 + 60 * math.sin(a2 * 2))
    elif W_HIT <= lt < W_OFF:
        out += stream(nx + 50, ny - 4, x + 20 + 12 * math.sin(lt * 30), y - 250 + 20 * math.sin(lt * 20), lt, 1.0, 20)
    elif W_OFF <= lt < W_OFF + 0.5:
        out += stream(nx + 50, ny - 4, x + 20, y - 250, lt, 1 - (lt - W_OFF) / 0.5, 20)
    if 16.4 <= lt < 17.6:
        for i in range(10):
            a = i * 0.7 + lt * 3
            u = ((lt - 16.4) * 2.2 + i * 0.1) % 1
            out += (f'<circle cx="{x + math.cos(a) * (130 + 220 * u):.0f}" cy="{y - 230 + math.sin(a) * (90 + 140 * u):.0f}" r="{10 - 4 * u:.0f}" '
                    f'fill="#BFE6FA" stroke="#4FA3D9" stroke-width="3" opacity="{1 - u:.2f}"/>')
    out += burst(fade(lt, W_SHOCK, W_SHOCK + 1.1, 0.05, 0.4), 640, 300, "OPA!", 88, r=140, rot=-6)
    out += burst(fade(lt, W_HIT, W_HIT + 1.2, 0.05, 0.4), 900, 290, "SPLASH!", 78, r=170, rot=5)
    out += caption(fade(lt, 3.0, 7.6), "Regar um bocadinho...")
    out += caption(fade(lt, 7.6, 9.4), "Um bocadinho a mais")
    out += caption(fade(lt, W_OFF + 0.6, W_STAMP - 0.5), "O gato não gosta de água")
    out += stamp(lt, W_STAMP, "FALHOU", 960, 420, 118)
    out += title_card(lt, 2, "Mangueira", "#8FD7F2", "#3F82C0", icon_hose())
    return out


# ---------- 3. cenoura ----------
G3 = 1450
BK = 300
LAND = (1330, 898)


def s_e3(lt):
    out = garden_bg() + bed(G3) + f'<g transform="translate({BK},945)">{bucket()}</g>'
    x = kf(lt, [(0, -150), (2.5, 850), (3.2, 850), (3.8, 1240), (C_POP, 1240), (C_POP + 0.8, 640), (C_FLEE, 640), (C_FLEE + 0.8, BK)])
    y, rot, expr, sy = 940.0, 0.0, "normal", 1.0
    if lt < 2.5:
        bob, rot = walk_bob(lt, 3.4, 14)
        y += bob
    if 2.9 <= lt < 3.8:
        expr = "happy"
    elif 3.8 <= lt < C_POP:
        expr = "angry"
        rot = -9 + 4 * math.sin(lt * 7) * (1 if (lt - 3.8) % 1.4 < 0.7 else 0.3)
    elif C_POP <= lt < C_FLEE - 0.4:
        rot = kf(lt, [(C_POP, -9), (C_POP + 0.4, -100), (C_POP + 0.8, -85), (C_POP + 1.4, -85), (C_POP + 1.9, 0)])
        expr = "shock" if lt < C_POP + 1.4 else "sad"
        if lt < C_POP + 0.8:
            y -= 220 * math.sin(math.pi * (lt - C_POP) / 0.8)
    elif lt >= C_FLEE - 0.4:
        expr = "shock" if lt < C_TAKE else "sad"
        if C_FLEE - 0.4 <= lt < C_FLEE:
            y -= 110 * math.sin(math.pi * (lt - (C_FLEE - 0.4)) / 0.4)
        elif C_FLEE <= lt < C_FLEE + 0.8:
            y -= 40 * abs(math.sin((lt - C_FLEE) * 14))
        if C_FLEE + 0.8 <= lt < C_FLEE + 1.5:
            y -= 150 * ease((lt - (C_FLEE + 0.8)) / 0.7)
        elif lt >= C_FLEE + 1.5:
            y -= 150
        if C_FLEE + 1.5 <= lt < C_TAKE:
            rot = 4 * math.sin(lt * 25)
    # cenoura no chão
    if lt < C_POP:
        rise = 14 + 82 * ease((lt - 3.8) / 3.6) + (10 * math.sin(lt * 9) if lt >= 3.8 else 0)
        out += f'<g transform="translate({G3},935)">{carrot_plant(rise, True, "cg", 5 * math.sin(lt * 7) if lt >= 3.8 else 0)}</g>'
    else:
        out += hole(G3)
        if C_WORM <= lt:
            wh = 170 * ease((lt - C_WORM) / 0.6) * (1 - ease((lt - (C_TAKE + 0.8)) / 0.8))
            out += f'<g transform="translate({G3},930)">{worm(lt, wh)}</g>'
    out += M(lt, x, y, 1.6, expr, rot=rot, sy=sy, extra=HAT, mouth=meow(T["e3"] + lt))
    # cenoura a voar / caída
    if C_POP <= lt < C_TAKE:
        u = clamp((lt - C_POP) / 1.3)
        cx_, cy_ = lerp(G3, LAND[0], ease(u)), lerp(835, LAND[1], u) - 520 * math.sin(math.pi * u)
        cr = lerp(0, 82 + 360, ease_out(u)) if u < 1 else 82
        if lt >= C_BIRD + 1.0:
            u2 = (lt - C_TAKE) / 0.2
            cx_, cy_, cr = LAND[0], LAND[1], 82
        out += f'<g transform="translate({cx_:.0f},{cy_:.0f}) rotate({cr:.0f}) scale(0.62)">{carrot_plant(0, False)}</g>'
    # pássaro
    if C_BIRD <= lt < C_TAKE:
        u = ease((lt - C_BIRD) / 1.0)
        bx, by = lerp(2150, LAND[0] + 60, u), lerp(120, 818, u)
        land = lt >= C_BIRD + 1.0
        out += f'<g transform="translate({bx:.0f},{by:.0f}) scale({-1 if not land else -1},1)">{bird(0 if land else lt, 1.1)}</g>'
        out += burst(fade(lt, C_BIRD + 0.9, C_BIRD + 1.9, 0.05, 0.4), 1560, 460, "PIU!", 80, r=130, rot=5)
    elif lt >= C_TAKE:
        u = clamp((lt - C_TAKE) / 1.8)
        bx, by = lerp(LAND[0] + 60, 2250, ease(u)), lerp(818, 60, ease(u)) + 30 * math.sin(lt * 8)
        out += f'<g transform="translate({bx:.0f},{by:.0f})"><g transform="scale(1.1,1.1)">{bird(lt, 1.0)}</g>'
        out += f'<g transform="translate(110,36) rotate(-30) scale(0.5)">{carrot_plant(0, False)}</g></g>'
    out += soil_burst(lt, C_POP, G3, 900)
    out += burst(fade(lt, C_POP, C_POP + 1.0, 0.05, 0.4), 1100, 300, "POP!", 90, r=140, rot=-6)
    out += burst(fade(lt, C_WORM + 0.8, C_WORM + 1.9, 0.05, 0.4), 1620, 420, "MINHOCA!", 70, color="#D8343A", r=170, rot=7)
    out += caption(fade(lt, 3.6, 7.0), "Puxa, cenoura!")
    out += caption(fade(lt, C_TAKE + 0.4, C_STAMP - 0.5), "O jardim ganhou")
    out += stamp(lt, C_STAMP, "FALHOU", 960, 420, 118)
    out += title_card(lt, 3, "Cenoura", "#F6B26A", "#D9722B", icon_carrot())
    return out


# ---------- final ----------
PX, PY, BX = 720, 740, 1550


def s_fim(lt):
    t = T["fim"] + lt
    out = garden_bg() + bed(BX)
    g = ease((lt - F_SPROUT) / 2.6) if lt >= F_SPROUT else 0.0
    out += mound(BX, 935) + f'<g transform="translate({BX},930) scale(1.9)">{catnip(g, lt)}</g>'
    out += f'<ellipse cx="{PX}" cy="968" rx="230" ry="22" fill="#000" opacity="0.14"/>'
    out += f'<g transform="translate({PX},{PY})">{pot_back()}</g>'
    # Mochi
    high = lt >= F_HIGH
    s, expr, rot, sx, sy, flip = 1.6, "normal", 0.0, 1.0, 1.0, 1
    x = kf(lt, [(0, -150), (2.0, 500), (F_IN, 520), (F_IN + 1.0, PX), (F_WAKE + 0.5, PX), (F_WAKE + 1.6, 1330), (F_HIGH, 1370)])
    y = 940.0
    if lt < 2.0:
        bob, rot = walk_bob(lt, 3.4, 14)
        y += bob
        expr = "sad"
    elif lt < F_IN:
        expr = "sad"
    elif lt < F_IN + 1.0:
        u = (lt - F_IN) / 1.0
        y = lerp(940, PY + 32, ease(u)) - 170 * math.sin(math.pi * u)
        s = lerp(1.6, 1.3, ease(u))
        expr = "sad"
    elif lt < F_WAKE:
        s, y, expr = 1.3, PY + 32, "sleep"
        u = ease((lt - F_SLEEP) / 1.0)
        sy, sx = lerp(1.0, 0.76, u), lerp(1.0, 1.12, u)
    elif lt < F_WAKE + 0.5:
        s, y, expr = 1.3, PY + 32 - 110 * math.sin(math.pi * (lt - F_WAKE) / 0.5), "shock"
    elif lt < F_WAKE + 1.6:
        u = (lt - F_WAKE - 0.5) / 1.1
        s, expr = lerp(1.3, 1.6, ease(u)), "normal"
        y = lerp(PY + 32, 940, ease(u)) - 190 * math.sin(math.pi * u)
        rot = 6 * math.sin(lt * 10)
    elif not high:
        expr = "normal"
        rot = 7 * math.sin(lt * 12)
    else:
        u = lt - F_HIGH
        expr = "happy"
        e_ = ease(u / 1.0)
        rot = 360 * 0.45 * u * e_
        cxm = 1370 + 70 * math.sin(lt * 1.5)
        cym = lerp(940 - 300, 560, e_) + 30 * math.sin(lt * 3)
        a_ = math.radians(rot)
        x, y = cxm - math.sin(a_) * 300 * (1.0), cym + math.cos(a_) * 300
    # fundo psicadélico
    out += swirl_bg(lt, ease((lt - F_HIGH) / 1.0) if high else 0.0, x, y - 220)
    out += M(t, x, y, s, expr, rot=rot, sx=sx, sy=sy, extra=HAT, mouth=meow(t), shadow=not high, flip=flip)
    out += f'<g transform="translate({PX},{PY})">{pot_front()}</g>'
    if F_SLEEP + 0.8 <= lt < F_WAKE:
        out += zzz(lt, PX + 100, PY - 300)
    if F_SPROUT + 2.0 <= lt < F_HIGH + 1.0:
        k = ease((lt - F_SPROUT - 2.0) / 1.0)
        for i in range(3):
            out += smell(lt + i * 0.3, 1400 - i * 150, 700 + 20 * i, k)
    if high:
        for i in range(9):
            u = ((lt - F_HIGH) * 0.55 + i * 0.37) % 1
            hx = x + 330 * math.sin(i * 1.9 + lt * 0.8)
            out += heart(hx, y - 200 - 420 * u, 1.0 + 0.5 * math.sin(i), math.sin(math.pi * u), ["#F06A8A", "#FFE98A", "#BFA3F0"][i % 3])
            out += sparkle(x + 360 * math.cos(i * 0.9 + lt * 1.4), y - 240 + 260 * math.sin(i * 1.3 + lt * 1.1), 1.2 + 0.4 * math.sin(lt * 5 + i), 0.9)
    out += caption(fade(lt, 1.8, 4.8), "Chega de jardinagem...")
    out += caption(fade(lt, 6.4, 9.6), "Afinal, era erva-dos-gatos")
    out += caption(fade(lt, 10.6, 12.0), "Mochi noutro mundo")
    if t >= T["cartao"]:
        op = ease((t - T["cartao"]) / 0.6)
        out += (f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#1E1B2E" opacity="0.97"/>'
                f'<text x="960" y="360" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Ajuda o Mochi</text>'
                f'<text x="960" y="470" font-family="{FONT}" font-weight="bold" font-size="80" fill="#F6C343" text-anchor="middle">a chegar ao Japão</text>'
                f'<rect x="560" y="550" width="800" height="112" rx="56" fill="#D8343A"/>'
                f'<text x="960" y="628" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">{VAQUINHA}</text>'
                f'<text x="960" y="760" font-family="{FONT}" font-size="50" fill="#FFF6EA" text-anchor="middle">Link na descrição</text></g>')
        out += M(t, 1650, 1040, 1.1, "happy", op=op, mouth=meow(t))
    return out


def frame_svg(t):
    if t < T["e1"]:
        body = s_casa(t)
    elif t < T["e2"]:
        body = s_e1(t - T["e1"])
    elif t < T["e3"]:
        body = s_e2(t - T["e2"])
    elif t < T["fim"]:
        body = s_e3(t - T["e3"])
    else:
        body = s_fim(t - T["fim"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="#EAF7E4"/>{body}{dip(t)}</svg>')


DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_jardim")


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(DIR, f"prev_jar_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=48)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_jardim.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_jardim.wav")), "-vf", MOCHI_VF, "-c:v", "libx264", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    print(out)
