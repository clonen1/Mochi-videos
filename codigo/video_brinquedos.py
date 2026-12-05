"""'Brinquedos' (1920x1080, 24 fps, 94 s). O Mochi fica fechado numa loja de brinquedos e o aspirador ajuda-o a juntar dois ursinhos.

fecho (0-11) | brilho (11-23) | olhos (23-35) | urso (35-46.5) | lugar (46.5-57.5) | laço (57.5-68) | armário (68-77) | juntos (77-84) | manhã (84-89.6) | cartão
"""
import math
import os
import shutil
import subprocess
import sys
from multiprocessing import Pool

import cairosvg

from mochi_kit import MOCHI_VF
from mochi_longo import FONT, FPS, H, M, W, burst, caption, clamp, ease, ease_out, fade, lerp, sparkle, spring, walk_bob, zzz
from mochi_props_aspirador import ASSENTO, aspirador
from mochi_props_brinquedos import (AZUL, BOX_X, BOX_Y, CUP_X, LAMP_POS, ROSA, SLOT_L, SLOT_R, ball, basket, cupboard, cupboard_shadow,
                                    dust, heart, laco, light, pairbox_back, pairbox_front, shop_back, under_bg, under_light, ursinho)
from tempos_brinquedos import *  # noqa: F401,F403

DIR = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(DIR, "frames_brinquedos")
FEET = 950
BX = 860                          # cesto
BEAR_L, BEAR_R, BEAR_Y = BOX_X + SLOT_L, BOX_X + SLOT_R, BOX_Y - 42


def meow(t):
    for t0 in MEOWS:
        if t0 <= t <= t0 + 0.6:
            return max(0.0, math.sin(math.pi * (t - t0) / 0.6)) ** 0.8
    return 0.0


def kf(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b:
            return lerp(va, vb, ease((t - a) / (b - a)))
    return pts[-1][1]


def bump(t, a, d):
    return math.sin(math.pi * (t - a) / d) if a <= t < a + d else 0.0


def mochi(t, x, y, expr="normal", s=1.45, **kw):
    kw.setdefault("mouth", meow(t))
    return M(t, x, y, s, expr, **kw)


def asp(t, x, y, s=0.82, olhos="normal", look=(0, 0), tilt=0.0, **kw):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({tilt:.1f}) scale({s:.3f})">{aspirador(t, olhos, look, **kw)}</g>'


def bear(x, y, s=1.0, **kw):
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})">{ursinho(**kw)}</g>'


def boxed(left="", right="", between=""):
    """A caixa com o que está lá dentro."""
    g = f'transform="translate({BOX_X},{BOX_Y})"'
    return f'<g {g}>{pairbox_back()}</g>{left}{right}{between}<g {g}>{pairbox_front()}</g>'


def lonely(t):
    """O ursinho azul sozinho (antes de haver par)."""
    breath = 1.5 * math.sin(t * 1.4)
    tilt = 11 + breath + 7 * bump(t, SIGH, 1.8)
    return bear(BEAR_L, BEAR_Y + 3 * bump(t, SIGH, 1.8), 1.0, bow=AZUL, mood="triste", tilt=tilt)


# ---------- ambiente ----------
def ambiente(t):
    apagada = ease((t - LUZ_OFF) / 0.35)
    manha = ease((t - (HUG + 0.8)) / 6.0)
    lamps = [ease((t - a) / 0.5) for a in LAMPS]
    lamps = [max(k, 1 - apagada) * 1.0 for k in lamps]
    return apagada, manha, lamps


def train_x(t):
    if t < TRAIN:
        return 810.0
    # volta atrás de volta: sai por um lado e entra pelo outro
    d = (t - TRAIN) * 150 * ease((t - TRAIN) / 1.5)
    return 470 + ((810 - 470 + d) % 1250)


def shop(t, actors_back="", actors="", under="", box=None, bk=True):
    """Compõe a sala: `under` = o que está debaixo do armário."""
    apagada, manha, lamps = ambiente(t)
    w = shop_back(t, manha, lamps, train_x(t))
    w += cupboard_shadow() + under + cupboard()
    w += boxed(lonely(t)) if box is None else box
    return w + actors_back + actors


def glow_eyes(x, y, s, op, blink=False):
    if op <= 0.01:
        return ""
    out = ""
    for sx in (-48, 48):
        cx, cy = x + sx * s, y - 56 * s
        out += (f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{46 * s:.0f}" ry="{36 * s:.0f}" fill="#8FF3E0" opacity="{0.2 * op:.2f}"/>'
                f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{21 * s:.0f}" ry="{(3 if blink else 22) * s:.0f}" fill="#A8FFF0" opacity="{0.9 * op:.2f}"/>')
        if not blink:
            out += f'<circle cx="{cx + 6 * s:.0f}" cy="{cy:.0f}" r="{8 * s:.0f}" fill="#17323F" opacity="{op:.2f}"/>'
    return out


# ---------- cenas: devolvem (mundo, brilhos_sobre_a_luz, por_cima) ----------
def s_fecho(t):
    x, y, expr, rot, sx, sy = float(BX), 905.0, "sleep", 7.0, 1.04, 0.9
    inside = True
    if t < WAKE:
        sy *= 1 + 0.025 * math.sin(t * 2.1)
    elif t < WAKE + 0.5:
        expr, rot, sx, sy = "shock", 0.0, 1.0, 1.0
        y -= 85 * bump(t, WAKE, 0.5)
    elif t < OUT:
        rot, sx, sy = 4 * math.sin((t - WAKE) * 4), 1.0, 1.0
        expr = "normal"
    elif t < OUT + 0.9:
        u = (t - OUT) / 0.9
        x = lerp(BX, 1140, u)
        y = lerp(905, FEET, u) - 330 * math.sin(math.pi * u)
        rot, sx, sy, expr, inside = 8 * math.sin(math.pi * u), 1.0, 1.0, "happy", u < 0.4
    else:
        inside = False
        x, rot, sx, sy = 1140.0, 0.0, 1.0, 1.0
        y = FEET
        if t < OUT + 1.4:
            sy, sx, expr = 0.9, 1.07, "normal"
        elif t < 9.6:
            rot = 5 * math.sin((t - 8.0) * 2.4)
            expr = "normal"
        else:
            expr = "shock"
    m = mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy, shadow=not inside)
    bk = f'<g transform="translate({BX},932)">{basket(False)}</g>'
    fr = f'<g transform="translate({BX},932)">{basket(True)}</g>'
    actors = bk + (m + fr if inside else fr + m)
    w = shop(t, actors=actors)
    over = ""
    if t < WAKE - 0.2:
        over += zzz(t, 960, 480, 3, 56)
    over += burst(fade(t, LUZ_OFF, LUZ_OFF + 1.2, 0.05, 0.4), 1500, 330, "CLIC!", 70, r=125, rot=7)
    cards = caption(fade(t, 0.3, 2.7), "Uma sesta no cesto dos peluches")
    cards += caption(fade(t, 3.4, 6.2), "A loja fechou")
    cards += caption(fade(t, 7.4, 10.8), "E o Mochi ficou lá dentro")
    return w, "", over + cards


def s_brilho(t):
    x = kf(t, [(11, 1140), (13.4, 1000), (15.0, 1000), (17.4, 800), (BOUNCE[0] - 0.4, 800), (BOUNCE[0], 860)])
    y, rot, expr, sx, sy = float(FEET), 0.0, "shock", 1.0, 1.0
    if 11.0 <= t < 13.4:
        bob, rot = walk_bob(t, 1.9, 9)
        y += bob
        expr = "shock" if t < 12.4 else "happy"
    elif t < 15.0:
        expr = "happy"
        rot = 6 * math.sin((t - 13.4) * 3.2)
    elif t < 17.4:
        bob, rot = walk_bob(t, 3.0, 15)
        y += bob
        expr = "happy"
    elif t < BOUNCE[0] - 0.3:
        expr = "happy"
        sy, sx = 0.93, 1.05
    else:
        x, expr = 860.0, "happy"
        for b in BOUNCE:
            y -= 105 * bump(t, b - 0.28, 0.62)
            if b + 0.34 <= t < b + 0.55:
                sy, sx = 0.92, 1.06
        if t > 21.8:
            expr = "happy"
            rot = 6 * math.sin((t - 21.8) * 5) * (1 - ease((t - 22.4) / 0.6))
    # bola
    top = FEET - 455
    if t < BOUNCE[0] - 0.8:
        bx, by = kf(t, [(15.2, 330), (17.6, 640)]), FEET - 48
        if t < 15.2:
            bx = -300
    elif t < BOUNCE[0]:
        u = (t - BOUNCE[0] + 0.8) / 0.8
        bx, by = lerp(640, 860, u), lerp(FEET - 48, top, u) - 240 * math.sin(math.pi * u)
    elif t < BOUNCE[2]:
        i = 0 if t < BOUNCE[1] else 1
        u = (t - BOUNCE[i]) / (BOUNCE[i + 1] - BOUNCE[i])
        bx, by = 860 + (40 if i == 0 else -40) * math.sin(math.pi * u), top - (230 + 70 * i) * math.sin(math.pi * u) - 105 * 0
    else:
        u = clamp((t - BOUNCE[2]) / 1.3)
        bx, by = lerp(860, 1190, u), lerp(top, FEET - 48, u * u) - 270 * math.sin(math.pi * u)
        if t > BOUNCE[2] + 1.3:
            v = t - BOUNCE[2] - 1.3
            bx, by = 1190 + 90 * ease(v / 1.2), FEET - 48 - 55 * abs(math.sin(v * 6)) * max(0, 1 - v)
    actors = f'<g transform="translate({BX},932)">{basket(False)}{basket(True)}</g>' if False else ""
    bk = f'<g transform="translate({1860},945) scale(0.8)">{basket(False)}{basket(True)}</g>'
    actors += bk + mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy) + (ball(bx, by, 48, t * 160) if bx > -200 else "")
    w = shop(t, actors=actors)
    glow = ""
    for i, a in enumerate(LAMPS):
        k = fade(t, a, a + 1.6, 0.2, 0.9)
        if k > 0.01:
            px, py = LAMP_POS[i]
            glow += sparkle(px - 120, py + 90, 1.4, k) + sparkle(px + 105, py + 40, 1.0, k)
    if 13.8 <= t < 22.5:
        for i, (px, py) in enumerate([(700, 660), (1240, 560), (505, 520), (1560, 150), (1330, 370), (960, 90)]):
            glow += sparkle(px, py, 0.8 + 0.4 * (i % 3), max(0.0, math.sin(t * 2.3 + i * 1.9)) * fade(t, 13.8, 22.5, 0.6, 0.8))
    cards = caption(fade(t, 11.5, 14.0), "Uma loja inteira de brinquedos")
    cards += caption(fade(t, 14.4, 17.2), "E só para ele")
    cards += caption(fade(t, 18.3, 22.2), "A melhor noite da vida dele")
    return w, glow, cards


def s_olhos(t):
    x = kf(t, [(23, 900), (CHARGE, 900), (CHARGE + 0.2, 900)])
    y, rot, expr, sx, sy = float(FEET), 0.0, "happy", 1.0, 1.0
    if SEE <= t < CHARGE:
        expr = "shock"
        y -= 60 * bump(t, SEE, 0.45)
        sy = 1.0
        rot = 2.0 * math.sin(t * 30) * ease((t - SEE - 1.0) / 0.6)
    elif CHARGE <= t < CHARGE + 0.8:
        u = (t - CHARGE) / 0.8
        expr = "shock"
        x = lerp(900, 1120, ease(u))
        y -= 330 * math.sin(math.pi * u)
        rot = 14 * math.sin(math.pi * u)
    elif CHARGE + 0.8 <= t < HIDE + 0.2:
        expr = "shock"
        bob, rot = walk_bob(t, 4.6, 24)
        x = lerp(1120, 1150, ease((t - CHARGE - 0.8) / 0.8))
        y += bob
    elif t >= HIDE + 0.2:
        x = 1150
        expr = "angry" if t < BACK + 0.8 else "normal"
        sy, sx = 0.93, 1.04
        rot = 1.8 * math.sin(t * 28) * (1 - ease((t - BACK) / 1.0))
    # aspirador
    ax = kf(t, [(CHARGE - 0.25, CUP_X), (HIDE, 760), (BACK, 760), (BACK + 2.0, CUP_X)])
    out_k = clamp((ax - CUP_X) / 420)
    ay, s = 897 + 65 * ease(out_k), 0.6 + 0.24 * ease(out_k)
    olhos, look, tilt = "normal", (0.8, 0), 0.0
    if CHARGE - 0.2 <= t < HIDE:
        olhos, tilt = "atento", 2.5 * math.sin(t * 20)
    elif HIDE <= t < BACK:
        olhos = "atento" if t < HIDE + 0.8 else "normal"
        tilt = 6 * math.sin((t - HIDE) * 3.4)
        look = (math.sin((t - HIDE) * 2.6), -0.3)
    elif t >= BACK:
        olhos, look = "fechado" if t > BACK + 0.4 else "normal", (-0.8, 0.4)
    a = asp(t, ax, ay, s, olhos, look, tilt)
    hidden = ay < 915
    under = a if hidden and t >= EYES + 0.4 else ""
    actors = f'<g transform="translate(1860,945) scale(0.8)">{basket(False)}{basket(True)}</g>' + ("" if hidden else a) + mochi(t, x, y, expr, rot=rot, sx=sx, sy=sy)
    w = shop(t, actors=actors, under=under)
    glow = ""
    if EYES <= t < CHARGE - 0.1 or t > BACK + 1.9:
        op = ease((t - EYES) / 0.8) if t < 30 else fade(t, BACK + 1.9, 35.5, 0.3, 0.2) * 0.0
        glow = glow_eyes(CUP_X, 897, 0.6, op, blink=(25.2 < t < 25.36) or (27.1 < t < 27.26))
    over = burst(fade(t, CHARGE, CHARGE + 1.3, 0.05, 0.4), 560, 330, "VRUUUM!", 62, r=165, rot=-7)
    cards = caption(fade(t, 23.4, 25.8), "Até que...", 130)
    cards += caption(fade(t, 26.1, 28.3), "Há olhos no escuro", 130)
    cards += caption(fade(t, 29.6, 31.8), "O aspirador. Aqui também?!", 130)
    cards += caption(fade(t, 32.4, 34.8), "Fugir. Com muita dignidade.", 130)
    return w, glow, over + cards


def s_urso(t):
    x = kf(t, [(35, 1150), (SEE_BEAR + 0.8, 1150), (39.4, 1090)])
    y, rot, expr = float(FEET), 0.0, "angry"
    if t >= SEE_BEAR:
        expr = "shock" if t < SEE_BEAR + 1.2 else "normal"
        y -= 40 * bump(t, SEE_BEAR, 0.4)
    if t >= SEE_BEAR + 1.2:
        rot = 6 * ease((t - SEE_BEAR - 1.2) / 1.0)
    if t >= SIGH + 0.4:
        expr = "sad"
    actors = mochi(t, x, y, expr, rot=rot)
    w = shop(t, actors=actors)
    over = ""
    if SIGH + 0.3 <= t < SIGH + 1.9:
        u = (t - SIGH - 0.3) / 1.6
        over = ""
        w += (f'<path d="M{BEAR_L - 80} {BEAR_Y - 130 - 50 * u:.0f} q -26 -16 -52 0 q -26 16 -52 0" fill="none" stroke="#FFF6EA" stroke-width="7" '
              f'stroke-linecap="round" opacity="{math.sin(math.pi * u):.2f}"/>')
    cards = caption(fade(t, 35.6, 38.2), "Na prateleira de baixo...")
    cards += caption(fade(t, 38.7, 42.0), "...um ursinho sozinho")
    cards += caption(fade(t, 42.7, 46.2), "Na caixa há lugar para dois")
    return w, "", over + cards


def s_lugar(t):
    x, y, rot, expr, sx, sy, s = 1090.0, float(FEET), 6.0, "normal", 1.0, 1.0, 1.45
    inbox = False
    if t < JUMP_IN - 0.4:
        expr = "happy" if t > 47.0 else "normal"
        y -= 30 * bump(t, 47.0, 0.4)
        rot = 0
    elif t < JUMP_IN:
        expr, sy, sx, rot = "happy", 0.9, 1.07, 4 * math.sin(t * 16)
    elif t < JUMP_IN + 0.85:
        u = (t - JUMP_IN) / 0.85
        x, y = lerp(1090, BEAR_R, u), lerp(FEET, BEAR_Y + 4, u) - 280 * math.sin(math.pi * u)
        s = lerp(1.45, 0.98, ease(u))
        sx = lerp(1.0, 0.86, ease(u))
        expr, rot = "happy", 10 * math.sin(math.pi * u)
        inbox = u > 0.6
    elif t < FALL:
        x, y, s, sx, rot, inbox = BEAR_R, BEAR_Y + 4, 0.98, 0.86, 0.0, True
        expr = "happy"
        if t > 51.6:
            expr = "angry"            # a esforçar-se para caber
            sx = 0.86 + 0.05 * math.sin(t * 14)
            rot = 4 * math.sin(t * 9)
    elif t < FALL + 0.8:
        u = (t - FALL) / 0.8
        x, y = lerp(BEAR_R, 1150, u), lerp(BEAR_Y + 4, FEET, u * u) - 190 * math.sin(math.pi * u)
        s, sx = lerp(0.98, 1.45, ease(u)), lerp(0.86, 1.0, u)
        expr, rot = "shock", -360 * 0 - 22 * math.sin(math.pi * u)
    else:
        x, rot = 1150.0, 0.0
        expr = "ko" if t < FALL + 1.7 else "sad"
        if t < FALL + 1.7:
            sy, sx = 0.82, 1.12
    m = mochi(t, x, y, expr, s=s, rot=rot, sx=sx, sy=sy, shadow=not inbox)
    look = ""
    bt = 11.0
    mood = "triste"
    if JUMP_IN + 1.0 <= t < FALL:
        bt, mood = -9 * ease((t - JUMP_IN - 1.0) / 0.5), "calmo"
    left = bear(BEAR_L, BEAR_Y, 1.0, bow=AZUL, mood=mood, tilt=bt + 1.5 * math.sin(t * 1.4))
    if inbox:
        w = shop(t, box=boxed(left, m))
    else:
        w = shop(t, box=boxed(left), actors=m)
    over = burst(fade(t, FALL, FALL + 1.2, 0.05, 0.4), 1050, 330, "POFF!", 74, r=130, rot=-6)
    cards = caption(fade(t, 46.8, 49.2), "O Mochi teve uma ideia")
    cards += caption(fade(t, 49.7, 52.4), "Ofereceu-se para o lugar vazio")
    cards += caption(fade(t, 54.4, 57.2), "Não era bem a mesma coisa")
    return w, look, over + cards


def s_laco(t):
    x, y, rot, expr, sx, sy, s = 1150.0, float(FEET), 0.0, "sad", 1.0, 1.0, 1.45
    ax = kf(t, [(VOLTA, CUP_X), (VOLTA + 2.8, 700), (GO, 700), (GO + 1.9, 330)])
    out_k = clamp((ax - CUP_X) / 400)
    ay, a_s = 897 + 68 * ease(out_k), 0.6 + 0.25 * ease(out_k)
    olhos, look, tilt = "normal", (0.8, 0), 0.0
    if VOLTA + 2.8 <= t < RIDE:
        look = (0.9, -0.5)
        tilt = -4 * bump(t, LACO - 0.1, 0.9) - 3 * bump(t, 63.2, 0.7)
        olhos = "feliz" if t > 63.4 else "normal"
    if t >= RIDE:
        olhos, look = ("feliz", (0, 0)) if t < GO else ("turbo", (-0.9, 0))
    if VOLTA + 1.2 <= t < LACO:
        expr = "angry"
        sy, sx = 0.93, 1.04
        rot = 1.6 * math.sin(t * 26)
    elif LACO <= t < LACO + 1.7:
        expr = "shock"
        y -= 45 * bump(t, LACO, 0.45)
    elif t >= LACO + 1.7:
        expr = "happy"
    riding = False
    if RIDE <= t < RIDE + 0.9:
        u = (t - RIDE) / 0.9
        x = lerp(1150, 700, ease(u))
        y = lerp(FEET, ay + ASSENTO * a_s, u) - 260 * math.sin(math.pi * u)
        s = lerp(1.45, 1.15, u)
        expr = "happy"
        riding = True
    elif t >= RIDE + 0.9:
        x, y, s = ax, ay + ASSENTO * a_s, lerp(1.15, 0.9, ease(1 - out_k))
        expr = "happy" if t < GO + 0.9 else "shock"
        rot = 5 * ease((t - GO) / 0.4)
        riding = True
    a = asp(t, ax, ay, a_s, olhos, look, tilt)
    bow = ""
    if ay >= 915 or t > VOLTA + 1:
        bow = laco(ax + 190 * a_s, ay - 188 * a_s, ROSA, 1.05 * a_s / 0.85, 18 + tilt)
    hidden = ay < 915 and t < VOLTA + 1.5
    m = mochi(t, x, y, expr, s=s, rot=rot, sx=sx, sy=sy, shadow=not riding)
    w = shop(t, under=a if hidden else "", actors=("" if hidden else a + bow) + m)
    glow = glow_eyes(CUP_X, 897, 0.6, fade(t, 57.7, VOLTA + 0.5, 0.4, 0.3))
    if LACO <= t < LACO + 2.4:
        k = fade(t, LACO, LACO + 2.4, 0.2, 0.6)
        bxp, byp = ax + 190 * a_s, ay - 188 * a_s
        glow += sparkle(bxp + 55, byp - 40, 1.3, k) + sparkle(bxp - 45, byp - 55, 0.9, k) + sparkle(BEAR_L + 70, BEAR_Y - 130, 1.1, k)
    cards = caption(fade(t, 57.8, 60.4), "Os olhos voltaram", 130)
    cards += caption(fade(t, 61.2, 63.6), "E trazia um laço cor-de-rosa", 130)
    cards += caption(fade(t, 64.0, 67.6), "Igual ao do ursinho. Só que rosa.", 130)
    return w, glow, cards


UB_X, UB_Y = 1420, 925          # o par debaixo do armário


def s_armario(t):
    ax = kf(t, [(68, -150), (70.6, 700), (SUCK[0], 740), (SUCK[1], 840), (SNEEZE, 840), (76.2, 800)])
    ay = 955.0
    olhos, look, tilt = "normal", (0.9, 0), 0.0
    if FOUND <= t < SUCK[0]:
        olhos = "atento"
    elif SUCK[0] <= t < SUCK[1]:
        olhos = "turbo"
        tilt = 1.6 * math.sin(t * 34)
    elif t >= SNEEZE:
        olhos = "fechado" if t < HAPPY else "feliz"
        tilt = -7 * bump(t, SNEEZE, 0.5)
    po = 1 - ease((t - SUCK[0]) / (SUCK[1] - SUCK[0]))
    mood = "triste" if t < HAPPY else "feliz"
    hop = 45 * bump(t, HAPPY, 0.5)
    mx = kf(t, [(68, -520), (68.6, -420), (71.2, 270)])
    y, rot, expr, sx, sy = 975.0, 0.0, "normal", 1.05, 0.86
    if t < 71.2:
        bob, rot = walk_bob(t, 2.6, 10)
        y += bob
    elif SUCK[0] + 0.3 <= t < SNEEZE:
        expr = "shock" if t < SUCK[1] - 0.5 else "angry"
        rot = -4 * ease((t - SUCK[1] + 0.5) / 0.5)
    elif SNEEZE <= t < SNEEZE + 0.8:
        expr = "ko"
        rot = 13 * bump(t, SNEEZE, 0.5)
        y -= 40 * bump(t, SNEEZE, 0.5)
    elif t >= HAPPY:
        expr, sx, sy = "happy", 1.0, 0.94
        y -= 40 * bump(t, HAPPY + 0.2, 0.45)
    w = under_bg(t)
    w += bear(UB_X, UB_Y - hop, 1.3, bow=ROSA, bow_on=False, mood=mood, tilt=-14 * po - 2, po=po)
    w += mochi(t, mx, y, expr, s=1.3, rot=rot, sx=sx, sy=sy)
    w += asp(t, ax, ay, 1.0, olhos, look, tilt)
    w += laco(ax + 190, ay - 188, ROSA, 1.15, 18 + tilt) if t < HAPPY else ""
    if t >= HAPPY:
        u = ease((t - HAPPY) / 0.7)
        px, py = lerp(ax + 190, UB_X, u), lerp(ay - 188, UB_Y - hop - 139, u) - 160 * math.sin(math.pi * u)
        w += laco(px, py, ROSA, lerp(1.15, 1.2, u), 18 * (1 - u) + 360 * u)
    antx, anty = ax - 179, ay - 282
    glow = ""
    if SUCK[0] <= t < SUCK[1] + 0.2:
        for i in range(22):
            u = ((t - SUCK[0]) * 1.5 + i * 0.141) % 1
            sx0, sy0 = UB_X - 100 + (i * 47) % 190, UB_Y - 30 - (i * 83) % 280
            ex, ey = ax + 190, ay - 40
            glow += (f'<circle cx="{lerp(sx0, ex, u * u):.0f}" cy="{lerp(sy0, ey, u):.0f}" r="{(1 - u) * (9 + i % 4 * 4) + 2:.0f}" fill="#CFCAD8" '
                     f'opacity="{0.85 * math.sin(math.pi * u) * fade(t, SUCK[0], SUCK[1] + 0.2, 0.2, 0.5):.2f}"/>')
    if t >= HAPPY:
        k = fade(t, HAPPY, 77.4, 0.3, 0.3)
        glow += sparkle(UB_X + 150, UB_Y - 290, 1.5, k) + sparkle(UB_X - 140, UB_Y - 220, 1.1, k) + sparkle(UB_X + 125, UB_Y - 120, 0.9, k)
    over = burst(fade(t, SNEEZE, SNEEZE + 1.1, 0.05, 0.35), 520, 420, "ATCHIM!", 60, r=150, rot=-8)
    cards = caption(fade(t, 68.3, 70.4), "Há sítios onde só ele chega", 130)
    cards += caption(fade(t, 70.8, 73.6), "A ursinha! Cheia de pó.", 130)
    cards += caption(fade(t, 75.7, 77.1), "O par!", 130)
    return w + under_light(t, antx, anty), glow, over + cards


def pair(t):
    """Os dois ursinhos juntos na caixa."""
    k = ease((t - HUG) / 0.9)
    sway = 2.5 * math.sin((t - HUG) * 1.8) * k
    l = bear(BEAR_L + 34 * k, BEAR_Y, 1.0, bow=AZUL, mood="feliz" if t > HUG else "calmo", tilt=11 * k + sway, arm=k, lado=1)
    r = bear(BEAR_R - 34 * k, BEAR_Y - 38 * bump(t, HUG + 2.2, 0.45), 1.0, bow=ROSA, mood="feliz", tilt=-11 * k + sway, arm=k, lado=-1)
    return l, r


def hearts(t):
    if t < HUG + 0.5:
        return ""
    out = ""
    for i in range(5):
        u = ((t - HUG - 0.5) * 0.36 + i * 0.21) % 1
        if (t - HUG - 0.5) * 0.36 < i * 0.21 * 0:
            continue
        out += heart(BOX_X + (i - 2) * 62 + 20 * math.sin(t * 1.7 + i), 590 - 270 * u, 1.0 + 0.2 * (i % 3), math.sin(math.pi * u) * ease((t - HUG - 0.5) / 0.5))
    return out


def s_juntos(t):
    ax = kf(t, [(77, 300), (ARRIVE, 1000)])
    ay, a_s = 962.0, 0.85
    mx = kf(t, [(77, 20), (ARRIVE + 0.2, 660), (HUG, 660), (HUG + 1.2, 1030)])
    y, rot, expr = float(FEET) + 10, 0.0, "happy"
    if t < ARRIVE + 0.2 or HUG <= t < HUG + 1.2:
        bob, rot = walk_bob(t, 2.8, 14)
        y += bob
    elif t >= HUG + 1.2:
        rot = 5 * ease((t - HUG - 1.2) / 0.6) + 1.5 * math.sin(t * 1.8)
        expr = "happy"
    # o aspirador desvia-se para o lado do cesto depois de entregar
    ax2 = kf(t, [(HUG, 0), (HUG + 1.4, -520)])
    ax += ax2
    a = asp(t, ax, ay, a_s, "feliz" if t > ARRIVE else "normal", (0.9, -0.4))
    l, r = pair(t)
    seat_y = ay + ASSENTO * a_s + 12
    passenger, right = "", ""
    if t < PLACE[0]:
        passenger = bear(ax + 20, seat_y + 3 * math.sin(t * 9), 0.95, bow=ROSA, mood="feliz")
    elif t < PLACE[1]:
        u = (t - PLACE[0]) / (PLACE[1] - PLACE[0])
        passenger = bear(lerp(ax + 20, BEAR_R, u), lerp(seat_y, BEAR_Y, u) - 220 * math.sin(math.pi * u), lerp(0.95, 1.0, u), bow=ROSA, mood="feliz")
    else:
        right = r
    left = l if t >= HUG else bear(BEAR_L, BEAR_Y, 1.0, bow=AZUL, mood="calmo" if t < PLACE[1] else "feliz", tilt=11 * (1 - ease((t - ARRIVE + 0.4) / 0.6)))
    first = a if t >= HUG else ""
    w = shop(t, box=boxed(left, right), actors=first + mochi(t, mx, y, expr, rot=rot) + ("" if t >= HUG else a) + passenger)
    glow = hearts(t)
    if PLACE[1] <= t < PLACE[1] + 1.4:
        k = fade(t, PLACE[1], PLACE[1] + 1.4, 0.15, 0.6)
        glow += sparkle(BEAR_R + 110, 640, 1.4, k) + sparkle(BEAR_L - 110, 700, 1.1, k) + sparkle(BOX_X, 560, 1.2, k)
    cards = caption(fade(t, 77.3, 79.4), "E voltaram os três")
    cards += caption(fade(t, 81.4, 83.8), "Agora são dois")
    return w, glow, cards


MSX = 960


def s_manha(t):
    ax = kf(t, [(84, MSX), (ROLL, MSX), (TOTAL, MSX)])
    if t >= ROLL:
        ax = MSX - 760 * ((t - ROLL) / 1.7) ** 2
    ay, a_s = 928.0, 0.86
    olhos, look = "feliz", (0, 0)
    if BELL <= t < ROLL:
        olhos, look = "atento", (math.sin((t - BELL) * 14), -0.5)
    elif t >= ROLL:
        olhos, look = "turbo", (-0.9, 0)
    u = ease((t - SLEEP) / 0.9)
    y = ay + ASSENTO * a_s + 6
    expr = "sleep" if t > SLEEP + 0.3 else "happy"
    sx, sy, rot = lerp(1.0, 1.1, u), lerp(1.0, 0.8, u) * (1 + 0.022 * math.sin(t * 2.0)), 6 * u
    if BELL + 0.2 <= t < BELL + 0.5:
        sy *= 1.05
    if t >= ROLL:
        rot = 6 + 10 * ease((t - ROLL) / 0.5)
    l, r = pair(t)
    a = asp(t, ax, ay, a_s, olhos, look)
    w = shop(t, box=boxed(l, r), actors=a + mochi(t, ax, y, expr, s=1.2, rot=rot, sx=sx, sy=sy, shadow=False, breathe=False))
    over = ""
    if SLEEP + 1.0 <= t:
        over += zzz(t, ax - 250, 480, 3, 52)
    over += burst(fade(t, BELL, BELL + 1.2, 0.05, 0.4), 420, 230, "DLIM!", 70, r=125, rot=-8)
    cards = caption(fade(t, 84.5, 87.1), "A manhã chegou")
    if t >= ROLL + 0.1:
        cards += caption(fade(t, ROLL + 0.1, 89.7, 0.3, 0.2), "E lá vai ele. A dormir.")
    msg = fade(t, 84.9, 87.6, 0.35, 0.4)
    if msg > 0.01:
        k = spring(t - 84.9)
        over += (f'<g opacity="{msg:.2f}" transform="translate(960,150) scale({max(k, 0.001):.3f})">'
                 '<rect x="-760" y="-80" width="1520" height="160" rx="48" fill="#FFF4DC" stroke="#4A2A14" stroke-width="8"/>'
                 '<rect x="-740" y="-60" width="1480" height="120" rx="34" fill="none" stroke="#E0A23E" stroke-width="5"/>'
                 f'<text x="0" y="24" font-family="{FONT}" font-weight="bold" font-size="68" fill="#6B2E1E" text-anchor="middle">Quem assusta também pode ajudar</text></g>')
    return w, hearts(t), over + cards


def end_card(t):
    if t < T["cartao"]:
        return ""
    op = ease((t - T["cartao"]) / 0.7)
    out = f'<g opacity="{op:.2f}"><rect width="{W}" height="{H}" fill="#1E1B2E"/>'
    for i in range(50):
        x, y = (i * 733 + 91) % W, (i * 389 + (i * i * 57) % 211) % H
        out += sparkle(x, y, 0.35 + 0.2 * (i % 3), 0.15 + 0.3 * max(0.0, math.sin(t * 1.8 + i)))
    out += (f'<text x="960" y="250" font-family="{FONT}" font-weight="bold" font-size="96" fill="#FFF6EA" text-anchor="middle">Obrigado por ver</text>'
            '<rect x="560" y="340" width="800" height="112" rx="56" fill="#D8343A"/>'
            f'<text x="960" y="418" font-family="{FONT}" font-weight="bold" font-size="58" fill="#FFFFFF" text-anchor="middle">Segue o Mochi</text>'
            f'<text x="960" y="550" font-family="{FONT}" font-size="50" fill="#FFF6EA" text-anchor="middle">Há vídeos novos toda a semana</text></g>')
    out += f'<g opacity="{op:.2f}">'
    out += asp(t, 560, 1000, 0.8, "feliz")
    out += bear(1300, 995, 1.0, bow=AZUL, mood="feliz", tilt=9, arm=1, lado=1) + bear(1465, 995, 1.0, bow=ROSA, mood="feliz", tilt=-9, arm=1, lado=-1)
    out += "</g>"
    out += M(t, 960, 1010, 1.15, "happy", op=op, mouth=meow(t))
    return out


SCENES = [("fecho", s_fecho), ("brilho", s_brilho), ("olhos", s_olhos), ("urso", s_urso), ("lugar", s_lugar),
          ("laco", s_laco), ("armario", s_armario), ("juntos", s_juntos), ("manha", s_manha)]

# câmara: (tempo, zoom, foco_x, foco_y)
CAMS = {
    "fecho": [(0, 1.38, 880, 830), (4.4, 1.32, 880, 830), (6.4, 1.2, 900, 830), (8.6, 1.0, 960, 800), (11, 1.03, 960, 800)],
    "brilho": [(11, 1.1, 960, 560), (14.0, 1.0, 960, 560), (17.0, 1.04, 880, 700), (23, 1.08, 880, 700)],
    "olhos": [(23, 1.0, 600, 900), (23.6, 1.04, 400, 900), (25.6, 1.42, 230, 960), (26.4, 1.0, 960, 800), (35, 1.06, 900, 860)],
    "urso": [(35, 1.06, 1100, 880), (37.6, 1.1, 1250, 880), (40.0, 1.36, 1420, 900), (46.5, 1.46, 1420, 900)],
    "lugar": [(46.5, 1.2, 1350, 900), (53.0, 1.28, 1400, 900), (53.8, 1.15, 1300, 900), (57.5, 1.2, 1300, 900)],
    "laco": [(57.5, 1.15, 300, 950), (59.4, 1.0, 960, 900), (61.2, 1.0, 960, 900), (62.2, 1.28, 1000, 930), (64.4, 1.28, 1000, 930),
             (65.2, 1.05, 700, 900), (68, 1.15, 380, 920)],
    "armario": [(68, 1.0, 960, 800), (70.2, 1.0, 960, 800), (72.0, 1.1, 1150, 850), (74.2, 1.1, 1150, 850), (75.0, 1.0, 800, 850), (77, 1.1, 1100, 850)],
    "juntos": [(77, 1.0, 960, 900), (80.4, 1.1, 1300, 900), (84, 1.28, 1450, 880)],
    "manha": [(84, 1.12, 1100, 800), (86.6, 1.0, 960, 800), (89.6, 1.0, 960, 800)],
}
CUTS = [T["armario"], T["juntos"], T["manha"]]


def dip(t):
    op = 0.0
    for c in CUTS:
        if c - 0.4 <= t < c + 0.4:
            op = max(op, 0.9 * (1 - abs(t - c) / 0.4))
    if t < 0.25:
        op = max(op, 0.6 * (1 - t / 0.25))
    if t > TOTAL - 1.0:
        op = max(op, ease((t - (TOTAL - 1.0)) / 1.0))
    return f'<rect width="{W}" height="{H}" fill="#141228" opacity="{op:.2f}"/>' if op > 0.01 else ""


def frame_svg(t):
    name = [n for n, _ in SCENES if T[n] <= t][-1]
    world, glow, over = dict(SCENES)[name](min(t, T["cartao"] + 0.8))
    if name != "armario":
        apagada, manha, lamps = ambiente(t)
        world += light(t, manha, lamps, apagada)
    pts = CAMS[name]
    z = kf(t, [(p[0], p[1]) for p in pts])
    fx = kf(t, [(p[0], p[2]) for p in pts])
    fy = kf(t, [(p[0], p[3]) for p in pts])
    body = f'<g transform="translate({fx:.1f},{fy:.1f}) scale({z:.4f}) translate({-fx:.1f},{-fy:.1f})">{world}{glow}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" fill="#241830"/>{body}{over}{end_card(t)}{dip(t)}</svg>')


def render_one(n):
    p = os.path.join(FRAMES, f"f{n:05d}.png")
    if not os.path.exists(p):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=p + ".tmp")
        os.replace(p + ".tmp", p)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] != "render":
        out_dir = os.environ.get("MOCHI_PREV", DIR)
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(out_dir, f"prev_brinquedos_{s}.png"))
        sys.exit()
    os.makedirs(FRAMES, exist_ok=True)
    with Pool(2) as pool:
        pool.map(render_one, range(int(FPS * TOTAL)), chunksize=24)
    out = os.path.abspath(os.path.join(DIR, "..", "videos", "mochi_brinquedos.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%05d.png"),
                    "-i", os.path.abspath(os.path.join(DIR, "..", "musica", "musica_brinquedos.wav")), "-vf", MOCHI_VF, "-c:v", "libx264",
                    "-preset", "fast", "-pix_fmt", "yuv420p", "-crf", "21", "-maxrate", "3200k", "-bufsize", "6400k", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    print(out)
